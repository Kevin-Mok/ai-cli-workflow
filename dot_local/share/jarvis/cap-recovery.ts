// Recover surviving messages missed while offline without enforcing caps retroactively.
import { discordSnowflake, iterateHistory, startOfLocalDay } from "./cap-store";
import { Mutex, Tracker, countsMessage, replySource } from "./cap-tracker";

export class RestartRecovery {
  public readonly lock = new Mutex();
  public pending = true;
  public nextAttempt = Number.NEGATIVE_INFINITY;
  public timeout = 10_000;
  public generation = 0;

  constructor(
    public readonly tracker: Tracker,
    public readonly options: {
      monotonic?: () => number;
      log?: (message: string) => void;
    } = {},
  ) {}

  get monotonic(): () => number {
    return this.options.monotonic ?? (() => performance.now());
  }

  request(): void {
    this.pending = true;
    this.nextAttempt = Number.NEGATIVE_INFINITY;
    this.generation++;
  }

  async refresh(channel: any, botId: string): Promise<boolean> {
    return this.lock.run(async () => {
      if (!this.pending || this.monotonic() < this.nextAttempt || this.tracker.retired) return false;
      return this._refresh(channel, botId);
    });
  }

  async _refresh(channel: any, botId: string): Promise<boolean> {
    const tracker = this.tracker;
    this.nextAttempt = this.monotonic() + 30_000;
    let day: string;
    let window: unknown[];
    let generation: number;
    let initialSeen: Set<string>;
    let before: string;
    await tracker.lock.run(() => {
      tracker._rollover();
      day = tracker.day;
      window = tracker.windowToken(null);
      generation = this.generation;
      initialSeen = new Set(tracker.seen);
      const now = tracker.now();
      before = (BigInt(discordSnowflake(now, true)) + 1n).toString();
    });
    const messages: Array<[string, string, string, Date]> = [];
    const replyLinks: Array<[string, string]> = [];
    const rejectedIds: string[] = [];
    try {
      const now = tracker.now();
      const start = startOfLocalDay(now, tracker.timezone);
      const after = (BigInt(discordSnowflake(start)) - 1n).toString();
      await withTimeout(
        (async () => {
          for await (const message of iterateHistory(channel, {
            after,
            before,
            oldestFirst: true,
          })) {
            const authorId = String(message.author?.id ?? "");
            if (
              authorId === String(botId) ||
              message.webhookId != null ||
              message.webhook_id != null ||
              message.guild == null ||
              String(message.channel?.id ?? message.channelId) !== tracker.channelId
            ) {
              continue;
            }
            const words =
              message.author?.bot
                ? []
                : String(message.content ?? "").toLowerCase().split(/\s+/).filter(Boolean);
            if (
              words.length >= 2 &&
              (words[0] === `<@${botId}>` || words[0] === `<@!${botId}>`) &&
              (words[1] === "channel" ||
                (words.length === 2 && words[1] === "sync") ||
                (words.length === 3 && words[1] === "slash" && words[2] === "sync"))
            ) {
              continue;
            }
            if (!countsMessage(authorId, String(message.content ?? ""))) {
              rejectedIds.push(String(message.id));
              continue;
            }
            const source = replySource(message, tracker.channelId);
            if (source !== null) replyLinks.push([String(message.id), source]);
            messages.push([
              String(message.id),
              authorId,
              String(message.author?.displayName ?? message.author?.display_name ?? message.author?.username ?? ""),
              new Date(message.createdAt ?? message.created_at),
            ]);
          }
        })(),
        this.timeout,
      );
    } catch (error) {
      (this.options.log ?? console.warn)(
        `cap: today's history recovery failed in channel ${tracker.channelId} (${error instanceof Error ? error.message : String(error)}); saved counters kept; retrying in 30 seconds`,
      );
      return false;
    }
    let result = false;
    await tracker.lock.run(() => {
      if (tracker.retired) return;
      tracker._rollover();
      if (
        tracker.day !== day! ||
        JSON.stringify(tracker.windowToken(null)) !== JSON.stringify(window!) ||
        this.generation !== generation!
      ) {
        this.nextAttempt = Number.NEGATIVE_INFINITY;
        return;
      }
      tracker._reconcileHistory(messages, before!, {
        protectedIds: new Set([...tracker.seen].filter((id) => !initialSeen!.has(id))),
        replyLinks,
        rejectedIds,
      });
      this.pending = false;
      (this.options.log ?? console.info)(
        `cap: recovered today's surviving messages in channel ${tracker.channelId}; saved sent counts preserved`,
      );
      result = true;
    });
    return result;
  }
}

async function withTimeout<T>(promise: Promise<T>, ms: number): Promise<T> {
  let timer: any;
  try {
    return await Promise.race([
      promise,
      new Promise<T>((_, reject) => {
        timer = setTimeout(() => reject(new Error("recovery scan timeout")), ms);
        timer.unref?.();
      }),
    ]);
  } finally {
    clearTimeout(timer);
  }
}
