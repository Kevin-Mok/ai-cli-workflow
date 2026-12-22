// Sticky daily summary: post the newest copy first, then remove the old copies,
// then refresh the text with the newest counts.
import { CapStore, compareIds, iterateHistoryBackwards } from "./cap-store";
import { MissingMessage, Mutex, Tracker, renderDashboard } from "./cap-tracker";

type Snapshot = {
  revision: number;
  contents: string[];
  signature: unknown;
  statuses: Array<[string, string]>;
};

export class Dashboard {
  public lastAttempt = Number.NEGATIVE_INFINITY;
  public published = -1;
  public readonly lock = new Mutex();
  public contents: string[] | null = null;
  public signatureValue: unknown = null;
  public batchIds: Array<[string, string]> = [];
  public activity = 0;
  public publishedActivity = 0;
  private running = false;
  private pending = false;
  private draining: Promise<void> | null = null;
  private reconciled = false;

  constructor(
    public readonly store: CapStore,
    public readonly tracker: Tracker,
    public readonly send: (text: string) => Promise<string>,
    public readonly del: (id: string) => Promise<void>,
    public readonly options: {
      monotonic?: () => number;
      prepare?: () => Promise<void>;
      edit?: (id: string, text: string) => Promise<void>;
      signature?: () => unknown;
    } = {},
  ) {}

  get monotonic(): () => number {
    return this.options.monotonic ?? (() => performance.now());
  }

  noteActivity(): void {
    this.activity++;
  }

  /** Count one new message and start the coalesced sticky refresh. */
  kick(): void {
    this.noteActivity();
    this.request();
  }

  /** Queue a refresh without blocking the caller on Discord requests. */
  request(): void {
    this.pending = true;
    if (this.running) return;
    this.running = true;
    this.draining = this.drain();
  }

  /** Resolve when all queued refreshes have settled. */
  idle(): Promise<void> {
    return this.draining ?? Promise.resolve();
  }

  /**
   * Startup repair: adopt the newest dashboard as this process's status copy and
   * delete older duplicates. A send that finishes just before shutdown can lose
   * its status row, and those copies are then invisible to every later repost.
   */
  async reconcile(channel: any, botId: string): Promise<void> {
    if (this.reconciled) return;
    this.reconciled = true;
    if (this.tracker.retired) return;
    await this.lock.run(async () => {
      if (this.tracker.retired) return;
      const header = "📊 Daily tweet summary";
      const dashboards: string[] = [];
      let newestMessage: string | null = null;
      for await (const message of iterateHistoryBackwards(channel, { limit: 20 })) {
        if (this.tracker.retired) return;
        if (newestMessage === null) newestMessage = String(message.id);
        if (String(message.author?.id ?? "") !== String(botId)) continue;
        if (!String(message.content ?? "").startsWith(header)) continue;
        dashboards.push(String(message.id));
      }
      const newest = dashboards[0];
      if (newest === undefined) return;
      const tracked = new Set(this.store.statusIds().map(([messageId]) => messageId));
      for (const messageId of dashboards.slice(1)) {
        if (this.tracker.retired) return;
        try {
          await this.del(messageId);
        } catch (error) {
          if (!(error instanceof MissingMessage)) {
            console.warn(
              `cap: could not remove duplicate counter ${messageId} in channel ${this.tracker.channelId}; leaving it for the next repost`,
            );
            continue;
          }
        }
        this.store.forgetStatus(messageId);
      }
      if (!tracked.has(newest)) {
        this.store.rememberStatus(newest, this.tracker.channelId);
        console.log(`cap: adopted existing counter ${newest} in channel ${this.tracker.channelId}`);
      }
      this.batchIds = [[newest, this.tracker.channelId]];
      this.published = -1;
      if (newestMessage !== null && compareIds(newestMessage, newest) > 0) {
        // Messages landed below the adopted summary; the next pass reposts it at the bottom.
        this.noteActivity();
      }
    });
  }

  private async drain(): Promise<void> {
    try {
      while (this.pending && !this.tracker.retired) {
        this.pending = false;
        await this.refresh();
      }
    } catch (error) {
      console.error(
        `cap: dashboard refresh failed in channel ${this.tracker.channelId}; retrying on the next message or tick`,
        error,
      );
    } finally {
      this.running = false;
      this.draining = null;
    }
  }

  private async snapshot(): Promise<Snapshot> {
    await this.tracker.rollover();
    if (this.options.prepare) await this.options.prepare();
    let revision = 0;
    let contents: string[] = [];
    let signature: unknown = null;
    await this.tracker.lock.run(() => {
      if (this.tracker.retired) return;
      revision = this.tracker.revision;
      contents = renderDashboard(this.tracker);
      signature = this.options.signature ? this.options.signature() : null;
    });
    return { revision, contents, signature, statuses: this.store.statusIds() };
  }

  async refresh(): Promise<void> {
    await this.lock.run(async () => {
      if (this.tracker.retired) return;
      const snap = await this.snapshot();
      if (this.tracker.retired) return;
      const moved = this.activity !== this.publishedActivity;
      const inconsistent =
        JSON.stringify(snap.statuses) !== JSON.stringify(this.batchIds) ||
        snap.contents.length !== snap.statuses.length;
      const same =
        this.contents !== null &&
        snap.contents.length === this.contents.length &&
        snap.contents.every((line, i) => line === this.contents![i]) &&
        JSON.stringify(snap.signature) === JSON.stringify(this.signatureValue);
      const fast = this.options.edit !== undefined;
      if (!fast) {
        if (this.published === snap.revision) return;
        const now = this.monotonic();
        if (now - this.lastAttempt < 5) return;
        this.lastAttempt = now;
        try {
          if (!(await this.replaceStatuses(snap.contents))) return;
          this.contents = snap.contents;
          this.signatureValue = snap.signature;
          this.published = snap.revision;
        } catch (error) {
          this.rethrowUnlessMissing(error);
        }
        return;
      }
      if (!moved && !inconsistent) {
        if (same) {
          this.published = snap.revision;
          return;
        }
        try {
          if (!(await this.editStatuses(this.batchIds, snap.contents))) return;
        } catch (error) {
          this.rethrowUnlessMissing(error);
          return;
        }
        this.contents = snap.contents;
        this.signatureValue = snap.signature;
        this.published = snap.revision;
        return;
      }
      try {
        if (!(await this.repost(snap.contents, snap, this.monotonic()))) return;
      } catch (error) {
        this.rethrowUnlessMissing(error);
      }
    });
  }

  /**
   * Sticky move: send the new dashboard at the bottom, then delete the old copy.
   * Sends run first so the summary never disappears while Discord requests are
   * queued behind the channel's message-create rate limit.
   */
  private async repost(contents: string[], snap: Snapshot, now: number): Promise<boolean> {
    this.published = -1;
    this.lastAttempt = now;
    const old = this.store.statusIds();
    const batch: Array<[string, string]> = [];
    for (const text of contents) {
      if (this.tracker.retired) return false;
      const messageId = await this.send(text);
      if (this.tracker.retired) return false;
      this.store.rememberStatus(messageId, this.tracker.channelId);
      batch.push([messageId, this.tracker.channelId]);
    }
    this.batchIds = batch;
    for (const [messageId, channelId] of old) {
      if (batch.some(([id]) => id === messageId)) continue;
      if (this.tracker.retired) return false;
      if (channelId !== this.tracker.channelId) {
        console.warn(
          `cap: forgetting old counter ${messageId} in previous channel ${channelId}; remove it manually`,
        );
      } else {
        try {
          await this.del(messageId);
        } catch (error) {
          if (!(error instanceof MissingMessage)) {
            console.warn(
              `cap: could not remove old counter ${messageId} in channel ${this.tracker.channelId}; leaving it for manual cleanup`,
            );
          }
        }
      }
      this.store.forgetStatus(messageId);
    }
    if (this.tracker.retired) return false;
    if (!this.isBelowNewest(batch.at(-1)?.[0])) {
      // Messages arrived after the send: the next drain pass reposts below them.
      this.published = -1;
      return true;
    }
    this.publishedActivity = this.activity;
    this.contents = contents;
    this.signatureValue = snap.signature;
    this.published = snap.revision;
    await this.updateNewest(batch);
    return true;
  }

  /** Follow the sticky post with the newest counts when they changed meanwhile. */
  private async updateNewest(batch: Array<[string, string]>): Promise<void> {
    const snap = await this.snapshot();
    if (this.tracker.retired) return;
    if (snap.contents.length !== batch.length) {
      this.published = -1;
      return;
    }
    const same =
      this.contents !== null &&
      snap.contents.length === this.contents.length &&
      snap.contents.every((line, i) => line === this.contents![i]) &&
      JSON.stringify(snap.signature) === JSON.stringify(this.signatureValue);
    if (same) {
      this.published = snap.revision;
      return;
    }
    try {
      if (!(await this.editStatuses(batch, snap.contents))) return;
    } catch (error) {
      this.rethrowUnlessMissing(error);
      return;
    }
    this.contents = snap.contents;
    this.signatureValue = snap.signature;
    this.published = snap.revision;
  }

  private isBelowNewest(messageId: string | undefined): boolean {
    if (messageId === undefined) return false;
    const latest = this.tracker.latestMessageId;
    if (latest === null) return true;
    try {
      return compareIds(String(latest), messageId) < 0;
    } catch {
      return false;
    }
  }

  private rethrowUnlessMissing(error: unknown): void {
    if (error instanceof MissingMessage) {
      console.error(
        `cap: counter refresh failed in channel ${this.tracker.channelId}; check channel permissions and connectivity`,
      );
      return;
    }
    throw error;
  }

  async editStatuses(statuses: Array<[string, string]>, contents: string[]): Promise<boolean> {
    if (!this.options.edit) return false;
    for (let i = 0; i < statuses.length; i++) {
      const [messageId] = statuses[i]!;
      const text = contents[i]!;
      if (this.tracker.retired) return false;
      try {
        await this.options.edit(messageId, text);
      } catch (error) {
        if (this.tracker.retired) return false;
        if (error instanceof MissingMessage) {
          this.store.forgetStatus(messageId);
          this.published = -1;
          return false;
        }
        throw error;
      }
      if (this.tracker.retired) return false;
    }
    return true;
  }

  async replaceStatuses(contents: string[]): Promise<boolean> {
    this.published = -1;
    for (const [messageId, channelId] of this.store.statusIds()) {
      if (this.tracker.retired) return false;
      if (channelId !== this.tracker.channelId) {
        console.warn(
          `cap: forgetting old counter ${messageId} in previous channel ${channelId}; remove it manually`,
        );
      } else {
        try {
          await this.del(messageId);
        } catch (error) {
          if (!(error instanceof MissingMessage)) throw error;
        }
      }
      if (this.tracker.retired) return false;
      this.store.forgetStatus(messageId);
    }
    const batch: Array<[string, string]> = [];
    for (const text of contents) {
      if (this.tracker.retired) return false;
      const messageId = await this.send(text);
      if (this.tracker.retired) return false;
      this.store.rememberStatus(messageId, this.tracker.channelId);
      batch.push([messageId, this.tracker.channelId]);
    }
    this.batchIds = batch;
    return true;
  }

  removed(messageIds: string[]): void {
    if (this.tracker.retired) return;
    const stored = new Set(this.store.statusIds().map(([mid]) => mid));
    for (const mid of messageIds) {
      if (stored.has(String(mid))) {
        this.store.forgetStatus(String(mid));
        this.published = -1;
      }
    }
  }
}
