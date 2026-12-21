// Event-driven, persistent reader state with bounded Discord reconciliation.
import type { Database } from "bun:sqlite";
import { CapStore, compareIds, discordSnowflake, parseJsonExact, startOfLocalDay } from "./cap-store";
import { validSavedId, isNetworkish } from "./cap-reader-helpers";
import { Mutex } from "./cap-tracker";

export const SCAN_TIMEOUT_SECONDS = 120;
export const RECONCILE_SECONDS = 60;
export const RETRY_SECONDS = 5;

export { validSavedId as savedSelection };

type SavedCache = {
  scope: [string, string, string, string];
  complete: boolean;
  posts: Map<string, boolean | null>;
};

function readMeta(db: Database, key: string): string | null {
  const row = db.query("SELECT value FROM meta WHERE key=?").get(key) as any;
  return row ? String(row.value) : null;
}

function writeMeta(db: Database, key: string, value: string): void {
  db.query("INSERT OR REPLACE INTO meta (key, value) VALUES (?, ?)").run(key, value);
}

export function savedCache(db: Database): SavedCache | null {
  const raw = readMeta(db, "reader_cache");
  if (raw === null) return null;
  try {
    // Legacy twitter-cap-bot wrote snowflakes as JSON integers; parse them exactly.
    const value = parseJsonExact(raw);
    if (!value || typeof value !== "object" || value.version !== 1) throw new Error("version");
    const scope = value.scope;
    if (
      !Array.isArray(scope) ||
      scope.length !== 4 ||
      !validSavedId(scope[0]) ||
      !validSavedId(scope[2]) ||
      !validSavedId(scope[3]) ||
      typeof scope[1] !== "string" ||
      !/^\d{4}-\d{2}-\d{2}$/.test(scope[1]) ||
      Number.isNaN(Date.parse(`${scope[1]}T00:00:00Z`)) ||
      new Date(`${scope[1]}T00:00:00Z`).toISOString().slice(0, 10) !== scope[1] ||
      typeof value.complete !== "boolean" ||
      !Array.isArray(value.posts)
    ) {
      throw new Error("scope");
    }
    const seen = new Set<string>();
    const posts = new Map<string, boolean | null>();
    for (const post of value.posts) {
      const postId = Array.isArray(post) ? validSavedId(post[0]) : null;
      if (
        !Array.isArray(post) ||
        post.length !== 2 ||
        postId === null ||
        seen.has(postId) ||
        (post[1] !== null && typeof post[1] !== "boolean")
      ) {
        throw new Error("post");
      }
      seen.add(postId);
      posts.set(postId, post[1]);
    }
    return {
      scope: [
        validSavedId(scope[0])!,
        scope[1],
        validSavedId(scope[2])!,
        validSavedId(scope[3])!,
      ],
      complete: value.complete,
      posts,
    };
  } catch (error) {
    if (error instanceof Error && ["version", "scope", "post"].includes(error.message)) {
      throw new Error(
        "Invalid saved reader cache; remove only the reader_cache meta entry or restore a database backup.",
      );
    }
    throw new Error(
      "Invalid saved reader cache; remove only the reader_cache meta entry or restore a database backup.",
    );
  }
}

export type ReaderOptions = {
  timezone: string;
  now: () => Date;
  monotonic?: () => number;
  scanTimeoutSeconds?: number;
  log?: (message: string, error?: unknown) => void;
};

export class ReaderJump {
  public readonly db: Database;
  public readonly store: CapStore;
  public readonly timezone: string;
  public readonly now: () => Date;
  public readonly monotonic: () => number;
  public readonly scanTimeoutSeconds: number;
  public readonly log: (message: string, error?: unknown) => void;
  public readerId: string | null;
  public sourceId: string | null;
  private saved: SavedCache | null;
  public url: string | null = null;
  public available = false;
  public dirty = true;
  public lastAttempt = Number.NEGATIVE_INFINITY;
  public lastReconcile = Number.NEGATIVE_INFINITY;
  public key: [string, string, string, string] | null = null;
  public generation = 0;
  public checked = new Set<string>();
  public posts = new Map<string, boolean | null>();
  public versions = new Map<string, number>();
  public events = new Map<string, boolean | null>();
  public deleted = new Set<string>();
  public complete = false;
  public historyPending = true;
  public reconciling = false;
  public retired = false;
  public readonly lock = new Mutex();
  public channel: any = null;

  constructor(store: CapStore, options: ReaderOptions) {
    this.store = store;
    this.db = store.db;
    this.timezone = options.timezone;
    this.now = options.now;
    this.monotonic = options.monotonic ?? (() => performance.now());
    this.scanTimeoutSeconds = options.scanTimeoutSeconds ?? SCAN_TIMEOUT_SECONDS;
    this.log = options.log ?? ((message) => console.warn(message));
    this.readerId = validSavedId(readMeta(this.db, "reader_id"));
    this.sourceId = validSavedId(readMeta(this.db, "source_id"));
    this.saved = savedCache(this.db);
  }

  signature(): unknown[] {
    return [this.readerId, this.sourceId, this.available, this.url];
  }

  setReader(userId: string | null): void {
    this.setSelection("reader_id", userId);
  }

  setSource(userId: string | null): void {
    this.setSelection("source_id", userId);
  }

  setSelection(key: "reader_id" | "source_id", userId: string | null): void {
    if (userId !== null && !validSavedId(userId)) {
      throw new Error("Choose a valid server member.");
    }
    this.store.transaction(() => {
      if (userId === null) {
        this.db.query("DELETE FROM meta WHERE key=?").run(key);
      } else {
        writeMeta(this.db, key, String(userId));
      }
      this.db.query("DELETE FROM meta WHERE key='reader_cache'").run();
    });
    if (key === "reader_id") this.readerId = userId;
    else this.sourceId = userId;
    this.saved = null;
    this.key = null;
    this._reset();
  }

  _reset(): void {
    this.generation++;
    this.checked.clear();
    this.posts.clear();
    this.events.clear();
    this.versions.clear();
    this.deleted.clear();
    this.complete = false;
    this.historyPending = true;
    this.reconciling = false;
    this.url = null;
    this.available = false;
    this.dirty = true;
    this.lastAttempt = Number.NEGATIVE_INFINITY;
    this.lastReconcile = Number.NEGATIVE_INFINITY;
  }

  ensureScope(channel: any): void {
    const day = new Intl.DateTimeFormat("en-CA", {
      timeZone: this.timezone,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(this.now());
    const scope: [string, string, string, string] = [
      String(channel.id),
      day,
      String(this.readerId),
      String(this.sourceId),
    ];
    this.channel = channel;
    if (this.key && this.key.every((value, i) => value === scope[i])) return;
    this._reset();
    this.key = scope;
    if (this.saved && this.saved.scope.every((value, i) => value === scope[i])) {
      this.posts = new Map([...this.saved.posts.keys()].map((mid) => [mid, null]));
    }
    this.saved = null;
  }

  requestReconcile(): void {
    this.generation++;
    this.historyPending = true;
    this.reconciling = true;
    this.complete = false;
    this.posts = new Map([...this.posts.keys()].map((mid) => [mid, null]));
    this.checked.clear();
    this.url = null;
    this.available = false;
    this.dirty = true;
    this.lastAttempt = Number.NEGATIVE_INFINITY;
  }

  _save(): void {
    if (this.retired || this.key === null || this.readerId === null || this.sourceId === null) return;
    const value = {
      version: 1,
      scope: this.key,
      complete: this.complete,
      posts: [...this.posts.entries()].sort(([a], [b]) => compareIds(a, b)),
    };
    this.store.transaction(() => {
      writeMeta(this.db, "reader_cache", JSON.stringify(value));
    });
  }

  _publish(): void {
    this.url = null;
    this.available = this.complete;
    if (this.channel === null) {
      this.available = false;
      return;
    }
    for (const [mid, state] of [...this.posts.entries()].sort(([a], [b]) => compareIds(a, b))) {
      if (state === null) {
        this.available = false;
        return;
      }
      if (!state) {
        this.url = `https://discord.com/channels/${this.channel.guild.id}/${this.channel.id}/${mid}`;
        return;
      }
    }
  }

  eligible(message: any, ownId: string): boolean {
    const authorId = String(message?.author?.id ?? "");
    if (
      authorId !== this.sourceId ||
      authorId === String(ownId) ||
      authorId === this.readerId ||
      message.webhookId != null ||
      message.webhook_id != null ||
      ![0, 19].includes(Number(message.type ?? 0)) ||
      this.localDay(message.createdAt ?? message.created_at) !== this.localDay(this.now())
    ) {
      return false;
    }
    const words = message.author?.bot ? [] : String(message.content ?? "").toLowerCase().split(/\s+/);
    return !(
      words.length >= 2 &&
      (words[0] === `<@${ownId}>` || words[0] === `<@!${ownId}>`) &&
      (words[1] === "channel" ||
        (words.length === 2 && words[1] === "sync") ||
        (words.length === 3 && words[1] === "slash" && words[2] === "sync"))
    );
  }

  localDay(date: Date): string {
    return new Intl.DateTimeFormat("en-CA", {
      timeZone: this.timezone,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    }).format(date);
  }

  observe(message: any, ownId: string): void {
    if (this.channel === null || this.readerId === null || this.sourceId === null) return;
    this.ensureScope(this.channel);
    const mid = String(message.id);
    if (!this.eligible(message, ownId) || this.deleted.has(mid)) return;
    if (!this.posts.has(mid)) {
      const hasReactions = Array.isArray(message.reactions)
        ? message.reactions.length > 0
        : (message.reactions?.cache?.size ?? 0) > 0;
      this.posts.set(mid, this.events.has(mid) ? this.events.get(mid)! : hasReactions ? null : false);
      this.versions.set(mid, (this.versions.get(mid) ?? 0) + 1);
      this.dirty = true;
      this._publish();
      this._save();
    }
  }

  reaction(messageId: string | null | undefined, state: boolean | null): void {
    if (messageId == null) {
      this.requestReconcile();
      return;
    }
    const mid = String(messageId);
    if (this.channel !== null) this.ensureScope(this.channel);
    this.events.set(mid, state);
    this.versions.set(mid, (this.versions.get(mid) ?? 0) + 1);
    if (this.posts.has(mid)) {
      this.posts.set(mid, state);
      if (state) this.checked.add(mid);
      else this.checked.delete(mid);
      this.dirty = true;
      this.lastAttempt = Number.NEGATIVE_INFINITY;
      this._publish();
      this._save();
    }
  }

  removed(ids: Array<string | number | bigint>): void {
    for (const raw of ids) {
      const mid = String(raw);
      this.deleted.add(mid);
      this.versions.set(mid, (this.versions.get(mid) ?? 0) + 1);
      this.posts.delete(mid);
      this.events.delete(mid);
      this.checked.delete(mid);
    }
    this.dirty = true;
    this._publish();
    this._save();
  }

  async reacted(message: any, readerId: string): Promise<boolean> {
    let reactions: any[];
    if (Array.isArray(message?.reactions)) reactions = message.reactions;
    else if (message?.reactions?.cache?.values) reactions = [...message.reactions.cache.values()];
    else if (message?.reactions && typeof message.reactions[Symbol.iterator] === "function") {
      reactions = [...message.reactions];
    } else reactions = [];
    for (const reaction of reactions) {
      const kinds: Array<[number, number]> = [
        [0, Number(reaction.normal_count ?? reaction.count ?? 0)],
        [1, Number(reaction.burst_count ?? 0)],
      ];
      for (const [kind, count] of kinds) {
        if (!count) continue;
        if (typeof reaction.users !== "function") continue;
        const options: any = { limit: 1, after: (BigInt(readerId) - 1n).toString() };
        if (kind === 1) options.type = 1;
        let users: any = [];
        try {
          const result = await reaction.users(options);
          if (Array.isArray(result)) users = result;
          else if (result && typeof result[Symbol.asyncIterator] === "function") {
            for await (const u of result) { users.push(u); break; }
          } else if (result && typeof result.values === "function") users = [...result.values()];
        } catch {
          continue;
        }
        if (users.some((u: any) => String(u?.id ?? u) === String(readerId))) return true;
      }
    }
    return false;
  }

  async _scan(channel: any, ownId: string, generation: number): Promise<void> {
    const readerId = this.readerId;
    if (readerId === null) return;
    const snapshots = new Map<string, any>();
    const snapshotVersions = new Map<string, number>();
    let validateTarget = false;
    if (this.historyPending) {
      const now = this.now();
      const start = startOfLocalDay(now, this.timezone);
      const after = (BigInt(discordSnowflake(start)) - 1n).toString();
      const before = discordSnowflake(now, true);
      const versions = new Map(this.versions);
      const surviving = new Set<string>();
      for await (const message of channel.history({
        after,
        before,
        oldestFirst: true,
        limit: undefined,
      })) {
        if (generation !== this.generation || this.retired) return;
        if (!this.eligible(message, ownId) || this.deleted.has(String(message.id))) continue;
        const mid = String(message.id);
        surviving.add(mid);
        snapshots.set(mid, message);
        if (!this.posts.has(mid)) {
          const hasReactions = Array.isArray(message.reactions)
            ? message.reactions.length > 0
            : (message.reactions?.cache?.size ?? 0) > 0;
          this.posts.set(mid, this.events.has(mid) ? this.events.get(mid)! : hasReactions ? null : false);
        }
      }
      if (generation !== this.generation || this.retired) return;
      for (const mid of [...this.posts.keys()]) {
        if (
          compareIds(mid, before) < 0 &&
          !surviving.has(mid) &&
          (this.versions.get(mid) ?? 0) === (versions.get(mid) ?? 0)
        ) {
          this.posts.delete(mid);
          this.checked.delete(mid);
        }
      }
      this.complete = true;
      this.historyPending = false;
      validateTarget = true;
      this._save();
    }
    const sorted = [...this.posts.keys()].sort(compareIds);
    for (const mid of sorted) {
      if (generation !== this.generation || this.retired) return;
      if (!this.posts.has(mid)) continue;
      const state = this.posts.get(mid);
      if (state === true) continue;
      if (state === false && !validateTarget) break;
      const version = this.versions.get(mid) ?? 0;
      let result: boolean;
      try {
        let snapshot = snapshots.get(mid);
        if ((snapshotVersions.get(mid) ?? version) !== version) snapshot = undefined;
        const snapshotVersion = snapshot ? version : 0;
        if (snapshot && (this.versions.get(mid) ?? 0) !== snapshotVersion) snapshot = undefined;
        if (state === null && snapshot && (await this.reacted(snapshot, readerId))) {
          result = true;
        } else {
          const current = await channel.fetchMessage(mid);
          result = await this.reacted(current, readerId);
        }
      } catch (error) {
        if (error instanceof Error && (error as any).code === 10008) {
          if (generation === this.generation && (this.versions.get(mid) ?? 0) === version) {
            this.posts.delete(mid);
            this.checked.delete(mid);
          }
          continue;
        }
        throw error;
      }
      if (generation !== this.generation || this.retired) return;
      if ((this.versions.get(mid) ?? 0) !== version || this.deleted.has(mid)) continue;
      this.posts.set(mid, result);
      if (result) this.checked.add(mid);
      else this.checked.delete(mid);
      this._save();
      if (!result) break;
    }
    if (generation === this.generation && !this.retired) this._publish();
  }

  async refresh(channel: any, ownId: string, clock: number): Promise<boolean> {
    return this.lock.run(async () => {
      const previous = JSON.stringify(this.signature());
      if (this.retired || this.readerId === null || this.sourceId === null) return false;
      this.ensureScope(channel);
      if (clock - this.lastReconcile >= RECONCILE_SECONDS && !this.reconciling) {
        if (this.lastReconcile !== Number.NEGATIVE_INFINITY) this.requestReconcile();
        this.reconciling = true;
      }
      if (!this.dirty && !this.reconciling && !this.historyPending) {
        return previous !== JSON.stringify(this.signature());
      }
      if (!this.historyPending && [...this.posts.values()].every((state) => state !== null)) {
        this._publish();
        this.dirty = false;
        if (this.reconciling) {
          this.lastReconcile = clock;
          this.reconciling = false;
        }
        return previous !== JSON.stringify(this.signature());
      }
      if (clock - this.lastAttempt < RETRY_SECONDS) {
        return previous !== JSON.stringify(this.signature());
      }
      this.lastAttempt = clock;
      const started = this.monotonic();
      const generation = this.generation;
      try {
        const timeout = this.optionsTimeout();
        await withTimeout(this._scan(channel, ownId, generation), timeout);
        if (generation === this.generation && !this.retired) {
          const day = this.localDay(this.now());
          if (this.key === null || day !== this.key[1]) {
            this.ensureScope(channel);
          } else {
            this._publish();
            this.dirty = !this.available;
            if (this.available && this.reconciling) {
              this.lastReconcile = clock + Math.max(0, this.monotonic() - started);
              this.reconciling = false;
            }
            this._save();
          }
        }
      } catch (error) {
        this.log(
          `Could not refresh unreacted tweet jump in channel ${channel?.id}; retrying with ${this.checked.size} reacted posts checked`,
          error,
        );
        if (generation === this.generation) {
          this.url = null;
          this.available = false;
          this.dirty = true;
          this._save();
        }
      }
      return previous !== JSON.stringify(this.signature());
    });
  }

  optionsTimeout(): number {
    return this.scanTimeoutSeconds * 1000;
  }

  view(): any {
    if (this.readerId === null || this.sourceId === null) return null;
    if (this.available && this.url !== null) {
      return {
        label: "Jump to unreacted",
        url: this.url,
        disabled: false,
        customId: null,
      };
    }
    return {
      label: this.available ? "All caught up today" : "Jump temporarily unavailable",
      url: null,
      disabled: true,
      customId: "reader-jump-unavailable",
    };
  }
}

async function withTimeout<T>(promise: Promise<T>, ms: number): Promise<T> {
  let timer: any;
  try {
    return await Promise.race([
      promise,
      new Promise<T>((_, reject) => {
        timer = setTimeout(() => reject(new Error("reader scan timeout")), ms);
        timer.unref?.();
      }),
    ]);
  } finally {
    clearTimeout(timer);
  }
}
