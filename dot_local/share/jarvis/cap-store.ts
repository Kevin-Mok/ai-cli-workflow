// SQLite store, exact config parsing, and legacy migration for twitter-cap.
import { Database } from "bun:sqlite";
import {
  chmodSync,
  closeSync,
  constants as fsConstants,
  copyFileSync,
  existsSync,
  lstatSync,
  mkdirSync,
  openSync,
  readFileSync,
  readdirSync,
  renameSync,
  rmSync,
  unlinkSync,
  writeFileSync,
} from "node:fs";
import { join, resolve } from "node:path";

export const DEFAULT_CAP = 50;
export const DEFAULT_TIMEZONE = "America/Toronto";

/** Pairing is server-specific and configured locally, never committed. */
export type PairIds = { pistolId: string; saucyId: string };

export function capPairIdsFromEnv(env: NodeJS.ProcessEnv = process.env): PairIds {
  return {
    pistolId: validSnowflakeString(env.JARVIS_CAP_PISTOL_ID)
      ? env.JARVIS_CAP_PISTOL_ID
      : "",
    saucyId: validSnowflakeString(env.JARVIS_CAP_SAUCY_ID)
      ? env.JARVIS_CAP_SAUCY_ID
      : "",
  };
}

export type CapConfig = {
  channelId: string;
  cap: number;
  timezone: string;
};

const BIGINT_PREFIX = "\u0000CAPINT:";

/** Parse JSON while preserving 19-digit integer tokens without float loss. */
export function parseJsonExact(text: string): any {
  let out = "";
  let i = 0;
  let inString = false;
  let escaped = false;
  while (i < text.length) {
    const ch = text[i]!;
    if (inString) {
      out += ch;
      if (escaped) escaped = false;
      else if (ch === "\\") escaped = true;
      else if (ch === '"') inString = false;
      i++;
      continue;
    }
    if (ch === '"') {
      inString = true;
      out += ch;
      i++;
      continue;
    }
    if (
      (ch >= "0" && ch <= "9") &&
      (i === 0 || !/[A-Za-z0-9_.+-]/.test(text[i - 1]!))
    ) {
      let j = i;
      while (j < text.length && text[j]! >= "0" && text[j]! <= "9") j++;
      const next = text[j] ?? "";
      const isFloat = next === "." || next === "e" || next === "E";
      let end = j;
      if (isFloat) {
        while (end < text.length && /[0-9eE+\-.]/.test(text[end]!)) end++;
      }
      const token = text.slice(i, end);
      if (!isFloat && token.length >= 16) {
        out += JSON.stringify(`${BIGINT_PREFIX}${token}`);
      } else {
        out += token;
      }
      i = end;
      continue;
    }
    out += ch;
    i++;
  }
  return JSON.parse(out, (_key, value) => {
    if (typeof value === "string" && value.startsWith(BIGINT_PREFIX)) {
      return BigInt(value.slice(BIGINT_PREFIX.length));
    }
    return value;
  });
}

function configError(message: string): never {
  throw new Error(message);
}

export function validateTimezone(tz: unknown): tz is string {
  if (typeof tz !== "string" || !tz.trim()) return false;
  try {
    new Intl.DateTimeFormat("en-CA", { timeZone: tz }).format(new Date());
    return true;
  } catch {
    return false;
  }
}

function integerSnowflake(value: unknown): string | null {
  if (typeof value === "bigint") {
    if (value > 0n && value < 1n << 64n) return value.toString();
    return null;
  }
  if (typeof value === "number") {
    if (Number.isSafeInteger(value) && value > 0 && value < 2 ** 64) return String(value);
    return null;
  }
  return null;
}

export function validateCapConfig(
  data: unknown,
  options: { requireToken?: boolean } = {},
): CapConfig {
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    configError("Configuration must be a JSON object. Run --setup.");
  }
  const obj = data as Record<string, unknown>;
  const token = obj.token;
  if (options.requireToken && (typeof token !== "string" || !token.trim())) {
    configError("Missing bot token. Run --setup.");
  }
  if (!options.requireToken && token !== undefined) {
    // Jarvis configs never store tokens; tolerate reading legacy files only during migration.
  }
  const channelId = integerSnowflake(obj.channel_id);
  if (channelId === null) {
    configError("Channel ID must be a positive Discord snowflake. Run --setup.");
  }
  const rawCap = obj.cap === undefined ? DEFAULT_CAP : obj.cap;
  let cap: number;
  if (typeof rawCap === "bigint") {
    if (rawCap < 1n || rawCap > BigInt(Number.MAX_SAFE_INTEGER)) {
      configError("Daily cap must be a positive integer. Run --setup.");
    }
    cap = Number(rawCap);
  } else if (typeof rawCap === "number" && Number.isSafeInteger(rawCap) && rawCap >= 1) {
    cap = rawCap;
  } else {
    configError("Daily cap must be a positive integer. Run --setup.");
  }
  const rawTz = obj.timezone === undefined ? DEFAULT_TIMEZONE : obj.timezone;
  if (typeof rawTz !== "string") {
    configError("Timezone must be an IANA timezone name. Run --setup.");
  }
  if (!validateTimezone(rawTz)) {
    configError("Unknown timezone. Use an IANA name such as America/Toronto.");
  }
  return { channelId, cap, timezone: rawTz };
}

export function parseCapConfigText(
  text: string,
  options: { requireToken?: boolean } = {},
): CapConfig {
  let data: unknown;
  try {
    data = parseJsonExact(text);
  } catch {
    configError("Cannot read configuration. Run python bot.py --setup (or use --config PATH).");
  }
  return validateCapConfig(data, options);
}

export function readCapConfig(
  path: string,
  options: { requireToken?: boolean } = {},
): CapConfig {
  let text: string;
  try {
    text = readFileSync(path, "utf8");
  } catch {
    configError("Cannot read configuration. Run python bot.py --setup (or use --config PATH).");
  }
  return parseCapConfigText(text, options);
}

export function writeCapConfig(path: string, config: CapConfig): void {
  validateCapConfig({
    channel_id: BigInt(config.channelId),
    cap: config.cap,
    timezone: config.timezone,
  });
  mkdirSync(join(path, ".."), { recursive: true, mode: 0o700 });
  try {
    chmodSync(join(path, ".."), 0o700);
  } catch {}
  const tmp = `${path}.tmp-${process.pid}-${Date.now()}`;
  const data = {
    channel_id: config.channelId,
    cap: config.cap,
    timezone: config.timezone,
  };
  // Write snowflake as an exact JSON integer token, not a quoted string.
  const body = JSON.stringify(data, null, 2).replace(
    `"channel_id": "${config.channelId}"`,
    `"channel_id": ${config.channelId}`,
  ) + "\n";
  writeFileSync(tmp, body, { mode: 0o600 });
  chmodSync(tmp, 0o600);
  renameSync(tmp, path);
}

export function compareIds(a: string, b: string): number {
  const x = BigInt(a);
  const y = BigInt(b);
  return x < y ? -1 : x > y ? 1 : 0;
}

export function validSnowflakeString(value: unknown): value is string {
  return typeof value === "string" && /^\d+$/.test(value) && BigInt(value) > 0n && BigInt(value) < 1n << 64n;
}

export function bigId(value: string): bigint {
  if (!validSnowflakeString(value)) throw new Error("Invalid Discord snowflake.");
  return BigInt(value);
}

export function discordSnowflake(date: Date, high = false): string {
  let value = (BigInt(Math.floor(date.getTime())) - 1420070400000n) << 22n;
  if (high) value |= 0x3fffffn;
  return value.toString();
}

export function isNotFound(error: any): boolean {
  return (
    error?.code === 10008 ||
    error?.status === 404 ||
    error?.httpStatus === 404 ||
    error?.name === "NotFound"
  );
}

export function isNetworkError(error: any): boolean {
  return Boolean(
    error?.code ||
      error?.status ||
      error?.httpStatus ||
      error?.name === "HTTPError" ||
      error?.name === "NotFound" ||
      error instanceof TypeError ||
      error?.code === "ECONNRESET",
  );
}

export type ZonedParts = {
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
  second: number;
};

export function zonedParts(date: Date, timezone: string): ZonedParts {
  const formatter = new Intl.DateTimeFormat("en-CA", {
    timeZone: timezone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
  });
  const parts: Record<string, string> = {};
  for (const part of formatter.formatToParts(date)) parts[part.type] = part.value;
  let hour = Number(parts.hour ?? "0");
  if (hour === 24) hour = 0;
  return {
    year: Number(parts.year),
    month: Number(parts.month),
    day: Number(parts.day),
    hour,
    minute: Number(parts.minute ?? "0"),
    second: Number(parts.second ?? "0"),
  };
}

export function localDateKey(date: Date, timezone: string): string {
  const p = zonedParts(date, timezone);
  return `${String(p.year).padStart(4, "0")}-${String(p.month).padStart(2, "0")}-${String(p.day).padStart(2, "0")}`;
}

function utcForLocal(
  year: number,
  month: number,
  day: number,
  hour: number,
  minute: number,
  timezone: string,
): Date {
  // Keep the requested wall-clock target fixed; comparing against the moving
  // guess oscillates and lands a whole offset away from the intended instant.
  const target = Date.UTC(year, month - 1, day, hour, minute, 0, 0);
  let guess = target;
  for (let i = 0; i < 4; i++) {
    const parts = zonedParts(new Date(guess), timezone);
    const asUtc = Date.UTC(
      parts.year,
      parts.month - 1,
      parts.day,
      parts.hour,
      parts.minute,
      parts.second,
      0,
    );
    const diff = asUtc - target;
    if (Math.abs(diff) < 1000) break;
    guess -= diff;
  }
  return new Date(guess);
}

export function startOfLocalDay(date: Date, timezone: string): Date {
  const p = zonedParts(date, timezone);
  return utcForLocal(p.year, p.month, p.day, 0, 0, timezone);
}

export function nextLocalMidnight(date: Date, timezone: string): Date {
  const p = zonedParts(date, timezone);
  const noon = utcForLocal(p.year, p.month, p.day, 12, 0, timezone);
  const next = new Date(noon.getTime() + 24 * 60 * 60 * 1000);
  const q = zonedParts(next, timezone);
  return utcForLocal(q.year, q.month, q.day, 0, 0, timezone);
}

export type HistoryOptions = {
  after?: string;
  before?: string;
  limit?: number;
  oldestFirst?: boolean;
};

/** Yield channel history oldest-first, supporting discord.js pagination and test fakes. */
export async function* iterateHistory(
  channel: any,
  options: HistoryOptions = {},
): AsyncGenerator<any> {
  const limit = options.limit ?? Number.POSITIVE_INFINITY;
  if (typeof channel.history === "function") {
    const result = await channel.history({
      after: options.after,
      before: options.before,
      limit: Number.isFinite(limit) ? limit : undefined,
      oldestFirst: true,
    });
    if (result && typeof result[Symbol.asyncIterator] === "function") {
      let count = 0;
      for await (const item of result) {
        if (count >= limit) break;
        yield item;
        count++;
      }
      return;
    }
    if (result && typeof result[Symbol.iterator] === "function") {
      let count = 0;
      for (const item of result) {
        if (count >= limit) break;
        yield item;
        count++;
      }
      return;
    }
  }
  const messages = channel?.messages;
  if (!messages || typeof messages.fetch !== "function") return;
  let after = options.after;
  let yielded = 0;
  while (yielded < limit) {
    const batchLimit = Math.min(100, limit - yielded);
    const fetchOptions: Record<string, any> = { limit: batchLimit };
    if (after) fetchOptions.after = after;
    if (options.before) fetchOptions.before = options.before;
    const rawBatch = await messages.fetch(fetchOptions);
    let list: any[];
    if (Array.isArray(rawBatch)) list = rawBatch;
    else if (rawBatch && typeof rawBatch.values === "function") list = Array.from(rawBatch.values());
    else list = [];
    list = list
      .filter((m) => m && m.id)
      .sort((a, b) => compareIds(String(a.id), String(b.id)));
    if (!list.length) break;
    for (const message of list) {
      if (yielded >= limit) break;
      yield message;
      yielded++;
    }
    if (list.length < batchLimit) break;
    const lastId = String(list[list.length - 1].id);
    if (after && compareIds(lastId, after) <= 0) break;
    after = lastId;
  }
}

/**
 * Yield channel history newest-first, paging backwards with `messages.fetch`.
 *
 * discord.js `channel.history()` does not exist on v14 channels, and passing only
 * `before` to a single fetch returns just the newest page. This walks older pages
 * until the limit is reached, the channel is exhausted, or the cursor stops moving.
 */
export async function* iterateHistoryBackwards(
  channel: any,
  options: { before?: string; limit?: number } = {},
): AsyncGenerator<any> {
  const limit = options.limit ?? Number.POSITIVE_INFINITY;
  const messages = channel?.messages;
  if (!messages || typeof messages.fetch !== "function") return;
  let before = options.before;
  let yielded = 0;
  while (yielded < limit) {
    const batchLimit = Math.min(100, limit - yielded);
    const fetchOptions: Record<string, any> = { limit: batchLimit };
    if (before) fetchOptions.before = before;
    const rawBatch = await messages.fetch(fetchOptions);
    let list: any[];
    if (Array.isArray(rawBatch)) list = rawBatch;
    else if (rawBatch && typeof rawBatch.values === "function") list = Array.from(rawBatch.values());
    else list = [];
    list = list
      .filter((m) => m && m.id)
      .sort((a, b) => compareIds(String(b.id), String(a.id)));
    if (!list.length) break;
    for (const message of list) {
      if (yielded >= limit) break;
      yield message;
      yielded++;
    }
    if (list.length < batchLimit) break;
    const oldestId = String(list[list.length - 1].id);
    if (before && compareIds(oldestId, before) >= 0) break;
    before = oldestId;
  }
}

export type MigrationEntry = {
  guildId: string;
  status: "migrated" | "skipped" | "invalid";
  error?: string;
};

export function defaultCapStateRoot(stateDir: string): string {
  return join(stateDir, "twitter-cap");
}

export function migrateLegacyDir(options: {
  from: string;
  to: string;
  force?: boolean;
  log?: (message: string) => void;
}): MigrationEntry[] {
  const fromRoot = resolve(options.from);
  const guildData = existsSync(join(fromRoot, "guild_data"))
    ? join(fromRoot, "guild_data")
    : fromRoot;
  if (!existsSync(guildData)) {
    throw new Error(`Legacy guild data directory not found: ${guildData}`);
  }
  const toRoot = resolve(options.to);
  const entries: MigrationEntry[] = [];
  const dirs = readdirSync(guildData, { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && /^\d+$/.test(entry.name))
    .sort((a, b) => compareIds(a.name, b.name));
  for (const entry of dirs) {
    const guildId = entry.name;
    if (!validSnowflakeString(guildId)) {
      entries.push({ guildId, status: "invalid", error: "Invalid saved server directory." });
      continue;
    }
    const sourceDir = join(guildData, guildId);
    const sourceConfig = join(sourceDir, "config.json");
    if (!existsSync(sourceConfig)) continue;
    const destinationDir = join(toRoot, "guilds", guildId);
    const destinationConfig = join(destinationDir, "config.json");
    const destinationDb = join(destinationDir, "data.sqlite3");
    if (existsSync(destinationConfig) && !options.force) {
      entries.push({ guildId, status: "skipped" });
      continue;
    }
    try {
      const config = readCapConfig(sourceConfig, { requireToken: true });
      mkdirSync(destinationDir, { recursive: true, mode: 0o700 });
      try {
        chmodSync(destinationDir, 0o700);
      } catch {}
      writeCapConfig(destinationConfig, config);
      const sourceDb = join(sourceDir, "data.sqlite3");
      if (existsSync(sourceDb)) {
        if (existsSync(destinationDb)) unlinkSync(destinationDb);
        copyFileSync(sourceDb, destinationDb);
        chmodSync(destinationDb, 0o600);
        try {
          const store = new CapStore(destinationDb);
          store.close();
        } catch (error) {
          try {
            rmSync(destinationDb, { force: true });
          } catch {}
          throw error;
        }
      }
      entries.push({ guildId, status: "migrated" });
      options.log?.(`migrated guild ${guildId}`);
    } catch (error) {
      entries.push({
        guildId,
        status: "invalid",
        error: error instanceof Error ? error.message : String(error),
      });
    }
  }
  return entries;
}

/** Small transactional SQLite store; no message bodies are stored. */
export class CapStore {
  public readonly db: Database;
  public readonly path: string;

  constructor(path: string, options: { readonly?: boolean } = {}) {
    this.path = path;
    let db: Database;
    if (options.readonly) {
      db = new Database(path, { readonly: true, safeIntegers: true });
      this.db = db;
      return;
    }
    mkdirSync(join(path, ".."), { recursive: true });
    try {
      if (lstatSync(path).isSymbolicLink()) {
        throw new Error("Database path must not be a symlink.");
      }
    } catch (error: any) {
      if (error?.code !== "ENOENT") throw error;
    }
    try {
      const fd = openSync(path, fsConstants.O_CREAT | fsConstants.O_RDWR, 0o600);
      closeSync(fd);
      chmodSync(path, 0o600);
    } catch (error) {
      throw error;
    }
    db = new Database(path, { safeIntegers: true });
    this.db = db;
    try {
      db.exec("PRAGMA busy_timeout=5000");
      const versionRow = db.query("PRAGMA user_version").get() as any;
      const version = Number(versionRow?.user_version ?? versionRow?.USER_VERSION ?? 0);
      if (![0, 1, 2, 3].includes(version)) {
        throw new Error(
          "Unsupported database schema; use the matching bot version or a separate config directory.",
        );
      }
      db.exec("BEGIN IMMEDIATE");
      for (const statement of [
        "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)",
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, sent INTEGER NOT NULL)",
        "CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, retained INTEGER NOT NULL)",
        "CREATE TABLE IF NOT EXISTS status (id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL)",
      ]) {
        db.exec(statement);
      }
      const expected: Record<string, string[]> = {
        meta: ["key", "value"],
        users: ["id", "name", "sent"],
        events: ["id", "user_id", "retained"],
        status: ["id", "channel_id"],
      };
      if (version >= 2) expected.events!.push("active");
      for (const [table, columns] of Object.entries(expected)) {
        const actual = (db.query(`PRAGMA table_info(${table})`).all() as any[]).map(
          (row) => row.name,
        );
        if (JSON.stringify(actual) !== JSON.stringify(columns)) {
          throw new Error(
            "Invalid database schema; restore a backup or use a separate config directory.",
          );
        }
      }
      if (version < 2) {
        db.exec("ALTER TABLE events ADD COLUMN active INTEGER NOT NULL DEFAULT 1");
      }
      db.exec(`CREATE TABLE IF NOT EXISTS overrides (
        channel_id INTEGER NOT NULL, user_id INTEGER NOT NULL, cap INTEGER NOT NULL,
        PRIMARY KEY (channel_id, user_id))`);
      db.exec("CREATE TABLE IF NOT EXISTS resets (user_id INTEGER PRIMARY KEY, at TEXT NOT NULL)");
      db.exec(`CREATE TABLE IF NOT EXISTS exemptions (
        channel_id INTEGER NOT NULL, user_id INTEGER NOT NULL,
        PRIMARY KEY (channel_id, user_id))`);
      db.exec("CREATE INDEX IF NOT EXISTS events_user_active ON events(user_id, active)");
      for (const [table, columns] of Object.entries({
        overrides: ["channel_id", "user_id", "cap"],
        resets: ["user_id", "at"],
        exemptions: ["channel_id", "user_id"],
      })) {
        const actual = (db.query(`PRAGMA table_info(${table})`).all() as any[]).map(
          (row) => row.name,
        );
        if (JSON.stringify(actual) !== JSON.stringify(columns)) {
          throw new Error("Invalid database schema; restore a backup.");
        }
      }
      for (const row of db.query("SELECT user_id, at FROM resets").all() as any[]) {
        const uid = row.user_id;
        const at = row.at;
        const validUid =
          typeof uid === "bigint" ? uid >= 0n : typeof uid === "number" && Number.isInteger(uid) && uid >= 0;
        if (!validUid || typeof at !== "string" || !/(?:Z|[+-]\d{2}:?\d{2})$/.test(at) || Number.isNaN(Date.parse(at))) {
          throw new Error("Invalid persisted reset window; restore a backup.");
        }
      }
      const checkRow = db.query("PRAGMA quick_check").get() as any;
      const check = checkRow ? Object.values(checkRow)[0] : null;
      if (check !== "ok") {
        throw new Error("Database integrity check failed; restore a backup.");
      }
      const invalid = db.query(`SELECT 1 FROM users u WHERE
          typeof(u.sent) != 'integer' OR u.sent < 0 OR u.id <= 0 OR typeof(u.name) != 'text'
          OR u.sent != (SELECT count(*) FROM events e WHERE e.user_id=u.id AND e.active=1)
          UNION ALL SELECT 1 FROM events e LEFT JOIN users u ON u.id=e.user_id
          WHERE u.id IS NULL OR e.id <= 0 OR typeof(e.user_id) != 'integer'
          OR e.retained NOT IN (0, 1) OR e.active NOT IN (0, 1) OR e.retained > e.active
          UNION ALL SELECT 1 FROM status WHERE id <= 0 OR channel_id <= 0 OR typeof(channel_id) != 'integer'
          UNION ALL SELECT 1 FROM overrides WHERE typeof(channel_id) != 'integer'
          OR typeof(user_id) != 'integer' OR channel_id <= 0 OR user_id <= 0
          OR typeof(cap) != 'integer' OR cap < 1
          UNION ALL SELECT 1 FROM exemptions WHERE typeof(channel_id) != 'integer'
          OR typeof(user_id) != 'integer' OR channel_id <= 0 OR user_id <= 0 LIMIT 1`).get();
      if (invalid) {
        throw new Error("Invalid persisted counters or message IDs; restore a database backup.");
      }
      db.exec(`CREATE TABLE IF NOT EXISTS tweet_pairs (
        reply_id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL)`);
      const pairColumns = (db.query("PRAGMA table_info(tweet_pairs)").all() as any[]).map(
        (row) => row.name,
      );
      if (JSON.stringify(pairColumns) !== JSON.stringify(["reply_id", "source_id"])) {
        throw new Error("Invalid tweet pair schema; restore a database backup.");
      }
      const invalidPair = db.query(`SELECT 1 FROM tweet_pairs WHERE
          typeof(reply_id) != 'integer' OR reply_id <= 0 OR
          typeof(source_id) != 'integer' OR source_id <= 0 OR reply_id=source_id LIMIT 1`).get();
      if (invalidPair) {
        throw new Error("Invalid persisted tweet reply IDs; restore a database backup.");
      }
      db.exec("PRAGMA user_version=3");
      db.exec("COMMIT");
    } catch (error) {
      try {
        db.exec("ROLLBACK");
      } catch {}
      try {
        db.close();
      } catch {}
      throw error;
    }
  }

  close(): void {
    try {
      this.db.close();
    } catch {}
  }

  transaction<T>(fn: () => T): T {
    this.db.exec("BEGIN IMMEDIATE");
    try {
      const result = fn();
      this.db.exec("COMMIT");
      return result;
    } catch (error) {
      try {
        this.db.exec("ROLLBACK");
      } catch {}
      throw error;
    }
  }

  scope(key: string): boolean {
    const previous = this.db
      .query("SELECT value FROM meta WHERE key='scope'")
      .get() as any;
    if (previous && String(previous.value) === key) return false;
    this.transaction(() => {
      this.db.exec("DELETE FROM users");
      this.db.exec("DELETE FROM events");
      this.db.exec("DELETE FROM tweet_pairs");
      this.db.exec("DELETE FROM resets");
      this.db
        .query("INSERT OR REPLACE INTO meta (key, value) VALUES ('scope', ?)")
        .run(key);
    });
    return true;
  }

  record(messageId: string, userId: string, name: string): boolean {
    return this.transaction(() => {
      const result = this.db
        .query("INSERT OR IGNORE INTO events (id, user_id, retained, active) VALUES (?, ?, 1, 1)")
        .run(bigId(messageId), bigId(userId));
      if (!result.changes) return false;
      this.db
        .query(`INSERT INTO users (id, name, sent) VALUES (?, ?, 1)
          ON CONFLICT(id) DO UPDATE SET name=excluded.name, sent=sent+1`)
        .run(bigId(userId), name);
      return true;
    });
  }

  removed(messageId: string): void {
    this.transaction(() => {
      this.db.query("UPDATE events SET retained=0 WHERE id=?").run(bigId(messageId));
    });
  }

  statusIds(): Array<[string, string]> {
    const rows = this.db.query("SELECT id, channel_id FROM status ORDER BY id").all() as any[];
    return rows.map((row) => [String(row.id), String(row.channel_id)]);
  }

  rememberStatus(messageId: string, channelId: string): void {
    this.transaction(() => {
      this.db.query("INSERT INTO status (id, channel_id) VALUES (?, ?)").run(
        bigId(messageId),
        bigId(channelId),
      );
    });
  }

  forgetStatus(messageId: string): void {
    this.transaction(() => {
      this.db.query("DELETE FROM status WHERE id=?").run(bigId(messageId));
    });
  }

  rememberPair(
    replyId: string,
    sourceId: string | null,
    owners: Map<string, string>,
    pair: PairIds,
  ): void {
    if (
      sourceId &&
      pair.pistolId &&
      pair.saucyId &&
      validSnowflakeString(sourceId) &&
      sourceId !== replyId &&
      owners.get(replyId) === pair.saucyId &&
      owners.get(sourceId) === pair.pistolId
    ) {
      this.db
        .query("INSERT OR IGNORE INTO tweet_pairs (reply_id, source_id) VALUES (?, ?)")
        .run(bigId(replyId), bigId(sourceId));
    }
  }

  pairCandidates(
    userId: string,
    owners: Map<string, string>,
    pair: PairIds,
  ): Map<string, string> {
    const pairs = new Map<string, string>();
    if (
      !pair.pistolId ||
      !pair.saucyId ||
      (userId !== pair.pistolId && userId !== pair.saucyId)
    ) {
      return pairs;
    }
    const rows = this.db
      .query("SELECT reply_id, source_id FROM tweet_pairs ORDER BY reply_id")
      .all() as any[];
    for (const row of rows) {
      const reply = String(row.reply_id);
      const source = String(row.source_id);
      if (owners.get(reply) === pair.saucyId && owners.get(source) === pair.pistolId) {
        const candidate = userId === pair.pistolId ? source : reply;
        const partner = userId === pair.pistolId ? reply : source;
        if (!pairs.has(candidate)) pairs.set(candidate, partner);
      }
    }
    return pairs;
  }
}
