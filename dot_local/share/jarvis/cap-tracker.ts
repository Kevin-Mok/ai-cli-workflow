// Message accounting, cap enforcement, Pistol/Saucy pairing, and dashboard text.
import {
  CapStore,
  capPairIdsFromEnv,
  compareIds,
  localDateKey,
  nextLocalMidnight,
  validSnowflakeString,
} from "./cap-store";
import type { PairIds } from "./cap-store";

export type TrackerOptions = {
  now?: () => Date;
  choose?: (ids: string[]) => string;
  delete: (id: string) => Promise<void>;
  pistolId?: string;
  saucyId?: string;
};

export class MissingMessage extends Error {}
export class DeleteFailed extends Error {};

export const TWEET_URL =
  /(?<![\w/:.])https?:\/\/(?:www\.|mobile\.)?(?:x\.com|twitter\.com)\/(?:[a-z0-9_]+|i\/web)\/status\/[0-9]+(?=$|[/?#>\s)\],!;:'"]|\.(?=$|\s))/i;

/** Pairing is server-specific and configured locally, never committed. */
export function countsMessage(
  userId: string,
  content: string,
  pistolId = capPairIdsFromEnv().pistolId,
): boolean {
  return !pistolId || String(userId) !== pistolId || TWEET_URL.test(content);
}

/** Ignore absent and cross-channel references without fetching Discord data. */
export function replySource(message: any, channelId: string): string | null {
  const reference = message?.reference;
  if (!reference) return null;
  const refChannel = reference.channel_id ?? reference.channelId;
  if (refChannel == null || String(refChannel) !== String(channelId)) return null;
  const source = reference.message_id ?? reference.messageId;
  if (source == null) return null;
  if (typeof source === "bigint") return source > 0n ? source.toString() : null;
  if (typeof source === "number") {
    return Number.isSafeInteger(source) && source > 0 ? String(source) : null;
  }
  if (typeof source === "string" && validSnowflakeString(source)) return source;
  return null;
}

export class Mutex {
  private tail: Promise<void> = Promise.resolve();
  async run<T>(fn: () => T | Promise<T>): Promise<T> {
    let release!: () => void;
    const previous = this.tail;
    this.tail = new Promise<void>((resolve) => (release = resolve));
    await previous;
    try {
      return await fn();
    } finally {
      release();
    }
  }
}

type UserRow = { name: string; sent: number };

export class Tracker {
  public readonly store: CapStore;
  public readonly channelId: string;
  public cap: number;
  public readonly timezone: string;
  public readonly now: () => Date;
  public readonly choose: (ids: string[]) => string;
  public readonly del: (id: string) => Promise<void>;
  public readonly pistolId: string;
  public readonly saucyId: string;
  public readonly pair: PairIds;
  public readonly lock = new Mutex();
  public revision = 0;
  public latestMessageId: string | null = null;
  public retired = false;
  public day: string;
  public users = new Map<string, UserRow>();
  public seen = new Set<string>();
  public deletedIds = new Set<string>();
  public retained = new Map<string, Map<string, null>>();
  public owners = new Map<string, string>();
  public overrides = new Map<string, number>();
  public exemptions = new Set<string>();
  public resets = new Map<string, string>();

  constructor(store: CapStore, channelId: string, cap: number, timezone: string, options: TrackerOptions) {
    this.store = store;
    this.channelId = String(channelId);
    this.cap = cap;
    this.timezone = timezone;
    this.now = options.now ?? (() => new Date());
    this.choose = options.choose ?? ((ids) => ids[Math.floor(Math.random() * ids.length)]!);
    this.del = options.delete;
    const pair = capPairIdsFromEnv();
    this.pistolId = options.pistolId ?? pair.pistolId;
    this.saucyId = options.saucyId ?? pair.saucyId;
    this.pair = { pistolId: this.pistolId, saucyId: this.saucyId };
    this.day = this.today();
    this.store.scope(`${this.channelId}:${this.timezone}:${this.day}`);
    for (const row of store.db.query("SELECT id, name, sent FROM users").all() as any[]) {
      this.users.set(String(row.id), { name: String(row.name), sent: Number(row.sent) });
    }
    for (const row of store.db
      .query("SELECT user_id, cap FROM overrides WHERE channel_id=?")
      .all(BigInt(this.channelId)) as any[]) {
      this.overrides.set(String(row.user_id), Number(row.cap));
    }
    for (const row of store.db
      .query("SELECT user_id FROM exemptions WHERE channel_id=?")
      .all(BigInt(this.channelId)) as any[]) {
      this.exemptions.add(String(row.user_id));
    }
    for (const row of store.db.query("SELECT user_id, at FROM resets").all() as any[]) {
      this.resets.set(String(row.user_id), String(row.at));
    }
    for (const row of store.db
      .query("SELECT id, user_id, retained FROM events ORDER BY id")
      .all() as any[]) {
      const mid = String(row.id);
      const uid = String(row.user_id);
      this._noteLatest(mid);
      this.seen.add(mid);
      if (Number(row.retained)) {
        if (!this.retained.has(uid)) this.retained.set(uid, new Map());
        this.retained.get(uid)!.set(mid, null);
        this.owners.set(mid, uid);
      }
    }
  }

  today(): string {
    return localDateKey(this.now(), this.timezone);
  }

  /** Newest counted message id; the dashboard uses it to prove it is at the bottom. */
  _noteLatest(mid: string): void {
    if (this.latestMessageId === null || compareIds(mid, this.latestMessageId) > 0) {
      this.latestMessageId = mid;
    }
  }

  _rollover(): void {
    if (this.retired) throw new Error("Channel changed. Run the command again in the new channel.");
    const day = this.today();
    if (day === this.day) return;
    this.store.scope(`${this.channelId}:${this.timezone}:${day}`);
    this.day = day;
    this.users.clear();
    this.seen.clear();
    this.deletedIds.clear();
    this.retained.clear();
    this.owners.clear();
    this.resets.clear();
    this.revision++;
  }

  async rollover(): Promise<void> {
    await this.lock.run(() => this._rollover());
  }

  _removed(messageId: string): void {
    this.deletedIds.add(messageId);
    const owner = this.owners.get(messageId);
    if (owner !== undefined) {
      this.store.removed(messageId);
      this.owners.delete(messageId);
      this.retained.get(owner)?.delete(messageId);
      this.revision++;
    }
  }

  async removed(messageIds: string[]): Promise<void> {
    await this.lock.run(() => {
      this._rollover();
      for (const id of messageIds) this._removed(String(id));
    });
  }

  async process(
    messageId: string,
    userId: string,
    name: string,
    createdAt: Date,
    options: { replyTo?: string | null; content?: string } = {},
  ): Promise<boolean> {
    const mid = String(messageId);
    const uid = String(userId);
    const replyTo = options.replyTo == null ? null : String(options.replyTo);
    const content = options.content ?? "";
    return this.lock.run(async () => {
      this._rollover();
      if (localDateKey(createdAt, this.timezone) !== this.day || this.seen.has(mid)) return false;
      const resetAt = this.resetAt(uid);
      if (resetAt !== null && createdAt.getTime() <= Date.parse(resetAt)) return false;
      if (!countsMessage(uid, content, this.pistolId)) return false;
      if (!this.store.record(mid, uid, name)) return false;
      this.seen.add(mid);
      this._noteLatest(mid);
      const sent = (this.users.get(uid)?.sent ?? 0) + 1;
      this.users.set(uid, { name, sent });
      if (!this.retained.has(uid)) this.retained.set(uid, new Map());
      this.retained.get(uid)!.set(mid, null);
      this.owners.set(mid, uid);
      this.store.rememberPair(mid, replyTo, this.owners, this.pair);
      this.revision++;
      const cap = this.capFor(uid);
      const pairedUser = this.isPaired(uid);
      const count = pairedUser ? this.retained.get(uid)!.size : sent;
      const protectedIds = new Set<string>(pairedUser ? [mid] : []);
      if (uid === this.saucyId && replyTo !== null) protectedIds.add(replyTo);
      if (cap !== null && count > cap && this.retained.get(uid)!.size > 1) {
        while (
          this.retained.get(uid)!.size > 0 &&
          (!pairedUser || this.retained.get(uid)!.size > cap)
        ) {
          const pairs = this.store.pairCandidates(uid, this.owners, this.pair);
          const candidates = [...this.retained.get(uid)!.keys()].filter((id) => {
            const partner = pairs.get(id);
            return !protectedIds.has(id) && (partner === undefined || !protectedIds.has(partner));
          });
          if (!candidates.length) break;
          const unpaired = candidates.filter((id) => !pairs.has(id));
          const candidate = this.choose(unpaired.length ? unpaired : candidates);
          let partner = pairs.get(candidate);
          if (partner !== undefined && this.capFor(this.owners.get(partner)!) === null) {
            partner = undefined;
          }
          try {
            await this.del(candidate);
          } catch (error) {
            if (error instanceof MissingMessage) {
              this._removed(candidate);
              continue;
            }
            if (error instanceof DeleteFailed) {
              console.error(
                `cap: could not delete message ${candidate} in channel ${this.channelId}; check Manage Messages and connectivity`,
              );
              break;
            }
            throw error;
          }
          this._removed(candidate);
          if (partner !== undefined) {
            try {
              await this.del(partner);
            } catch (error) {
              if (error instanceof MissingMessage) {
                this._removed(partner);
              } else if (error instanceof DeleteFailed) {
                console.error(
                  `cap: could not delete paired message ${partner} in channel ${this.channelId}; check Manage Messages and connectivity`,
                );
              } else {
                throw error;
              }
            }
            this._removed(partner);
          }
          break;
        }
      }
      return true;
    });
  }

  _reconcileHistory(
    messages: Array<[string, string, string, Date]>,
    beforeId: string,
    options: {
      protectedIds?: Set<string>;
      replyLinks?: Array<[string, string]>;
      rejectedIds?: string[];
    } = {},
  ): void {
    const protectedIds = options.protectedIds ?? new Set<string>();
    const surviving = new Map<string, [string, string]>();
    for (const [mid, uid, name, createdAt] of messages) {
      const resetAt = this.resetAt(uid);
      if (
        this.deletedIds.has(mid) ||
        compareIds(mid, beforeId) >= 0 ||
        localDateKey(createdAt, this.timezone) !== this.day ||
        (resetAt !== null && createdAt.getTime() <= Date.parse(resetAt))
      ) {
        continue;
      }
      surviving.set(mid, [uid, name]);
    }
    const added = new Map<string, [string, string]>();
    for (const [mid, row] of surviving) if (!this.seen.has(mid)) added.set(mid, row);
    const removed = [...this.owners.keys()].filter(
      (mid) =>
        compareIds(mid, beforeId) < 0 &&
        !surviving.has(mid) &&
        !protectedIds.has(mid),
    );
    const refunded: string[] = [];
    for (const mid of new Set(options.rejectedIds ?? [])) {
      if (
        compareIds(mid, beforeId) < 0 &&
        !this.deletedIds.has(mid) &&
        !protectedIds.has(mid) &&
        this.store.db
          .query("SELECT 1 FROM events WHERE id=? AND user_id=? AND active=1")
          .get(BigInt(mid), BigInt(this.pistolId || "0"))
      ) {
        refunded.push(mid);
      }
    }
    this.store.transaction(() => {
      for (const mid of refunded) {
        this.store.db
          .query("UPDATE events SET active=0, retained=0 WHERE id=?")
          .run(BigInt(mid));
      }
      if (refunded.length) {
        this.store.db
          .query("UPDATE users SET sent=sent-? WHERE id=?")
          .run(BigInt(refunded.length), BigInt(this.pistolId || "0"));
      }
      for (const [mid, [uid, name]] of added) {
        this.store.db
          .query("INSERT INTO events (id, user_id, retained, active) VALUES (?, ?, 1, 1)")
          .run(BigInt(mid), BigInt(uid));
        this.store.db
          .query(
            "INSERT INTO users (id, name, sent) VALUES (?, ?, 1) ON CONFLICT(id) DO UPDATE SET name=excluded.name, sent=sent+1",
          )
          .run(BigInt(uid), name);
      }
      const pairOwners = new Map<string, string>();
      for (const [mid, uid] of this.owners) if (!removed.includes(mid)) pairOwners.set(mid, uid);
      for (const [mid, [uid]] of added) pairOwners.set(mid, uid);
      for (const [reply, source] of options.replyLinks ?? []) {
        this.store.rememberPair(reply, source, pairOwners, this.pair);
      }
      for (const mid of removed) {
        this.store.db.query("UPDATE events SET retained=0 WHERE id=?").run(BigInt(mid));
      }
    });
    for (const [mid, [uid, name]] of added) {
      this.seen.add(mid);
      this._noteLatest(mid);
      this.users.set(uid, { name, sent: (this.users.get(uid)?.sent ?? 0) + 1 });
      if (!this.retained.has(uid)) this.retained.set(uid, new Map());
      this.retained.get(uid)!.set(mid, null);
      this.owners.set(mid, uid);
    }
    for (const mid of removed) {
      const owner = this.owners.get(mid)!;
      this.retained.get(owner)?.delete(mid);
      this.owners.delete(mid);
    }
    if (refunded.length) {
      const row = this.pistolId ? this.users.get(this.pistolId) : undefined;
      if (row && this.pistolId) this.users.set(this.pistolId, { ...row, sent: row.sent - refunded.length });
    }
    if (added.size || removed.length || refunded.length) this.revision++;
  }

  isPaired(userId: string): boolean {
    return Boolean(
      (this.pistolId && String(userId) === this.pistolId) ||
        (this.saucyId && String(userId) === this.saucyId),
    );
  }

  capFor(userId: string): number | null {
    if (this.exemptions.has(String(userId))) return null;
    return this.overrides.get(String(userId)) ?? this.cap;
  }

  resetAt(userId: string): string | null {
    const uid = String(userId);
    return this.resets.get(uid) ?? this.resets.get("0") ?? null;
  }

  windowToken(userId: string | null): unknown[] {
    if (userId === null) {
      return [this.day, [...this.resets.entries()].sort(([a], [b]) => a.localeCompare(b))];
    }
    return [this.day, this.resetAt(userId)];
  }

  async setUserCap(userId: string, cap: number): Promise<number | null> {
    if (!Number.isInteger(cap) || cap < 1) throw new Error("Choose a positive daily limit.");
    const uid = String(userId);
    return this.lock.run(() => {
      this._rollover();
      const old = this.capFor(uid);
      this.store.transaction(() => {
        this.store.db
          .query("INSERT OR REPLACE INTO overrides (channel_id, user_id, cap) VALUES (?, ?, ?)")
          .run(BigInt(this.channelId), BigInt(uid), BigInt(cap));
        this.store.db
          .query("DELETE FROM exemptions WHERE channel_id=? AND user_id=?")
          .run(BigInt(this.channelId), BigInt(uid));
      });
      this.overrides.set(uid, cap);
      this.exemptions.delete(uid);
      this.revision++;
      return old;
    });
  }

  async clearUserCap(userId: string): Promise<[boolean, number | null]> {
    const uid = String(userId);
    return this.lock.run(() => {
      this._rollover();
      const old = this.overrides.get(uid) ?? null;
      const changed = !this.exemptions.has(uid);
      this.store.transaction(() => {
        this.store.db
          .query("DELETE FROM overrides WHERE channel_id=? AND user_id=?")
          .run(BigInt(this.channelId), BigInt(uid));
        this.store.db
          .query("INSERT OR IGNORE INTO exemptions (channel_id, user_id) VALUES (?, ?)")
          .run(BigInt(this.channelId), BigInt(uid));
      });
      this.overrides.delete(uid);
      this.exemptions.add(uid);
      if (changed || old !== null) this.revision++;
      return [changed, old];
    });
  }

  async reset(
    userId: string | null = null,
    options: {
      expectedWindow?: unknown[] | null;
      validate?: () => Promise<void>;
    } = {},
  ): Promise<void> {
    await this.lock.run(async () => {
      if (options.validate) await options.validate();
      this._rollover();
      if (
        options.expectedWindow != null &&
        JSON.stringify(options.expectedWindow) !== JSON.stringify(this.windowToken(userId))
      ) {
        throw new Error("The accounting window changed. Run /tweet_reset again.");
      }
      const at = this.now().toISOString();
      const uid = userId === null ? null : String(userId);
      const targets = uid === null ? [...this.users.keys()] : [uid];
      this.store.transaction(() => {
        if (uid === null) {
          this.store.db.query("UPDATE events SET retained=0, active=0").run();
          this.store.db.query("UPDATE users SET sent=0").run();
          this.store.db.query("DELETE FROM resets").run();
        } else {
          this.store.db
            .query("UPDATE events SET retained=0, active=0 WHERE user_id=?")
            .run(BigInt(uid));
          this.store.db.query("UPDATE users SET sent=0 WHERE id=?").run(BigInt(uid));
        }
        this.store.db
          .query("INSERT OR REPLACE INTO resets (user_id, at) VALUES (?, ?)")
          .run(uid === null ? 0n : BigInt(uid), at);
      });
      if (uid === null) this.resets.clear();
      this.resets.set(uid ?? "0", at);
      for (const target of targets) {
        const row = this.users.get(target);
        if (row) this.users.set(target, { ...row, sent: 0 });
        const mids = this.retained.get(target);
        if (mids) {
          for (const mid of mids.keys()) this.owners.delete(mid);
          this.retained.delete(target);
        }
      }
      this.revision++;
    });
  }

  rows(): Array<{ id: string; name: string; sent: number; retained: number }> {
    return [...this.users.entries()]
      .sort(([a], [b]) => compareIds(a, b))
      .map(([id, row]) => ({
        id,
        name: row.name,
        sent: row.sent,
        retained: this.retained.get(id)?.size ?? 0,
      }));
  }

  describeReset(userId: string): string | null {
    return this.resetAt(userId);
  }

  nextReset(timezone: string): Date {
    return nextLocalMidnight(this.now(), timezone);
  }
}

export function renderDashboard(tracker: Tracker): string[] {
  const header = "📊 Daily tweet summary\n";
  const pair: [string, string] = [tracker.pistolId, tracker.saucyId];
  let rows = tracker.rows();
  const summaryUid = [...pair].reverse().find((uid) => tracker.overrides.has(uid)) ?? null;
  const pairReset = pair.some((uid) => Boolean(tracker.resetAt(uid)));
  if (summaryUid !== null && pair.some((uid) => tracker.users.has(uid))) {
    rows = rows.filter((row) => row.id !== tracker.pistolId && row.id !== tracker.saucyId);
    const sent = Math.max(...pair.map((uid) => tracker.users.get(uid)?.sent ?? 0));
    const retained = Math.max(...pair.map((uid) => tracker.retained.get(uid)?.size ?? 0));
    rows.push({ id: summaryUid, name: "", sent, retained });
    rows.sort((a, b) => compareIds(a.id, b.id));
  }
  let lines = rows
    .filter((row) => tracker.overrides.has(row.id))
    .map((row) => {
      const cap = tracker.overrides.get(row.id)!;
      const sinceReset = Boolean(tracker.resetAt(row.id)) || (row.id === summaryUid && pairReset);
      return (
        `🐦 ${row.sent} ${row.sent === 1 ? "tweet" : "tweets"} sent · 📥 ${row.retained} retained · 🎯 cap ${cap}` +
        (sinceReset ? " · since reset" : "") +
        "\n"
      );
    });
  if (!lines.length) lines = ["No tweets from users with personal caps today.\n"];
  const chunks: string[] = [];
  let text = header;
  for (const line of lines) {
    if (text.length + line.length > 2000) {
      chunks.push(text);
      text = header;
    }
    text += line;
  }
  chunks.push(text);
  return chunks;
}
