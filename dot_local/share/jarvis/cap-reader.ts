// Event-driven, persistent reader state with bounded Discord reconciliation.
import type { Database } from "bun:sqlite";
import {
  CapStore,
  compareIds,
  discordSnowflake,
  iterateHistoryBackwards,
  parseJsonExact,
  startOfLocalDay,
} from "./cap-store";
import { validSavedId, isNetworkish } from "./cap-reader-helpers";
import { Mutex, TWEET_URL } from "./cap-tracker";

export const SCAN_TIMEOUT_SECONDS = 120;
export const RECONCILE_SECONDS = 60;
export const RETRY_SECONDS = 5;
/** Newest messages rescanned for the cross-day unreacted backlog. */
export const HISTORY_WINDOW_MESSAGES = 500;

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
  public todayUrl: string | null = null;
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
  /**
   * Source link post id -> preview reply ids in id order. A post can collect an
   * old bot preview and a Jarvis preview, and the reader may react on either.
   */
  public previews = new Map<string, string[]>();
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
    return [this.readerId, this.sourceId, this.available, this.url, this.todayUrl];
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
    this.previews.clear();
    this.complete = false;
    this.historyPending = true;
    this.reconciling = false;
    this.url = null;
    this.todayUrl = null;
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
    if (
      this.key &&
      this.key[0] === scope[0] &&
      this.key[2] === scope[2] &&
      this.key[3] === scope[3]
    ) {
      return;
    }
    this._reset();
    this.key = scope;
    if (
      this.saved &&
      this.saved.scope[0] === scope[0] &&
      this.saved.scope[2] === scope[2] &&
      this.saved.scope[3] === scope[3]
    ) {
      // Trust persisted resolves; only unresolved states are re-audited by the scan.
      this.posts = new Map(this.saved.posts);
    }
    this.saved = null;
  }

  requestReconcile(): void {
    this.generation++;
    this.historyPending = true;
    this.reconciling = true;
    this.complete = false;
    this.url = null;
    this.todayUrl = null;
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

  /** First snowflake id that belongs to the current local day. */
  todayStartId(): string {
    return discordSnowflake(startOfLocalDay(this.now(), this.timezone), false);
  }

  channelUrl(messageId: string): string {
    return `https://discord.com/channels/${this.channel.guild.id}/${this.channel.id}/${messageId}`;
  }

  _publish(): void {
    this.url = null;
    this.todayUrl = null;
    this.available = this.complete;
    if (this.channel === null) {
      this.available = false;
      return;
    }
    if (this.available) {
      const todayStart = this.todayStartId();
      for (const [mid, state] of [...this.posts.entries()].sort(([a], [b]) => compareIds(a, b))) {
        if (state === null) {
          // An unresolved post older than the publish target could still be
          // unreacted, so the cross-day queue is not trustworthy yet.
          if (this.url === null) {
            this.available = false;
            return;
          }
          continue;
        }
        if (state) continue;
        if (this.url === null) this.url = this.channelUrl(this.previewFor(mid) ?? mid);
        if (this.todayUrl === null && compareIds(mid, todayStart) >= 0) {
          this.todayUrl = this.channelUrl(this.previewFor(mid) ?? mid);
        }
        if (this.url !== null && this.todayUrl !== null) return;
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
      ![0, 19].includes(Number(message.type ?? 0))
    ) {
      return false;
    }
    // The backlog is cross-day; only fresh midnight resets are irrelevant here.
    // A post is a tweet link or something that already got a preview reply.
    const mid = String(message?.id ?? "");
    if (!TWEET_URL.test(String(message.content ?? "")) && !this.previews.has(mid)) {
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

  observe(message: any, ownId: string): void {
    if (this.channel === null || this.readerId === null || this.sourceId === null) return;
    this.ensureScope(this.channel);
    const mid = String(message.id);
    if (this.deleted.has(mid)) return;
    const replyTo = String(
      message?.reference?.messageId ?? message?.reference?.message_id ?? "",
    );
    if (!this.eligible(message, ownId)) {
      // The reader reacts on the preview reply, so remember it for the source post.
      // Only bots unfurl tweets; human chat replies must not turn text into a post.
      if (
        replyTo &&
        replyTo !== mid &&
        String(message?.author?.id ?? "") !== this.sourceId &&
        message?.author?.bot === true &&
        this.posts.has(replyTo)
      ) {
        this.rememberPreview(replyTo, mid);
        if (this.events.has(mid)) {
          const observed = this.events.get(mid)!;
          this.posts.set(replyTo, observed);
          this.versions.set(replyTo, (this.versions.get(replyTo) ?? 0) + 1);
          if (observed === true) this.checked.add(replyTo);
          else this.checked.delete(replyTo);
          this.lastAttempt = Number.NEGATIVE_INFINITY;
        }
        this.dirty = true;
        this._publish();
        this._save();
      }
      return;
    }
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

  /** Remember a preview reply for a source post, keeping ids in ascending order. */
  rememberPreview(source: string, replyId: string): void {
    if (replyId === source) return;
    const existing = this.previews.get(source);
    if (!existing) {
      this.previews.set(source, [replyId]);
      return;
    }
    if (existing.includes(replyId)) return;
    existing.push(replyId);
    existing.sort(compareIds);
  }

  /** Newest preview reply, which is the one a fresh jump should open. */
  previewFor(source: string): string | null {
    const replies = this.previews.get(source);
    return replies && replies.length > 0 ? replies[replies.length - 1]! : null;
  }

  /** Resolve a message id to its source post id, including preview replies. */
  postFor(mid: string): string | null {
    if (this.posts.has(mid)) return mid;
    for (const [source, replies] of this.previews) {
      if (replies.includes(mid)) return source;
    }
    return null;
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
    const target = this.postFor(mid);
    if (target !== null) {
      this.versions.set(target, (this.versions.get(target) ?? 0) + 1);
      this.events.set(target, state);
      this.posts.set(target, state);
      if (state === true) this.checked.add(target);
      else this.checked.delete(target);
      this.dirty = true;
      this.lastAttempt = Number.NEGATIVE_INFINITY;
      this._publish();
      this._save();
    }
  }

  removed(ids: Array<string | number | bigint>): void {
    for (const raw of ids) {
      const mid = String(raw);
      const target = this.postFor(mid);
      this.deleted.add(mid);
      this.versions.set(mid, (this.versions.get(mid) ?? 0) + 1);
      this.posts.delete(mid);
      this.events.delete(mid);
      this.checked.delete(mid);
      for (const [source, replies] of this.previews) {
        const remaining = replies.filter((reply) => reply !== mid);
        if (remaining.length === 0) this.previews.delete(source);
        else this.previews.set(source, remaining);
      }
      if (target !== null && target !== mid) this.previews.delete(target);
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
        [
          0,
          Number(
            reaction?.countDetails?.normal ?? reaction?.normal_count ?? reaction?.count ?? 0,
          ),
        ],
        [1, Number(reaction?.countDetails?.burst ?? reaction?.burst_count ?? 0)],
      ];
      // discord.js exposes a manager under `users`; plain fakes expose a function.
      let fetchUsers: ((options: any) => Promise<any>) | null = null;
      if (typeof reaction?.users === "function") fetchUsers = (options) => reaction.users(options);
      else if (typeof reaction?.users?.fetch === "function") {
        fetchUsers = (options) => reaction.users.fetch(options);
      }
      if (!fetchUsers) continue;
      for (const [kind, count] of kinds) {
        if (!count) continue;
        const options: any = { limit: 1, after: (BigInt(readerId) - 1n).toString() };
        if (kind === 1) options.type = 1;
        let users: any = [];
        try {
          const result = await fetchUsers(options);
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
      const before = discordSnowflake(this.now(), true);
      const versions = new Map(this.versions);
      const surviving = new Set<string>();
      const scanned: any[] = [];
      for await (const message of iterateHistoryBackwards(channel, {
        before,
        limit: HISTORY_WINDOW_MESSAGES,
      })) {
        if (generation !== this.generation || this.retired) return;
        scanned.push(message);
      }
      if (generation !== this.generation || this.retired) return;
      // Preview replies point at the source link post; map them before eligibility.
      for (const message of scanned) {
        const mid = String(message.id);
        const replyTo = String(
          message?.reference?.messageId ?? message?.reference?.message_id ?? "",
        );
        if (
          !replyTo ||
          replyTo === mid ||
          String(message?.author?.id ?? "") === this.sourceId ||
          message?.author?.bot !== true
        ) {
          continue;
        }
        this.rememberPreview(replyTo, mid);
      }
      for (const message of scanned) {
        if (this.deleted.has(String(message.id))) continue;
        const mid = String(message.id);
        if (this.eligible(message, ownId)) surviving.add(mid);
        snapshots.set(mid, message);
        snapshotVersions.set(mid, this.versions.get(mid) ?? 0);
      }
      const oldestScanned = String(scanned[scanned.length - 1]?.id ?? before);
      for (const mid of [...this.posts.keys()]) {
        if (surviving.has(mid) || this.deleted.has(mid)) continue;
        if (
          compareIds(mid, before) < 0 &&
          compareIds(mid, oldestScanned) >= 0 &&
          (this.versions.get(mid) ?? 0) === (versions.get(mid) ?? 0)
        ) {
          this.posts.delete(mid);
          this.checked.delete(mid);
          this.previews.delete(mid);
        }
      }
      // Link posts already tracked but newly visible in the window keep their state.
      for (const mid of surviving) {
        if (!this.posts.has(mid)) {
          const message = snapshots.get(mid);
          const readReactions = (m: any): boolean =>
            Array.isArray(m?.reactions)
              ? m.reactions.length > 0
              : (m?.reactions?.cache?.size ?? 0) > 0;
          const hasReactions =
            readReactions(message) ||
            (this.previews.get(mid) ?? []).some((reply) => readReactions(snapshots.get(reply)));
          this.posts.set(
            mid,
            this.events.has(mid) ? this.events.get(mid)! : hasReactions ? null : false,
          );
        }
      }
      this.complete = true;
      this.historyPending = false;
      validateTarget = true;
      this._save();
    }
    const sorted = [...this.posts.keys()].sort(compareIds);
    const todayStart = this.todayStartId();
    let overallDone = false;
    let todayDone = false;
    for (const mid of sorted) {
      if (generation !== this.generation || this.retired) return;
      if (overallDone && todayDone) break;
      if (!this.posts.has(mid)) continue;
      const isToday = compareIds(mid, todayStart) >= 0;
      if (overallDone && !isToday) continue;
      const state = this.posts.get(mid);
      if (state === true) continue;
      if (state === false && !validateTarget) {
        // Persisted states are trusted; they already settle their segment.
        if (!overallDone) overallDone = true;
        if (isToday) todayDone = true;
        continue;
      }
      const version = this.versions.get(mid) ?? 0;
      const snapshotFor = async (id: string): Promise<any> => {
        const snapshot = snapshots.get(id);
        if (snapshot && (snapshotVersions.get(id) ?? 0) === (this.versions.get(id) ?? 0)) {
          return snapshot;
        }
        return channel.messages.fetch(id);
      };
      let result: boolean;
      try {
        result = false;
        for (const preview of this.previews.get(mid) ?? []) {
          if (await this.reacted(await snapshotFor(preview), readerId)) {
            result = true;
            break;
          }
        }
        if (!result && (await this.reacted(await snapshotFor(mid), readerId))) {
          result = true;
        }
      } catch (error) {
        if (error instanceof Error && (error as any).code === 10008) {
          if (generation === this.generation && (this.versions.get(mid) ?? 0) === version) {
            this.posts.delete(mid);
            this.checked.delete(mid);
            this.previews.delete(mid);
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
      if (!result) {
        if (!overallDone) overallDone = true;
        if (isToday) todayDone = true;
      }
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
          this._publish();
          this.dirty = !this.available;
          if (this.available && this.reconciling) {
            this.lastReconcile = clock + Math.max(0, this.monotonic() - started);
            this.reconciling = false;
          }
          this._save();
        }
      } catch (error) {
        this.log(
          `Could not refresh unreacted tweet jump in channel ${channel?.id}; retrying with ${this.checked.size} reacted posts checked`,
          error,
        );
        if (generation === this.generation) {
          this.url = null;
          this.todayUrl = null;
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
        label: "Last overall",
        url: this.url,
        disabled: false,
        customId: null,
      };
    }
    return {
      label: this.available ? "All caught up" : "Jump temporarily unavailable",
      url: null,
      disabled: true,
      customId: "reader-jump-unavailable",
    };
  }

  /** Second button: the oldest unreacted tweet posted during the current local day. */
  todayView(): any {
    if (this.readerId === null || this.sourceId === null) return null;
    if (this.available && this.todayUrl !== null) {
      return {
        label: "Last today",
        url: this.todayUrl,
        disabled: false,
        customId: null,
      };
    }
    return {
      label: this.available ? "Nothing today" : "Jump temporarily unavailable",
      url: null,
      disabled: true,
      customId: "reader-jump-today-unavailable",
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
