// twitter-cap: per-guild message caps, dashboards, slash commands, and raw events.
import { existsSync } from "node:fs";
import { join } from "node:path";
import {
  CapStore,
  DEFAULT_CAP,
  DEFAULT_TIMEZONE,
  capPairIdsFromEnv,
  defaultCapStateRoot,
  isNotFound,
  migrateLegacyDir,
  readCapConfig,
  validSnowflakeString,
  writeCapConfig,
  type CapConfig,
  type MigrationEntry,
} from "./cap-store";
import { Dashboard } from "./cap-dashboard";
import { DeleteFailed, MissingMessage, Tracker } from "./cap-tracker";
import { ReaderJump } from "./cap-reader";
import { RestartRecovery } from "./cap-recovery";

export type CapLog = (message: string, error?: unknown) => void;

export type CapServiceOptions = {
  client: any;
  stateDir: string;
  log?: CapLog;
  now?: () => Date;
  monotonic?: () => number;
  legacyDir?: string | null;
  tickMs?: number;
  pistolId?: string;
  saucyId?: string;
};

type ResetState = {
  guildId: string;
  ownerId: string;
  channelId: string;
  userId: string | null;
  window: unknown[];
  label: string;
  deadline: number;
  used: boolean;
};

export type CapController = {
  guildId: string;
  config: CapConfig;
  channel: any;
  store: CapStore;
  tracker: Tracker;
  dashboard: Dashboard;
  reader: ReaderJump;
  recovery: RestartRecovery;
  retired: boolean;
  sendStatus: (text: string) => Promise<string>;
  deleteMessage: (id: string) => Promise<void>;
  editStatus: (id: string, text: string) => Promise<void>;
};

const ALLOWED_MENTIONS = { parse: [] as const };
const RESET_TIMEOUT_MS = 30_000;

function escapeMarkdown(value: unknown): string {
  return String(value ?? "").replace(/[\\*_~`|>]/g, (ch) => `\\${ch}`);
}

function permissionFlags(permissions: any): string[] {
  const flags = permissions?.serialize?.();
  if (flags && typeof flags === "object") return Object.keys(flags).filter((key) => flags[key]);
  return [];
}

/** Accept discord.js PermissionsBitField objects and lightweight test doubles. */
export function hasPermission(permissions: any, name: string): boolean {
  if (!permissions) return false;
  if (typeof permissions.has === "function") {
    if (permissions.has(name)) return true;
  }
  const flags = permissionFlags(permissions);
  return flags.includes(name);
}

export function isTextChannelLike(channel: any, guildId?: string | null): boolean {
  if (!channel) return false;
  if (typeof channel.isThread === "function" && channel.isThread()) return false;
  if (typeof channel.isDMBased === "function" && channel.isDMBased()) return false;
  if (guildId != null && String(channel.guild?.id ?? "") !== String(guildId)) return false;
  return typeof channel.send === "function";
}

function mapDiscordError(error: unknown): never {
  if (isNotFound(error)) throw new MissingMessage();
  throw new DeleteFailed(
    error instanceof Error ? error.message : "Discord request failed",
  );
}

/** discord.js components carrying the reader jump buttons. */
export function readerComponents(view: any | any[]): any[] {
  const views = (Array.isArray(view) ? view : [view]).filter((entry) => entry != null);
  if (views.length === 0) return [];
  return [
    {
      type: 1,
      components: views.map((entry) =>
        entry.url
          ? {
              type: 2,
              style: 5,
              label: entry.label,
              url: entry.url,
              disabled: false,
            }
          : {
              type: 2,
              style: 2,
              label: entry.label,
              custom_id: entry.customId ?? "reader-jump-unavailable",
              disabled: true,
            },
      ),
    },
  ];
}

export class CapService {
  public readonly client: any;
  public readonly root: string;
  public readonly log: CapLog;
  public readonly now: () => Date;
  public readonly monotonic: () => number;
  public readonly tickMs: number;
  public readonly legacyDir: string | null;
  public readonly pistolId: string;
  public readonly saucyId: string;
  public readonly controllers = new Map<string, CapController>();
  public readonly resets = new Map<string, ResetState>();
  public timer: any = null;
  public ticking = false;

  constructor(options: CapServiceOptions) {
    this.client = options.client;
    this.root = defaultCapStateRoot(options.stateDir);
    this.log = options.log ?? ((message, error) => console.error(message, error ?? ""));
    this.now = options.now ?? (() => new Date());
    this.monotonic = options.monotonic ?? (() => performance.now());
    this.tickMs = options.tickMs ?? 1000;
    this.legacyDir = options.legacyDir ?? null;
    this.pistolId = options.pistolId ?? capPairIdsFromEnv().pistolId;
    this.saucyId = options.saucyId ?? capPairIdsFromEnv().saucyId;
  }

  get botId(): string {
    return String(this.client?.user?.id ?? this.client?.application?.id ?? "");
  }

  guildDir(guildId: string): string {
    return join(this.root, "guilds", String(guildId));
  }

  configPath(guildId: string): string {
    return join(this.guildDir(guildId), "config.json");
  }

  databasePath(guildId: string): string {
    return join(this.guildDir(guildId), "data.sqlite3");
  }

  controllerForChannel(channelId: string): CapController | null {
    for (const controller of this.controllers.values()) {
      if (!controller.retired && String(controller.channel?.id) === String(channelId)) {
        return controller;
      }
    }
    return null;
  }

  /**
   * Relocate the sticky summary below a reply Jarvis just sent to the tracked
   * channel, such as a tweet unfurl preview that is not a counted message.
   */
  noteReplyActivity(channelId: string | null | undefined): void {
    if (channelId == null) return;
    const controller = this.controllerForChannel(String(channelId));
    if (!controller) return;
    controller.dashboard.kick();
  }

  async resolveChannel(channelId: string): Promise<any> {
    const cached = this.client?.channels?.cache?.get?.(channelId);
    if (cached) return cached;
    return (await this.client?.channels?.fetch?.(channelId)) ?? null;
  }

  async legacyMigration(): Promise<MigrationEntry[]> {
    if (!this.legacyDir) return [];
    return migrateLegacyDir({ from: this.legacyDir, to: this.root, log: (m) => this.log(`cap-migrate: ${m}`) });
  }

  /** Load saved guild configs for guilds that opted into twitter-cap. */
  async loadConfigured(guildIds: Iterable<string>): Promise<string[]> {
    const loaded: string[] = [];
    if (this.legacyDir) {
      try {
        await this.legacyMigration();
      } catch (error) {
        this.log("cap: legacy migration failed; existing state kept", error);
      }
    }
    for (const guildId of guildIds) {
      if (!validSnowflakeString(String(guildId))) continue;
      if (this.controllers.has(String(guildId))) continue;
      if (!existsSync(this.configPath(String(guildId)))) continue;
      try {
        const controller = await this.openGuild(String(guildId));
        if (controller) loaded.push(String(guildId));
      } catch (error) {
        this.log(
          `cap: could not load guild ${guildId}; use /tweet_channel to repair`,
          error,
        );
      }
    }
    return loaded;
  }

  async openGuild(guildId: string): Promise<CapController | null> {
    const id = String(guildId);
    const config = readCapConfig(this.configPath(id));
    const channel = await this.resolveChannel(config.channelId);
    if (!isTextChannelLike(channel, id)) {
      throw new Error(`Monitored channel ${config.channelId} is not a server text channel.`);
    }
    const store = new CapStore(this.databasePath(id));
    let controller: CapController | null = null;
    // Sent summary messages, so status edits skip an extra fetch round trip.
    const statusObjects = new Map<string, any>();
    const deleteMessage = async (messageId: string) => {
      try {
        if (typeof channel.messages?.delete === "function") {
          await channel.messages.delete(String(messageId));
          return;
        }
        const message = await channel.messages.fetch(String(messageId));
        await message.delete();
      } catch (error) {
        if (controller?.retired) throw new DeleteFailed("Channel changed.");
        mapDiscordError(error);
      } finally {
        statusObjects.delete(String(messageId));
      }
    };
    const editStatus = async (messageId: string, text: string) => {
      try {
        const id = String(messageId);
        let message = statusObjects.get(id);
        if (!message) {
          message = await channel.messages.fetch(id);
          if (!message) throw new MissingMessage();
          statusObjects.set(id, message);
        }
        const controllerView = controller
          ? [controller.reader.todayView(), controller.reader.view()]
          : null;
        await message.edit({
          content: text,
          allowedMentions: ALLOWED_MENTIONS,
          ...(controllerView ? { components: readerComponents(controllerView) } : {}),
        });
      } catch (error) {
        if (error instanceof MissingMessage) throw error;
        if (controller?.retired) throw new DeleteFailed("Channel changed.");
        mapDiscordError(error);
      }
    };
    const sendStatus = async (text: string) => {
      try {
        const view = controller ? [controller.reader.todayView(), controller.reader.view()] : null;
        const sent = await channel.send({
          content: text,
          allowedMentions: ALLOWED_MENTIONS,
          ...(view ? { components: readerComponents(view) } : {}),
        });
        if (sent?.id != null) statusObjects.set(String(sent.id), sent);
        return String(sent?.id ?? "");
      } catch (error) {
        if (controller?.retired) throw new DeleteFailed("Channel changed.");
        mapDiscordError(error);
      }
    };
    const tracker = new Tracker(store, config.channelId, config.cap, config.timezone, {
      now: this.now,
      delete: deleteMessage,
      pistolId: this.pistolId,
      saucyId: this.saucyId,
    });
    const reader = new ReaderJump(store, {
      timezone: config.timezone,
      now: this.now,
      monotonic: this.monotonic,
      log: (message, error) => this.log(message, error),
    });
    const dashboard = new Dashboard(store, tracker, sendStatus, deleteMessage, {
      monotonic: this.monotonic,
      prepare: async () => {
        if (controller && controller.channel) reader.ensureScope(controller.channel);
      },
      edit: editStatus,
      signature: () => reader.signature(),
    });
    controller = {
      guildId: id,
      config,
      channel,
      store,
      tracker,
      dashboard,
      reader,
      recovery: new RestartRecovery(tracker, { monotonic: this.monotonic }),
      retired: false,
      sendStatus,
      deleteMessage,
      editStatus,
    };
    this.controllers.set(id, controller);
    return controller;
  }

  retire(controller: CapController): void {
    controller.retired = true;
    controller.tracker.retired = true;
    controller.reader.retired = true;
    controller.channel = null;
    if (this.controllers.get(controller.guildId) === controller) {
      this.controllers.delete(controller.guildId);
    }
    controller.store.close();
  }

  async start(): Promise<void> {
    if (this.timer) return;
    this.timer = setInterval(() => {
      this.tick().catch((error) => this.log("cap: refresh tick failed", error));
    }, this.tickMs);
    this.timer.unref?.();
    for (const controller of this.controllers.values()) {
      controller.recovery.request();
      controller.reader.requestReconcile();
    }
  }

  stop(): void {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
    for (const controller of [...this.controllers.values()]) this.retire(controller);
  }

  async tick(): Promise<void> {
    if (this.ticking) return;
    this.ticking = true;
    try {
      const botId = this.botId;
      for (const controller of [...this.controllers.values()]) {
        if (controller.retired || !controller.channel) continue;
        try {
          await controller.reader.refresh(controller.channel, botId, this.monotonic());
          await controller.dashboard.reconcile(controller.channel, botId);
          controller.dashboard.request();
          if (await controller.recovery.refresh(controller.channel, botId)) {
            controller.dashboard.kick();
          }
        } catch (error) {
          this.log(
            `cap: refresh failed in channel ${controller.channel?.id}; retrying next tick`,
            error,
          );
        }
      }
      const now = this.monotonic();
      for (const [token, state] of [...this.resets]) {
        if (state.used || now >= state.deadline) this.resets.delete(token);
      }
    } finally {
      this.ticking = false;
    }
  }

  // ---------- guild configuration ----------

  async configureChannel(
    guildId: string,
    channel: any,
    actor: any,
  ): Promise<string> {
    if (!isTextChannelLike(channel, guildId)) {
      throw new Error("Choose a text channel in the same server as this command.");
    }
    if (actor) {
      const permissions = channel.permissionsFor?.(actor);
      if (!hasPermission(permissions, "ManageGuild") && !hasPermission(permissions, "Administrator")) {
        throw new Error("You need Manage Server or Administrator to set this server’s channel.");
      }
    }
    const missing = this.missingBotPermissions(channel);
    if (missing.length) throw new Error(`Missing bot permissions: ${missing.join(", ")}`);

    const existing = this.controllers.get(String(guildId));
    if (existing && String(existing.channel?.id) === String(channel.id)) {
      return `Already tracking <#${channel.id}> in this server. Use /tweet_help.`;
    }
    const previous = existsSync(this.configPath(String(guildId)))
      ? readCapConfig(this.configPath(String(guildId)))
      : null;
    const config: CapConfig = {
      channelId: String(channel.id),
      cap: previous?.cap ?? DEFAULT_CAP,
      timezone: previous?.timezone ?? DEFAULT_TIMEZONE,
    };
    writeCapConfig(this.configPath(String(guildId)), config);
    if (existing) this.retire(existing);
    const controller = await this.openGuild(String(guildId));
    if (!controller) throw new Error("Could not open the message-cap store.");
    controller.recovery.request();
    controller.reader.requestReconcile();
    return `Now tracking <#${channel.id}> for this server. Saved for restarts. Slash commands ready: /tweet_help.`;
  }

  missingBotPermissions(channel: any): string[] {
    const guild = channel?.guild;
    const me = guild?.members?.me;
    const permissions = channel?.permissionsFor?.(me);
    const required = ["ViewChannel", "SendMessages", "ReadMessageHistory", "ManageMessages"];
    return required.filter((name) => !hasPermission(permissions, name)).map((name) =>
      name.replace(/[A-Z]/g, (ch) => `_${ch.toLowerCase()}`),
    );
  }

  // ---------- message routing ----------

  /** Returns true when the message was a setup command handled by this service. */
  async handleMessage(message: any, capabilities: Set<string>): Promise<boolean> {
    if (!message?.guildId || message.webhookId != null) return false;
    const guildId = String(message.guildId);
    const content = String(message.content ?? "");
    const words = content.toLowerCase().split(/\s+/).filter(Boolean);
    const botId = this.botId;
    const mentioned =
      words.length > 0 && (words[0] === `<@${botId}>` || words[0] === `<@!${botId}>`);
    if (mentioned && words[1] === "channel") {
      if (!capabilities.has("twitter-cap")) return false;
      const text = await this.channelSetupReply(message, guildId, words);
      await this.replyMessage(message, text);
      return true;
    }
    if (!capabilities.has("twitter-cap")) return false;
    const controller = this.controllers.get(guildId);
    if (!controller || controller.retired) return false;
    if (String(message.channelId) !== String(controller.channel.id)) return false;
    if (String(message.author?.id ?? "") === botId) return false;
    const ownId = botId;
    try {
      if (controller.reader.readerId !== null && controller.reader.sourceId !== null) {
        controller.reader.ensureScope(controller.channel);
        controller.reader.observe(message, ownId);
      }
      const authorId = String(message.author?.id ?? "");
      const authorName = String(
        message.author?.displayName ?? message.author?.username ?? "",
      );
      const createdAt = new Date(message.createdAt ?? message.created_at ?? this.now());
      const replyTo =
        message.reference &&
        String(message.reference.channelId ?? message.reference.channel_id ?? "") ===
          String(controller.channel.id)
          ? String(message.reference.messageId ?? message.reference.message_id ?? "")
          : null;
      await controller.tracker.process(
        String(message.id),
        authorId,
        authorName,
        createdAt,
        { replyTo, content: String(message.content ?? "") },
      );
      // Every new channel message pushes the summary up, counted or not: the
      // tweet source's chat text and reset-suppressed messages still sit below it.
      controller.dashboard.kick();
    } catch (error) {
      this.log(
        `cap: database update failed in channel ${controller.channel?.id}; stopping this guild's tracking`,
        error,
      );
      this.retire(controller);
    }
    return false;
  }

  async channelSetupReply(message: any, guildId: string, words: string[]): Promise<string> {
    if (!message.member) return "Use this command as a server member.";
    const channel = message.channel;
    const permissions = channel?.permissionsFor?.(message.member);
    if (
      !hasPermission(permissions, "ManageGuild") &&
      !hasPermission(permissions, "Administrator")
    ) {
      return "You need Manage Server or Administrator permission to set the channel.";
    }
    if (words.length !== 3) {
      return "Use @bot channel here, or @bot channel #channel (select the channel mention).";
    }
    const raw = words[2]!;
    let channelId: string;
    if (raw === "here") {
      channelId = String(message.channelId);
    } else {
      const id = raw.replace(/^<#/, "").replace(/>$/, "");
      if (!/^\d+$/.test(id)) {
        return "Enter a valid channel ID, channel mention, or here.";
      }
      channelId = id;
    }
    try {
      const target = await this.resolveChannel(channelId);
      if (!target) return "Enter a valid channel ID, channel mention, or here.";
      return await this.configureChannel(guildId, target, message.member);
    } catch (error) {
      if (error instanceof Error && /^(Choose|You need|Missing bot)/.test(error.message)) {
        return error.message;
      }
      return "Channel setup failed. Check the ID, bot permissions, connection, and config file access; then retry.";
    }
  }

  async replyMessage(message: any, text: string): Promise<void> {
    try {
      await message.reply({ content: text, allowedMentions: ALLOWED_MENTIONS });
    } catch (error) {
      this.log("cap: cannot send setup feedback; check Send Messages permission", error);
    }
  }

  // ---------- interactions ----------

  async handleInteraction(interaction: any, capabilities: Set<string>): Promise<boolean> {
    const customId = String(interaction.customId ?? "");
    if (interaction.isButton?.() && customId.startsWith("capreset:")) {
      if (!capabilities.has("twitter-cap")) return false;
      await this.handleResetButton(interaction, customId);
      return true;
    }
    if (!interaction.isChatInputCommand?.()) return false;
    const name = String(interaction.commandName ?? "");
    if (!name.startsWith("tweet_")) return false;
    if (!capabilities.has("twitter-cap")) return false;
    try {
      await this.runCapCommand(interaction, name);
    } catch (error) {
      const text =
        error instanceof Error && error.message
          ? error.message
          : "Could not complete that command. Check bot logs/storage and try again; use /tweet_status to verify the current state.";
      this.log(`cap: ${name} failed`, error);
      await this.respond(interaction, text);
    }
    return true;
  }

  async respond(interaction: any, text: string, components?: any[]): Promise<void> {
    const payload: any = {
      content: text,
      ephemeral: true,
      allowedMentions: ALLOWED_MENTIONS,
      ...(components ? { components } : {}),
    };
    try {
      if (interaction.deferred || interaction.replied) {
        await interaction.followUp(payload);
      } else {
        await interaction.reply(payload);
      }
    } catch (error) {
      this.log("cap: could not send interaction response", error);
    }
  }

  async defer(interaction: any): Promise<void> {
    try {
      if (!interaction.deferred && !interaction.replied) {
        await interaction.deferReply({ ephemeral: true });
      }
    } catch {}
  }

  async runCapCommand(interaction: any, name: string): Promise<void> {
    const guildId = String(interaction.guildId ?? "");
    const controller = this.controllers.get(guildId) ?? null;
    if (name === "tweet_channel") {
      const channel = interaction.options.getChannel?.("channel");
      if (!channel) {
        await this.respond(interaction, "Choose a text channel in the same server as this command.");
        return;
      }
      await this.defer(interaction);
      let text: string;
      try {
        text = await this.configureChannel(guildId, channel, interaction.member);
      } catch (error) {
        text =
          error instanceof Error && error.message
            ? error.message
            : "Choose a text channel in the same server as this command.";
      }
      await this.respond(interaction, text);
      return;
    }

    const permission = this.permissionError(interaction, controller, {
      moderator:
        name === "tweet_reader" ||
        name === "tweet_source" ||
        name === "tweet_member_limit" ||
        name === "tweet_default_limit" ||
        name === "tweet_exempt" ||
        name === "tweet_reset",
      target: name === "tweet_status" ? null : interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user") ?? null,
    });
    if (permission) {
      await this.respond(interaction, permission);
      return;
    }
    if (!controller) {
      await this.respond(interaction, "Set this server’s channel with /tweet_channel first.");
      return;
    }
    const canonicalChannel = String(controller.channel.id);

    switch (name) {
      case "tweet_reader": {
        const user = interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user") ?? null;
        if (user?.bot) {
          await this.respond(interaction, "Choose a person whose reactions should mark tweets as seen.");
          return;
        }
        await this.defer(interaction);
        await controller.tracker.lock.run(() => {
          controller.tracker._rollover();
          controller.reader.setReader(user ? String(user.id) : null);
          controller.tracker.revision++;
        });
        const text = user
          ? `The summary jump button now follows **${escapeMarkdown(user.displayName ?? user.username)}**. With /tweet_source set, it opens today’s oldest post from that source they haven’t reacted to. Updates on the next summary refresh; selection survives restarts.`
          : "Jump button removed.";
        await this.respond(interaction, text);
        return;
      }
      case "tweet_source": {
        const user = interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user") ?? null;
        await this.defer(interaction);
        await controller.tracker.lock.run(() => {
          controller.tracker._rollover();
          controller.reader.setSource(user ? String(user.id) : null);
          controller.tracker.revision++;
        });
        const text = user
          ? `Jump source set to **${escapeMarkdown(user.displayName ?? user.username)}**. Only their posts are jump targets. Set /tweet_reader to choose whose reactions mark them seen. Updates on the next summary refresh; selection survives restarts.`
          : "Jump source cleared; button removed.";
        await this.respond(interaction, text);
        return;
      }
      case "tweet_member_limit": {
        const user = interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user");
        const limit = Number(interaction.options.getInteger?.("limit") ?? 0);
        await this.defer(interaction);
        if (!user) {
          await this.respond(interaction, "Choose a server member, including a bot account.");
          return;
        }
        if (limit < 1) {
          await this.respond(interaction, "Choose a positive daily limit.");
          return;
        }
        const old = await controller.tracker.setUserCap(String(user.id), limit);
        const previous = old !== null && old !== undefined ? `${old}/day` : "unlimited";
        await this.respond(
          interaction,
          `Personal cap for ${escapeMarkdown(user.displayName ?? user.username)}: **${previous} → ${limit}/day** in <#${canonicalChannel}>. Counts kept; applies to future messages. Use /tweet_exempt to exempt them from caps.`,
        );
        return;
      }
      case "tweet_default_limit": {
        const limit = Number(interaction.options.getInteger?.("limit") ?? 0);
        await this.defer(interaction);
        if (limit < 1) {
          await this.respond(interaction, "Choose a positive daily limit.");
          return;
        }
        await controller.tracker.lock.run(() => {
          controller.tracker._rollover();
          const current = readCapConfig(this.configPath(guildId));
          if (
            String(current.channelId) !== canonicalChannel ||
            current.timezone !== controller.tracker.timezone
          ) {
            throw new Error(
              "Local channel/timezone settings changed. Restart the bridge before changing the default cap.",
            );
          }
          const old = controller.tracker.cap;
          writeCapConfig(this.configPath(guildId), { ...current, cap: limit });
          controller.tracker.cap = limit;
          controller.tracker.revision++;
          (controller.config as CapConfig).cap = limit;
          (interaction as any).__oldCap = old;
        });
        const old = (interaction as any).__oldCap;
        await this.respond(
          interaction,
          `Channel default: **${old} → ${limit}/day** in <#${canonicalChannel}>. Personal caps and counts kept. Applies to future messages.`,
        );
        return;
      }
      case "tweet_exempt": {
        const user = interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user");
        await this.defer(interaction);
        if (!user) {
          await this.respond(interaction, "Choose a server member, including a bot account.");
          return;
        }
        const [changed, old] = await controller.tracker.clearUserCap(String(user.id));
        const text = changed
          ? `Cap cleared: **${old !== null && old !== undefined ? `${old}/day` : "channel default"} → unlimited** for this member. Counts kept.`
          : "This member is already exempt from caps. Nothing changed.";
        await this.respond(
          interaction,
          `${escapeMarkdown(user.displayName ?? user.username)} in <#${canonicalChannel}>: ${text}`,
        );
        return;
      }
      case "tweet_status": {
        const target =
          interaction.options.getMember?.("user") ??
          interaction.options.getUser?.("user") ??
          interaction.member ??
          interaction.user;
        await this.defer(interaction);
        await controller.tracker.lock.run(() => {
          controller.tracker._rollover();
          const tracker = controller.tracker;
          const uid = String(target.id);
          const row = tracker.users.get(uid);
          const name = row?.name ?? String(target.displayName ?? target.username ?? "");
          const sent = row?.sent ?? 0;
          const retained = tracker.retained.get(uid)?.size ?? 0;
          const cap = tracker.capFor(uid);
          const source =
            cap === null
              ? "cap exemption"
              : tracker.overrides.has(uid)
                ? "personal override"
                : "channel default";
          const resetAt = tracker.resetAt(uid);
          const window = resetAt
            ? `since reset <t:${Math.floor(Date.parse(resetAt) / 1000)}:f>`
            : `today (${tracker.day})`;
          const midnight = tracker.nextReset(tracker.timezone);
          const unix = Math.floor(midnight.getTime() / 1000);
          const pairedUser = controller.tracker.isPaired(uid);
          const displayCap =
            cap === null ? "Unlimited" : pairedUser ? `${cap} retained` : `${cap}/day`;
          const used = pairedUser ? retained : sent;
          const remaining = cap === null ? "unlimited" : String(Math.max(0, cap - used));
          (interaction as any).__statusText =
            `**${escapeMarkdown(name)} · ${window}**\n` +
            `Channel: <#${canonicalChannel}>\n` +
            `Cap: **${displayCap}** · ${source}\n` +
            `**${sent} sent · ${retained} retained · ${remaining} remaining**\n` +
            `Next reset: <t:${unix}:f> (<t:${unix}:R>) · ${tracker.timezone}\n` +
            (cap === null
              ? "You are exempt from cap deletions."
              : pairedUser
                ? "Above the retained cap, an older eligible message or tweet pair is replaced; your new message and its reply source stay."
                : "After the allowance is used, each new message replaces one random eligible message of yours. If it is your only tracked message, it stays.");
        });
        await this.respond(interaction, (interaction as any).__statusText);
        return;
      }
      case "tweet_reset": {
        const user = interaction.options.getMember?.("user") ?? interaction.options.getUser?.("user") ?? null;
        await this.defer(interaction);
        const uid = user ? String(user.id) : null;
        const label = user
          ? escapeMarkdown(user.displayName ?? user.username)
          : `**everyone in <#${canonicalChannel}>**`;
        let window: unknown[];
        await controller.tracker.lock.run(() => {
          controller.tracker._rollover();
          window = controller.tracker.windowToken(uid);
        });
        const token = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 8)}`;
        this.resets.set(token, {
          guildId,
          ownerId: String(interaction.user?.id ?? ""),
          channelId: canonicalChannel,
          userId: uid,
          window: window!,
          label,
          deadline: this.monotonic() + RESET_TIMEOUT_MS,
          used: false,
        });
        await this.respond(
          interaction,
          `Reset counters for ${label}?\nThis starts a fresh allowance. Existing messages stay and are excluded from future random deletions. Caps stay unchanged.\nOnly you can confirm, within **30 seconds**.`,
          [
            {
              type: 1,
              components: [
                {
                  type: 2,
                  style: 4,
                  label: "Reset counters",
                  custom_id: `capreset:${token}:confirm`,
                },
                {
                  type: 2,
                  style: 2,
                  label: "Cancel",
                  custom_id: `capreset:${token}:cancel`,
                },
              ],
            },
          ],
        );
        return;
      }
      case "tweet_help": {
        await this.respond(
          interaction,
          "**Daily message cap · this server**\n" +
            "`/tweet_channel channel:#channel` — set this server’s channel (Manage Server).\n" +
            "`/tweet_status` — your allowance; choose a member to inspect theirs.\n" +
            "**Moderators · Manage Messages required**\n" +
            "`/tweet_source user:@SaucyBot` — jump only to their posts; omit user to disable.\n" +
            "`/tweet_reader user:@member` — direct jump in the summary using their reactions; omit user to disable.\n" +
            "`/tweet_member_limit user:@member limit:25` — persistent personal cap.\n" +
            "`/tweet_default_limit limit:50` — default for members without an override.\n" +
            "`/tweet_exempt user:@member` — exempt them from all caps.\n" +
            "`/tweet_reset user:@member` — fresh counters for one member.\n" +
            "`/tweet_reset` — fresh counters for everyone; confirmation required.\n\n" +
            `Use commands in <#${canonicalChannel}>. Each message after your allowance replaces one random eligible message of yours, possibly the new one. If it is your only tracked message, it stays. Counters reset at midnight in ${controller.tracker.timezone}. Manual resets keep existing messages but exclude them from the new window. Personal caps persist until changed or the member is exempted with /tweet_exempt.`,
        );
        return;
      }
      default:
        await this.respond(interaction, "Unknown cap command.");
    }
  }

  permissionError(
    interaction: any,
    controller: CapController | null,
    options: { moderator?: boolean; target?: any } = {},
  ): string | null {
    if (!controller) {
      return "Set this server’s channel with /tweet_channel first.";
    }
    const channel = controller.channel;
    if (String(interaction.guildId ?? "") !== String(channel.guild?.id ?? controller.guildId)) {
      return `Use this command in the monitored channel <#${channel.id}>.`;
    }
    if (String(interaction.channelId ?? "") !== String(channel.id)) {
      return `Use this command in the monitored channel <#${channel.id}>.`;
    }
    const actor = interaction.member;
    if (!actor) {
      return "This command is available to server members in the monitored channel.";
    }
    if (options.moderator) {
      const permissions = channel.permissionsFor?.(actor);
      if (!hasPermission(permissions, "ManageMessages") && !hasPermission(permissions, "Administrator")) {
        return "You need **Manage Messages** permission in this channel to change caps or reset counters.";
      }
    }
    const target = options.target;
    if (target?.id != null && this.botId && String(target.id) === this.botId) {
      return "My own messages are excluded to keep the scoreboard and command replies working. Choose another member or bot.";
    }
    return null;
  }

  async handleResetButton(interaction: any, customId: string): Promise<void> {
    const match = /^capreset:([^:]+):(confirm|cancel)$/.exec(customId);
    if (!match) return;
    const [, token, action] = match as unknown as [string, string, "confirm" | "cancel"];
    const state = this.resets.get(token);
    if (!state) {
      await this.respond(interaction, "This reset confirmation has expired or already been used. Run /tweet_reset again.");
      return;
    }
    if (String(interaction.user?.id ?? "") !== state.ownerId) {
      await this.respond(interaction, "Only the moderator who requested this reset can use these buttons.");
      return;
    }
    const controller = this.controllers.get(state.guildId);
    if (!controller || controller.retired) {
      await this.respond(interaction, "This reset confirmation has expired or already been used. Run /tweet_reset again.");
      return;
    }
    const permission = this.permissionError(interaction, controller, {
      moderator: action === "confirm",
    });
    if (permission) {
      await this.respond(interaction, permission);
      return;
    }
    await this.defer(interaction);
    if (state.used || this.monotonic() >= state.deadline) {
      await this.respond(interaction, "This reset confirmation has expired or already been used. Run /tweet_reset again.");
      return;
    }
    state.used = true;
    this.resets.delete(token);
    if (action === "cancel") {
      await this.respond(interaction, "Reset cancelled. Nothing changed.");
      return;
    }
    try {
      await controller.tracker.reset(state.userId, {
        expectedWindow: state.window,
        validate: async () => {
          if (this.monotonic() >= state.deadline) {
            throw new Error("Reset confirmation expired while waiting. Nothing changed; run /tweet_reset again.");
          }
          const guild = controller.channel?.guild;
          const member = await guild?.members?.fetch?.(interaction.user.id);
          const permissions = controller.channel?.permissionsFor?.(member ?? interaction.member);
          if (!hasPermission(permissions, "ManageMessages") && !hasPermission(permissions, "Administrator")) {
            throw new Error(
              "You need **Manage Messages** permission in this channel to change caps or reset counters.",
            );
          }
        },
      });
      await this.respond(
        interaction,
        `Reset complete for ${state.label}. Counters now show **since reset**. Existing messages and cap settings were kept.`,
      );
    } catch (error) {
      const text =
        error instanceof Error && error.message
          ? error.message
          : "Reset failed. Check database access and use /tweet_status before retrying.";
      await this.respond(interaction, text);
    }
  }

  // ---------- raw gateway events ----------

  async handleRaw(packet: any): Promise<boolean> {
    const type = String(packet?.t ?? "");
    const data = packet?.d ?? {};
    const channelId = String(data.channel_id ?? "");
    const controller = this.controllerForChannel(channelId);
    if (!controller) return false;
    switch (type) {
      case "MESSAGE_DELETE": {
        await this.removed(controller, [String(data.id)]);
        return true;
      }
      case "MESSAGE_DELETE_BULK": {
        await this.removed(controller, (data.ids ?? []).map((id: any) => String(id)));
        return true;
      }
      case "MESSAGE_REACTION_ADD": {
        if (String(data.user_id) !== String(controller.reader.readerId)) return false;
        controller.reader.reaction(data.message_id, true);
        controller.tracker.revision++;
        controller.dashboard.request();
        return true;
      }
      case "MESSAGE_REACTION_REMOVE": {
        if (String(data.user_id) !== String(controller.reader.readerId)) return false;
        controller.reader.reaction(data.message_id, null);
        controller.tracker.revision++;
        controller.dashboard.request();
        return true;
      }
      case "MESSAGE_REACTION_REMOVE_ALL": {
        controller.reader.reaction(data.message_id, false);
        controller.tracker.revision++;
        controller.dashboard.request();
        return true;
      }
      case "MESSAGE_REACTION_REMOVE_EMOJI": {
        controller.reader.reaction(data.message_id, null);
        controller.tracker.revision++;
        controller.dashboard.request();
        return true;
      }
      default:
        return false;
    }
  }

  async removed(controller: CapController, ids: string[]): Promise<void> {
    try {
      controller.reader.removed(ids);
      controller.dashboard.removed(ids);
      await controller.tracker.removed(ids);
      controller.dashboard.request();
    } catch (error) {
      this.log(
        `cap: deletion accounting failed in channel ${controller.channel?.id}; stopping this guild's tracking`,
        error,
      );
      this.retire(controller);
    }
  }
}
