// Coalesced status edits that relocate the summary after new posts.
import { CapStore } from "./cap-store";
import { MissingMessage, Mutex, Tracker, renderDashboard } from "./cap-tracker";

export class Dashboard {
  public lastAttempt = Number.NEGATIVE_INFINITY;
  public published = -1;
  public readonly lock = new Mutex();
  public contents: string[] | null = null;
  public signatureValue: unknown = null;
  public batchIds: Array<[string, string]> = [];
  public activity = 0;
  public publishedActivity = 0;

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

  async refresh(): Promise<void> {
    await this.lock.run(async () => {
      if (this.tracker.retired) return;
      await this.tracker.rollover();
      if (this.tracker.retired) return;
      if (this.options.prepare) await this.options.prepare();
      if (this.tracker.retired) return;
      let revision = 0;
      let contents: string[] = [];
      let signature: unknown = null;
      await this.tracker.lock.run(() => {
        if (this.tracker.retired) return;
        revision = this.tracker.revision;
        contents = renderDashboard(this.tracker);
        signature = this.options.signature ? this.options.signature() : null;
      });
      const now = this.monotonic();
      const statuses = this.store.statusIds();
      const activity = this.activity;
      const fast = this.options.edit !== undefined;
      const relocate = fast && activity !== this.publishedActivity;
      let replace =
        !fast ||
        this.published === -1 ||
        this.contents === null ||
        JSON.stringify(statuses) !== JSON.stringify(this.batchIds) ||
        contents.length !== statuses.length ||
        relocate;
      const unchanged =
        contents.length === (this.contents?.length ?? -1) &&
        contents.every((line, i) => line === this.contents![i]) &&
        JSON.stringify(signature) === JSON.stringify(this.signatureValue);
      if (fast && unchanged && !replace) {
        this.published = revision;
        return;
      }
      if (!fast && this.published === revision) return;
      if (now - this.lastAttempt < (fast ? 1 : 5)) return;
      this.lastAttempt = now;
      try {
        if (!replace) {
          replace = !(await this.editStatuses(statuses, contents));
        }
        if (this.tracker.retired) return;
        if (replace) {
          if (!(await this.replaceStatuses(contents))) return;
          this.publishedActivity = activity;
        }
        if (this.tracker.retired) return;
        if (JSON.stringify(this.store.statusIds()) !== JSON.stringify(this.batchIds)) {
          this.published = -1;
          return;
        }
        this.contents = contents;
        this.signatureValue = signature;
        this.published = revision;
      } catch (error) {
        if (error instanceof MissingMessage) {
          console.error(
            `cap: counter refresh failed in channel ${this.tracker.channelId}; check channel permissions and connectivity`,
          );
        } else {
          throw error;
        }
      }
    });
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
