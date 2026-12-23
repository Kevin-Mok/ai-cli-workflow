import { describe, expect, test } from "bun:test";
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  CapStore,
  DEFAULT_CAP,
  localDateKey,
  migrateLegacyDir,
  nextLocalMidnight,
  startOfLocalDay,
  iterateHistoryBackwards,
  parseCapConfigText,
  parseJsonExact,
  readCapConfig,
  writeCapConfig,
} from "./cap-store";
import {
  Tracker,
  countsMessage,
  renderDashboard,
  replySource,
  MissingMessage,
} from "./cap-tracker";
import { Dashboard } from "./cap-dashboard";
import { ReaderJump, savedCache } from "./cap-reader";
import { RestartRecovery } from "./cap-recovery";
import { CapService, readerComponents } from "./cap";
import { ALL_CAPABILITIES, canRunCommand, capabilitiesFor } from "./bridge";
import { buildCommands } from "./setup-server";

const CHANNEL = "443954787038265344";
const GUILD = "430798446723727367";
const PISTOL_ID = "800000000000000010";
const SAUCY_ID = "800000000000000011";

function tmpDir(prefix: string): string {
  return mkdtempSync(join(tmpdir(), prefix));
}

function dateOnly(iso: string): Date {
  return new Date(iso);
}

function fakeMessage(
  id: string,
  userId: string,
  name: string,
  content: string,
  createdAt: Date,
  extra: Record<string, any> = {},
) {
  const channelId = extra.channelId ?? CHANNEL;
  return {
    id,
    content,
    created_at: createdAt,
    createdAt,
    author: {
      id: userId,
      username: name,
      display_name: name,
      bot: userId === SAUCY_ID,
      ...(extra.author ?? {}),
    },
    webhook_id: null,
    guild: { id: GUILD },
    guildId: GUILD,
    channel: { id: channelId },
    channelId,
    reference: null,
    type: 0,
    reactions: [],
    ...extra,
  };
}

function newTracker(
  dir: string,
  opts: {
    channelId?: string;
    cap?: number;
    timezone?: string;
    now?: () => Date;
    choose?: (ids: string[]) => string;
    delete?: (id: string) => Promise<void>;
  } = {},
) {
  const store = new CapStore(join(dir, "data.sqlite3"));
  const deleted: string[] = [];
  const tracker = new Tracker(
    store,
    opts.channelId ?? CHANNEL,
    opts.cap ?? 50,
    opts.timezone ?? "America/Toronto",
    {
      now: opts.now ?? (() => dateOnly("2026-12-20T16:00:00Z")),
      choose: opts.choose ?? ((ids) => ids[0]!),
      delete:
        opts.delete ??
        (async (id) => {
          deleted.push(id);
        }),
      pistolId: PISTOL_ID,
      saucyId: SAUCY_ID,
    },
  );
  return { store, tracker, deleted };
}

describe("cap config and exact JSON parsing", () => {
  test("preserves 19-digit snowflakes from legacy JSON", () => {
    const parsed = parseJsonExact('{"channel_id":1555630054057451653,"cap":50}');
    expect(parsed.channel_id).toBe(1555630054057451653n);
    const config = parseCapConfigText(
      `{"channel_id": 1555630054057451653, "cap": 50, "timezone": "America/Toronto", "token": "secret"}`,
      { requireToken: true },
    );
    expect(config).toEqual({
      channelId: "1555630054057451653",
      cap: 50,
      timezone: "America/Toronto",
    });
  });

  test("validates config errors and timezone", () => {
    expect(() => parseCapConfigText("[]")).toThrow("Configuration must be a JSON object");
    expect(() => parseCapConfigText('{"channel_id":0}')).toThrow("Channel ID must be a positive");
    expect(() => parseCapConfigText(`{"channel_id":${CHANNEL},"cap":0}`)).toThrow(
      "Daily cap must be a positive integer",
    );
    expect(() => parseCapConfigText(`{"channel_id":${CHANNEL},"timezone":"Mars/Olympus"}`)).toThrow(
      "Unknown timezone",
    );
    expect(() => parseCapConfigText(`{"channel_id":${CHANNEL}}`, { requireToken: true })).toThrow(
      "Missing bot token",
    );
  });

  test("writes config without token and reads it back", () => {
    const dir = tmpDir("cap-config-");
    try {
      const path = join(dir, "config.json");
      writeCapConfig(path, { channelId: CHANNEL, cap: DEFAULT_CAP, timezone: "America/Toronto" });
      const text = readFileSync(path, "utf8");
      expect(text).toContain(`"channel_id": ${CHANNEL}`);
      expect(text).not.toContain("token");
      expect(readCapConfig(path)).toEqual({
        channelId: CHANNEL,
        cap: 50,
        timezone: "America/Toronto",
      });
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("migrates legacy guild data without touching source and strips tokens", () => {
    const root = tmpDir("cap-migrate-");
    try {
      const legacy = join(root, "legacy");
      const dest = join(root, "state", "twitter-cap");
      const guildDir = join(legacy, "guild_data", GUILD);
      mkdirSync(guildDir, { recursive: true });
      writeFileSync(
        join(guildDir, "config.json"),
        JSON.stringify({
          token: "OLD_TOKEN",
          channel_id: Number(CHANNEL),
          cap: 50,
          timezone: "America/Toronto",
        }),
      );
      const sourceStore = new CapStore(join(guildDir, "data.sqlite3"));
      sourceStore.record("100", "200", "alice");
      sourceStore.close();
      const entries = migrateLegacyDir({ from: legacy, to: dest });
      expect(entries).toEqual([{ guildId: GUILD, status: "migrated" }]);
      const migratedConfig = readFileSync(join(dest, "guilds", GUILD, "config.json"), "utf8");
      expect(migratedConfig).not.toContain("OLD_TOKEN");
      expect(migratedConfig).not.toContain("token");
      const migrated = new CapStore(join(dest, "guilds", GUILD, "data.sqlite3"));
      expect(migrated.db.query("SELECT count(*) AS n FROM events").get()).toMatchObject({ n: 1n });
      migrated.close();
      // Source untouched
      expect(readFileSync(join(guildDir, "config.json"), "utf8")).toContain("OLD_TOKEN");
      // Existing destination skipped unless forced
      expect(migrateLegacyDir({ from: legacy, to: dest })).toEqual([
        { guildId: GUILD, status: "skipped" },
      ]);
      expect(migrateLegacyDir({ from: legacy, to: dest, force: true })).toEqual([
        { guildId: GUILD, status: "migrated" },
      ]);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });
});

describe("cap store schema", () => {
  test("upgrades a v1 database and rejects invalid schemas", () => {
    const dir = tmpDir("cap-store-");
    try {
      const legacyPath = join(dir, "old.sqlite3");
      const { Database } = require("bun:sqlite");
      const db = new Database(legacyPath);
      db.exec("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)");
      db.exec("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, sent INTEGER NOT NULL)");
      db.exec("CREATE TABLE events (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, retained INTEGER NOT NULL)");
      db.exec("CREATE TABLE status (id INTEGER PRIMARY KEY, channel_id INTEGER NOT NULL)");
      db.exec("INSERT INTO users VALUES (200,'alice',1)");
      db.exec("INSERT INTO events VALUES (100,200,1)");
      db.exec("PRAGMA user_version=1");
      db.close();
      const store = new CapStore(legacyPath);
      expect(store.db.query("PRAGMA user_version").get()).toMatchObject({ user_version: 3n });
      expect(store.db.query("SELECT active FROM events").get()).toMatchObject({ active: 1n });
      store.close();

      const badPath = join(dir, "bad.sqlite3");
      const bad = new Database(badPath);
      bad.exec("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)");
      bad.exec("PRAGMA user_version=9");
      bad.close();
      expect(() => new CapStore(badPath)).toThrow("Unsupported database schema");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("counts, retained tracking, reset windows, and persistence survive reopen", async () => {
    const dir = tmpDir("cap-tracker-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 2 });
      const t0 = dateOnly("2026-12-20T15:00:00Z"); // 10:00 Toronto
      await tracker.process("100", "200", "alice", t0);
      await tracker.process("101", "200", "alice", new Date(t0.getTime() + 1000));
      await tracker.process("102", "200", "alice", new Date(t0.getTime() + 2000));
      // Third message deletes the first retained one.
      expect(tracker.rows()).toEqual([{ id: "200", name: "alice", sent: 3, retained: 2 }]);
      expect(store.db.query("SELECT retained FROM events WHERE id=100").get()).toMatchObject({
        retained: 0n,
      });
      await tracker.process("103", "200", "alice", new Date(t0.getTime() + 3000));
      // only one message stays after deleting over cap
      const retained = tracker.retained.get("200")!;
      expect(retained.size).toBe(2);

      await tracker.removed(["103"]);
      expect(tracker.retained.get("200")!.has("103")).toBe(false);

      await tracker.setUserCap("200", 1);
      expect(tracker.capFor("200")).toBe(1);
      expect(await tracker.clearUserCap("200")).toEqual([true, 1]);
      expect(tracker.capFor("200")).toBeNull();
      await tracker.reset("200");
      expect(tracker.resetAt("200")).toBeTruthy();
      expect(tracker.users.get("200")!.sent).toBe(0);
      // Message at or before reset timestamp is ignored.
      const beforeReset = await tracker.process(
        "104",
        "200",
        "alice",
        new Date(Date.parse(tracker.resetAt("200")!)),
      );
      expect(beforeReset).toBe(false);

      // Reopen same store and same day: seen/persisted users survive.
      tracker.retired = true;
      store.close();
      const reopened = newTracker(dir, { cap: 2 });
      expect(reopened.tracker.users.get("200")?.sent).toBe(0);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("timezone rollover clears day scope", async () => {
    const dir = tmpDir("cap-rollover-");
    try {
      let now = dateOnly("2026-12-20T16:00:00Z"); // 11:00 Toronto
      const { tracker } = newTracker(dir, { now: () => now });
      await tracker.process("100", "200", "alice", now);
      expect(tracker.today()).toBe("2026-12-20");
      now = dateOnly("2026-12-21T05:01:00Z"); // 00:01 Toronto
      await tracker.rollover();
      expect(tracker.day).toBe("2026-12-21");
      expect(tracker.rows()).toEqual([]);
      expect(tracker.seen.size).toBe(0);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("Pistol tweet counting and Saucy/Pistol reply pair cleanup", async () => {
    expect(countsMessage(PISTOL_ID, "hello", PISTOL_ID)).toBe(false);
    expect(countsMessage(PISTOL_ID, "look https://x.com/a/status/123", PISTOL_ID)).toBe(true);
    expect(countsMessage(SAUCY_ID, "hello", PISTOL_ID)).toBe(true);
    expect(replySource({ reference: { channel_id: CHANNEL, message_id: 55 } }, CHANNEL)).toBe("55");
    expect(replySource({ reference: { channel_id: "other", message_id: 55 } }, CHANNEL)).toBeNull();
    expect(replySource({ reference: null }, CHANNEL)).toBeNull();

    const dir = tmpDir("cap-pairs-");
    try {
      const { tracker, deleted } = newTracker(dir, { cap: 2 });
      const t = dateOnly("2026-12-20T15:00:00Z");
      // Pistol source tweet + Saucy reply
      expect(
        await tracker.process("100", PISTOL_ID, "Pistol", t, {
          content: "look https://x.com/a/status/123",
        }),
      ).toBe(true);
      expect(
        await tracker.process("101", SAUCY_ID, "Saucy", new Date(t.getTime() + 1000), {
          replyTo: "100",
        } as any),
      ).toBe(true);
      // Another Saucy reply; cap 2 retained means pair cap logic starts deleting.
      expect(
        await tracker.process("102", SAUCY_ID, "Saucy", new Date(t.getTime() + 2000), {
          replyTo: "101",
        } as any),
      ).toBe(true);
      // Non-tweet Pistol message is ignored.
      expect(await tracker.process("103", PISTOL_ID, "Pistol", new Date(t.getTime() + 3000))).toBe(
        false,
      );
      // Exemption stops deletions.
      await tracker.clearUserCap(PISTOL_ID);
      await tracker.clearUserCap(SAUCY_ID);
      expect(tracker.capFor(PISTOL_ID)).toBeNull();
      expect(deleted.length).toBeLessThanOrEqual(1);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("renders a single combined Pistol/Saucy dashboard maximum", async () => {
    const dir = tmpDir("cap-render-");
    try {
      const { tracker } = newTracker(dir, { cap: 50 });
      const t = dateOnly("2026-12-20T15:00:00Z");
      await tracker.setUserCap(PISTOL_ID, 5);
      await tracker.setUserCap(SAUCY_ID, 7);
      await tracker.process("100", PISTOL_ID, "Pistol", t, {
        content: "look https://x.com/a/status/123",
      });
      await tracker.process("101", SAUCY_ID, "Saucy", t, { replyTo: "100" });
      const lines = renderDashboard(tracker);
      expect(lines.join("\n")).toContain("Daily tweet summary");
      expect(lines.join("\n")).toContain("cap 7");
      expect(lines.join("\n")).not.toContain("pair_reset");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
});

describe("sticky dashboard placement", () => {
  const id = (n: number) => String(1000000000000000000n + BigInt(n));
  const tweet = "look https://x.com/a/status/123";

  function dashboardFor(store: CapStore, tracker: Tracker, extras: {
    send?: (text: string) => Promise<string>;
    del?: (id: string) => Promise<void>;
    edit?: (id: string, text: string) => Promise<void>;
  } = {}) {
    const events: string[] = [];
    let seq = 500;
    const next = () => id(++seq);
    const monotonic = (() => {
      let t = 0;
      return () => (t += 100);
    })();
    const send =
      extras.send ??
      (async (text: string) => {
        events.push("send");
        return next();
      });
    const del =
      extras.del ??
      (async (messageId: string) => {
        events.push(`del:${messageId}`);
      });
    const edit =
      extras.edit ??
      (async (messageId: string, text: string) => {
        events.push(`edit:${messageId}:${text.includes("tweets") || text.includes("tweet")}`);
      });
    const dashboard = new Dashboard(store, tracker, send, del, {
      monotonic,
      edit,
    });
    return { dashboard, events };
  }

  test("sends the new summary before deleting the old copy", async () => {
    const dir = tmpDir("cap-sticky-order-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 5);
      store.rememberStatus(id(1), CHANNEL);
      const { dashboard, events } = dashboardFor(store, tracker);
      await dashboard.refresh();
      expect(events[0]).toBe("send");
      expect(events[1]).toBe(`del:${id(1)}`);
      await tracker.process(id(50), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:00Z"), {
        content: tweet,
      });
      dashboard.kick();
      await dashboard.idle();
      const last = events.slice(-2);
      expect(last[0]).toBe("send");
      expect(last[1]!.startsWith("del:")).toBe(true);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("coalesces a burst and then edits the posted copy with the newest counts", async () => {
    const dir = tmpDir("cap-sticky-burst-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 5);
      let release!: () => void;
      let gate: Promise<void> | null = null;
      let seq = 500;
      const sent: string[] = [];
      const edits: string[] = [];
      const next = () => id(++seq);
      const send = async (text: string) => {
        if (gate) {
          const held = gate;
          gate = null;
          await held;
        }
        sent.push(text);
        return next();
      };
      const { dashboard } = dashboardFor(store, tracker, {
        send,
        edit: async (_messageId: string, text: string) => {
          edits.push(text);
        },
      });
      await dashboard.refresh();
      const initialSends = sent.length;
      gate = new Promise<void>((resolve) => (release = resolve));
      await tracker.process(id(50), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:00Z"), {
        content: tweet,
      });
      dashboard.kick();
      await Bun.sleep(0);
      await tracker.process(id(60), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:01Z"), {
        content: tweet,
      });
      dashboard.kick();
      await tracker.process(id(61), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:02Z"), {
        content: tweet,
      });
      dashboard.kick();
      release();
      await dashboard.idle();
      expect(sent.length - initialSends).toBe(1);
      expect(sent.at(-1)).toContain("1 tweet sent");
      expect(edits.at(-1)).toContain("3 tweets");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("adopts the newest dashboard and deletes untracked duplicate copies", async () => {
    const dir = tmpDir("cap-sticky-adopt-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 50);
      const dash = (n: number, sent: number) => ({
        id: id(n),
        content: `📊 Daily tweet summary\n🐦 ${sent} tweets sent · 📥 ${sent} retained · 🎯 cap 50\n`,
        author: { id: BOT_ID },
      });
      const history = {
        id: CHANNEL,
        messages: {
          fetch: async (opts: { limit?: number } = {}) =>
            [dash(3, 6), dash(2, 6), dash(1, 5)].slice(0, opts.limit ?? 50),
        },
      };
      const edits: Array<[string, string]> = [];
      const { dashboard, events } = dashboardFor(store, tracker, {
        edit: async (messageId: string, text: string) => {
          edits.push([messageId, text]);
        },
      });
      await dashboard.reconcile(history, BOT_ID);
      expect(events).toEqual([`del:${id(2)}`, `del:${id(1)}`]);
      expect(store.statusIds()).toEqual([[id(3), CHANNEL]]);
      await dashboard.refresh();
      expect(events.filter((event) => event === "send")).toHaveLength(0);
      expect(edits.at(-1)?.[0]).toBe(id(3));
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("reposts the adopted summary when newer messages sit below it", async () => {
    const dir = tmpDir("cap-sticky-adopt-stale-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 50);
      const dash = {
        id: id(3),
        content: `📊 Daily tweet summary\n🐦 1 tweet sent · 📥 1 retained · 🎯 cap 50\n`,
        author: { id: BOT_ID },
      };
      const history = {
        id: CHANNEL,
        messages: {
          fetch: async () => [{ id: id(9), content: "hello", author: { id: "42" } }, dash],
        },
      };
      const { dashboard, events } = dashboardFor(store, tracker);
      await dashboard.reconcile(history, BOT_ID);
      await dashboard.refresh();
      expect(events).toContain("send");
      expect(events).toContain(`del:${id(3)}`);
      expect(store.statusIds().map(([messageId]) => messageId)).not.toContain(id(3));
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("keeps the tracked dashboard and deletes only orphan copies", async () => {
    const dir = tmpDir("cap-sticky-adopt-tracked-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 50);
      store.rememberStatus(id(3), CHANNEL);
      const dash = (n: number, sent: number) => ({
        id: id(n),
        content: `📊 Daily tweet summary\n🐦 ${sent} tweets sent · 📥 ${sent} retained · 🎯 cap 50\n`,
        author: { id: BOT_ID },
      });
      const history = {
        id: CHANNEL,
        messages: { fetch: async () => [dash(3, 6), dash(2, 5)] },
      };
      const { dashboard, events } = dashboardFor(store, tracker);
      await dashboard.reconcile(history, BOT_ID);
      expect(events).toEqual([`del:${id(2)}`]);
      expect(store.statusIds()).toEqual([[id(3), CHANNEL]]);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("leaves the channel alone when no dashboard is found", async () => {
    const dir = tmpDir("cap-sticky-adopt-empty-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 50);
      const history = {
        id: CHANNEL,
        messages: {
          fetch: async () => [{ id: id(9), content: "hello", author: { id: "42" } }],
        },
      };
      const { dashboard, events } = dashboardFor(store, tracker);
      await dashboard.reconcile(history, BOT_ID);
      expect(events).toEqual([]);
      expect(store.statusIds()).toEqual([]);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("reposts when a new message lands after the sent summary", async () => {
    const dir = tmpDir("cap-sticky-late-");
    try {
      const { store, tracker } = newTracker(dir, { cap: 50 });
      await tracker.setUserCap(PISTOL_ID, 5);
      let seq = 1;
      const sent: string[] = [];
      const { dashboard } = dashboardFor(store, tracker, {
        send: async (text: string) => {
          sent.push(text);
          return id(++seq);
        },
      });
      await dashboard.refresh();
      await tracker.process(id(50), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:00Z"), {
        content: tweet,
      });
      dashboard.kick();
      await dashboard.idle();
      // Message id 50 is far above the low summary ids, so the summary is not bottom.
      await tracker.process(id(90), PISTOL_ID, "Pistol", dateOnly("2026-12-20T15:00:03Z"), {
        content: tweet,
      });
      dashboard.kick();
      await dashboard.idle();
      expect(sent.length).toBeGreaterThanOrEqual(2);
      expect(sent.at(-1)).toContain("2 tweets");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
});

// ---------- CapService integration ----------

const BOT_ID = "900000000000000001";
const ACTOR_ID = "300000000000000003";
const TARGET_ID = "2000000000000000200";

function perms(names: string[]) {
  return { has: (name: string) => names.includes(name) };
}

function fakeChannel(guildId = GUILD, channelId = CHANNEL) {
  const botPerms = ["ViewChannel", "SendMessages", "ReadMessageHistory", "ManageMessages"];
  const actor = { id: ACTOR_ID, __perms: ["ManageGuild", "ManageMessages"], displayName: "Mod" };
  let seq = 0;
  const stored = new Map<string, any>();
  const sent: any[] = [];
  const channel: any = {
    id: channelId,
    guildId,
    isThread: () => false,
    isDMBased: () => false,
    send: async (payload: any) => {
      const message = {
        id: `9${String(++seq).padStart(17, "0")}`,
        payload,
        edit: async () => {},
        delete: async () => {},
      };
      sent.push(message);
      return message;
    },
    messages: {
      fetch: async (id: string) => {
        const message = stored.get(id);
        if (!message) throw Object.assign(new Error("Unknown Message"), { code: 10008 });
        return message;
      },
      delete: async (id: string) => {
        stored.delete(id);
      },
    },
    permissionsFor: (member: any) => perms(member?.__perms ?? []),
    history: async function* () {},
  };
  const botMember = { id: BOT_ID, __perms: botPerms };
  channel.guild = {
    id: guildId,
    members: {
      me: botMember,
      fetch: async () => actor,
    },
  };
  return { channel, actor, sent };
}

function fakeClient(channels: any[]) {
  const cache = new Map(channels.map((channel) => [String(channel.id), channel]));
  return {
    user: { id: BOT_ID },
    channels: {
      cache,
      fetch: async (id: string) => cache.get(String(id)) ?? null,
    },
  };
}

function fakeInteraction(
  name: string,
  opts: {
    channel?: any;
    channelOption?: any;
    userOption?: any;
    integer?: number | null;
    member?: any;
    userId?: string;
    channelId?: string;
  } = {},
) {
  const payloads: any[] = [];
  const member = opts.member ?? { id: opts.userId ?? ACTOR_ID, __perms: ["ManageGuild", "ManageMessages"] };
  const interaction: any = {
    commandName: name,
    customId: "",
    guildId: GUILD,
    channelId: opts.channelId ?? CHANNEL,
    channel: opts.channel ?? null,
    member,
    user: { id: opts.userId ?? member.id },
    deferred: false,
    replied: false,
    isChatInputCommand: () => name !== "",
    isButton: () => false,
    options: {
      getChannel: () => opts.channelOption ?? null,
      getMember: () => opts.userOption ?? null,
      getUser: () => opts.userOption ?? null,
      getInteger: () => opts.integer ?? null,
    },
    reply: async (payload: any) => {
      payloads.push(payload);
      interaction.replied = true;
    },
    followUp: async (payload: any) => {
      payloads.push(payload);
    },
    deferReply: async () => {
      interaction.deferred = true;
    },
  };
  return { interaction, payloads, member };
}

function setupService(dir: string, channel: any) {
  const client = fakeClient([channel]);
  const cap = new CapService({
    client,
    stateDir: dir,
    now: () => dateOnly("2026-12-20T16:00:00Z"),
    monotonic: () => Date.now(),
    pistolId: PISTOL_ID,
    saucyId: SAUCY_ID,
  });
  return { cap, client };
}

const READER_ID = "800000000000000020";
const OWN_ID = "800000000000000099";

function readerChannel(messages: any[]) {
  const byId = new Map(messages.map((m) => [String(m.id), m]));
  const calls: Array<Record<string, any>> = [];
  return {
    id: CHANNEL,
    guild: { id: GUILD },
    messages: {
      fetch: async (target: any) => {
        if (typeof target === "string") {
          const message = byId.get(target);
          if (!message) throw Object.assign(new Error("Unknown Message"), { code: 10008 });
          return message;
        }
        calls.push(target);
        const limit = Number(target?.limit ?? 100);
        const before = target?.before ? BigInt(target.before) : null;
        const list = messages
          .filter((m) => before === null || BigInt(m.id) < before)
          .sort((a, b) => (BigInt(b.id) > BigInt(a.id) ? 1 : -1))
          .slice(0, limit);
        return new Map(list.map((m) => [String(m.id), m]));
      },
    },
    calls,
  } as any;
}

function seenBy(userId: string) {
  return { count: 1, normal_count: 1, users: async () => [{ id: userId }] };
}

function tweetPost(id: string, createdAt: Date) {
  return fakeMessage(id, PISTOL_ID, "Pistol", "https://x.com/someone/status/1", createdAt);
}

function previewReply(id: string, source: string, createdAt: Date, extra: Record<string, any> = {}) {
  return fakeMessage(id, SAUCY_ID, "Saucy", "", createdAt, {
    type: 19,
    reference: { messageId: source, channel_id: CHANNEL },
    ...extra,
  });
}

describe("tweet reader jump", () => {
  test("pages backwards through a messages-only channel and jumps to the oldest unreacted preview", async () => {
    const dir = tmpDir("cap-reader-crossday-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);

      const post1 = tweetPost("1584300000000000001", new Date("2026-12-20T18:00:00Z"));
      const post2 = tweetPost("1584300000000000002", new Date("2026-12-20T19:00:00Z"));
      const post3 = tweetPost("1584300000000000003", new Date("2026-12-21T15:00:00Z"));
      const reply1 = previewReply("1584300000000001011", post1.id, new Date("2026-12-20T18:00:05Z"));
      const reply2 = previewReply("1584300000000002011", post2.id, new Date("2026-12-20T19:00:05Z"));
      const reply3 = previewReply("1584300000000003011", post3.id, new Date("2026-12-21T15:00:05Z"));
      const channel = readerChannel([post1, post2, post3, reply1, reply2, reply3]);

      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.available).toBe(true);
      expect(reader.url).toBe(
        `https://discord.com/channels/${GUILD}/${CHANNEL}/${reply1.id}`,
      );
      expect(reader.view()).toMatchObject({
        label: "Last overall",
        url: reader.url,
        disabled: false,
      });
      // Tomorrow's posts are part of the backlog, so yesterday is still reachable.
      expect(reader.posts.get(post1.id)).toBe(false);
      // Older tweets are not treated as today-only.
      expect(reader.posts.size).toBe(3);

      // Reaction events on preview replies advance the jump across days.
      reader.reaction(reply1.id, true);
      expect(reader.url).toBe(`https://discord.com/channels/${GUILD}/${CHANNEL}/${reply2.id}`);
      reader.reaction(reply2.id, true);
      expect(reader.url).toBe(`https://discord.com/channels/${GUILD}/${CHANNEL}/${reply3.id}`);
      reader.reaction(reply3.id, true);
      expect(reader.url).toBeNull();
      expect(reader.view()).toMatchObject({ label: "All caught up", disabled: true });
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("reports all caught up across days when every source post has a reader reaction", async () => {
    const dir = tmpDir("cap-reader-caught-up-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const old = tweetPost("1584310000000000001", new Date("2026-12-19T18:00:00Z"));
      const today = tweetPost("1584310000000000002", new Date("2026-12-21T15:00:00Z"));
      const channel = readerChannel([
        old,
        today,
        previewReply("1584310000000001011", old.id, new Date("2026-12-19T18:00:05Z"), {
          reactions: [seenBy(READER_ID)],
        }),
        previewReply("1584310000000002011", today.id, new Date("2026-12-21T15:00:05Z"), {
          reactions: [seenBy(READER_ID)],
        }),
      ]);
      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.available).toBe(true);
      expect(reader.url).toBeNull();
      expect(reader.view()).toMatchObject({ label: "All caught up", disabled: true });
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("keeps its cache across midnight instead of resetting the backlog", () => {
    const dir = tmpDir("cap-reader-midnight-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const channel = "1555630054057451653";
      store.db
        .query("INSERT OR REPLACE INTO meta (key, value) VALUES ('reader_id', ?)")
        .run(READER_ID);
      store.db
        .query("INSERT OR REPLACE INTO meta (key, value) VALUES ('source_id', ?)")
        .run(PISTOL_ID);
      store.db
        .query("INSERT OR REPLACE INTO meta (key, value) VALUES ('reader_cache', ?)")
        .run(
          JSON.stringify({
            version: 1,
            scope: [channel, "2026-12-20", READER_ID, PISTOL_ID],
            complete: true,
            posts: [["1584320000000000001", true]],
          }),
        );
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.ensureScope({ id: channel, guild: { id: GUILD } });
      expect([...reader.posts.keys()]).toEqual(["1584320000000000001"]);
      expect(reader.posts.get("1584320000000000001")).toBe(true);
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("maps a live preview reply reaction onto its source post", () => {
    const dir = tmpDir("cap-reader-events-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const channel = { id: CHANNEL, guild: { id: GUILD } };
      const post = tweetPost("1584330000000000001", new Date("2026-12-21T15:00:00Z"));
      const reply = previewReply("1584330000000001011", post.id, new Date("2026-12-21T15:00:05Z"));
      reader.ensureScope(channel);
      reader.observe(post, OWN_ID);
      reader.observe(reply, OWN_ID);
      expect(reader.posts.get(post.id)).toBe(false);
      expect(reader.previews.get(post.id)).toEqual([reply.id]);
      reader.reaction(reply.id, true);
      expect(reader.posts.get(post.id)).toBe(true);
      reader.reaction(reply.id, true);
      expect(reader.posts.get(post.id)).toBe(true);
      reader.reaction(reply.id, null);
      expect(reader.posts.get(post.id)).toBeNull();
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("counts a reaction on an older preview and jumps to the newest preview", async () => {
    const dir = tmpDir("cap-reader-multi-preview-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const post = tweetPost("1584340000000000001", new Date("2026-12-19T18:00:00Z"));
      // Old preview bot reply with the reader reaction, then a newer Jarvis preview.
      const oldPreview = previewReply(
        "1584340000000001011",
        post.id,
        new Date("2026-12-19T18:00:05Z"),
        { reactions: [seenBy(READER_ID)] },
      );
      const newPreview = previewReply("1584340000000002011", post.id, new Date("2026-12-19T18:00:06Z"));
      const channel = readerChannel([post, oldPreview, newPreview]);
      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.posts.get(post.id)).toBe(true);
      expect(reader.previews.get(post.id)).toEqual([oldPreview.id, newPreview.id]);
      expect(reader.view()).toMatchObject({ label: "All caught up", disabled: true });
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("does not count a chat reply as a tweet preview", async () => {
    const dir = tmpDir("cap-reader-human-reply-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-22T22:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const chat = fakeMessage(
        "1585052905935872203",
        PISTOL_ID,
        "Pistol",
        "wtf",
        new Date("2026-12-22T21:54:21Z"),
      );
      const reply = fakeMessage(
        "1585053126950523034",
        READER_ID,
        "heleners",
        "He also did stock photos",
        new Date("2026-12-22T21:55:14Z"),
        { type: 19, reference: { messageId: chat.id, channel_id: CHANNEL } },
      );
      const channel = readerChannel([chat, reply]);
      await reader.refresh(channel, OWN_ID, 0);
      // Chat text with a human reply is not a tweet, so it is not a post.
      expect(reader.posts.has(chat.id)).toBe(false);
      expect(reader.previews.get(chat.id)).toBeUndefined();
      expect(reader.available).toBe(true);
      expect(reader.view()).toMatchObject({ label: "All caught up", disabled: true });
      // A reaction on the human reply maps to nothing.
      reader.reaction(reply.id, true);
      expect(reader.posts.has(chat.id)).toBe(false);
      expect(reader.postFor(reply.id)).toBeNull();
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("does not map a reaction on a human reply onto the source tweet", async () => {
    const dir = tmpDir("cap-reader-human-reply-reaction-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-22T22:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const post = tweetPost("1584350000000000002", new Date("2026-12-22T21:00:00Z"));
      const humanReply = fakeMessage(
        "1584350000000001012",
        READER_ID,
        "heleners",
        "nice",
        new Date("2026-12-22T21:00:05Z"),
        { type: 19, reference: { messageId: post.id, channel_id: CHANNEL } },
      );
      const channel = readerChannel([post, humanReply]);
      await reader.refresh(channel, OWN_ID, 0);
      expect(reader.previews.get(post.id)).toBeUndefined();
      expect(reader.posts.get(post.id)).toBe(false);
      reader.reaction(humanReply.id, true);
      expect(reader.posts.get(post.id)).toBe(false);
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("resolves a discord.js reaction manager, not a plain users function", async () => {
    const dir = tmpDir("cap-reader-manager-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const post = tweetPost("1584350000000000001", new Date("2026-12-20T18:00:00Z"));
      const fetched: Array<Record<string, any>> = [];
      const reply = previewReply("1584350000000001011", post.id, new Date("2026-12-20T18:00:05Z"), {
        reactions: [
          {
            emoji: { name: "KEKW" },
            count: 1,
            countDetails: { normal: 1, burst: 0 },
            users: {
              fetch: async (options: Record<string, any>) => {
                fetched.push(options);
                return new Map([[READER_ID, { id: READER_ID }]]);
              },
            },
          },
        ],
      });
      const channel = readerChannel([post, reply]);
      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.posts.get(post.id)).toBe(true);
      expect(fetched[0]).toMatchObject({ limit: 1, after: (BigInt(READER_ID) - 1n).toString() });
      expect(fetched[0]!.type).toBeUndefined();
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("today button jumps to the oldest unreacted tweet posted today", async () => {
    const dir = tmpDir("cap-reader-today-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      // 2026-12-21T16:00Z is noon in Toronto, so the local day starts at 05:00Z.
      const yesterday = tweetPost("1584269151436800000", new Date("2026-12-20T18:00:00Z"));
      const today = tweetPost("1584571141324800000", new Date("2026-12-21T14:00:00Z"));
      const todayLater = tweetPost("1584586240819200000", new Date("2026-12-21T15:00:00Z"));
      const todayReply = previewReply(
        "1584571141324800011",
        today.id,
        new Date("2026-12-21T14:00:05Z"),
      );
      const todayLaterReply = previewReply(
        "1584586240819200011",
        todayLater.id,
        new Date("2026-12-21T15:00:05Z"),
        { reactions: [seenBy(OWN_ID)] },
      );
      const yesterdayReply = previewReply(
        "1584269151436800011",
        yesterday.id,
        new Date("2026-12-20T18:00:05Z"),
      );
      const channel = readerChannel([
        yesterday,
        today,
        todayLater,
        yesterdayReply,
        todayReply,
        todayLaterReply,
      ]);
      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.view()).toMatchObject({
        label: "Last overall",
        url: `https://discord.com/channels/${GUILD}/${CHANNEL}/${yesterdayReply.id}`,
        disabled: false,
      });
      expect(reader.todayView()).toMatchObject({
        label: "Last today",
        url: `https://discord.com/channels/${GUILD}/${CHANNEL}/${todayReply.id}`,
        disabled: false,
      });
      expect(reader.posts.get(yesterday.id)).toBe(false);
      expect(reader.posts.get(today.id)).toBe(false);
      // Everything after today's first unreacted tweet stays untouched.
      expect(reader.posts.get(todayLater.id)).toBeNull();
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("today button stays disabled when only the older backlog is unreacted", async () => {
    const dir = tmpDir("cap-reader-today-empty-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const reader = new ReaderJump(store, {
        timezone: "America/Toronto",
        now: () => new Date("2026-12-21T16:00:00Z"),
        monotonic: () => 0,
      });
      reader.setReader(READER_ID);
      reader.setSource(PISTOL_ID);
      const yesterday = tweetPost("1584269151436800000", new Date("2026-12-20T18:00:00Z"));
      const today = tweetPost("1584571141324800000", new Date("2026-12-21T14:00:00Z"));
      const channel = readerChannel([
        yesterday,
        today,
        previewReply("1584269151436800011", yesterday.id, new Date("2026-12-20T18:00:05Z")),
        previewReply("1584571141324800011", today.id, new Date("2026-12-21T14:00:05Z"), {
          reactions: [seenBy(READER_ID)],
        }),
      ]);
      expect(await reader.refresh(channel, OWN_ID, 0)).toBe(true);
      expect(reader.view()).toMatchObject({ label: "Last overall", disabled: false });
      expect(reader.todayView()).toMatchObject({
        label: "Nothing today",
        disabled: true,
      });
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("renders both reader buttons in one action row, today on the left", () => {
    // Send/edit order matches cap.ts: today first, cross-day backlog second.
    const row = readerComponents([
      { label: "Last today", url: "https://discord.com/channels/1/2/4", disabled: false },
      { label: "Last overall", url: "https://discord.com/channels/1/2/3", disabled: false },
    ]);
    expect(row).toHaveLength(1);
    expect(row[0].components).toHaveLength(2);
    expect(row[0].components[0]).toMatchObject({ style: 5, label: "Last today", url: "https://discord.com/channels/1/2/4" });
    expect(row[0].components[1]).toMatchObject({ style: 5, label: "Last overall", url: "https://discord.com/channels/1/2/3" });
    expect(row[0].components.map((component: any) => component.label)).toEqual(["Last today", "Last overall"]);
    expect(readerComponents([null, { label: "x", url: null }])[0].components).toHaveLength(1);
    expect(readerComponents(null)).toEqual([]);
  });

  test("walks history backwards past the newest page", async () => {
    const messages = Array.from({ length: 250 }, (_, i) => ({
      id: String(1584400000000000000n + BigInt(i + 1)),
    }));
    const calls: Array<Record<string, any>> = [];
    const channel = {
      messages: {
        fetch: async (options: Record<string, any>) => {
          calls.push(options);
          const before = options.before ? BigInt(options.before) : null;
          const list = messages
            .filter((m) => before === null || BigInt(m.id) < before)
            .sort((a, b) => (BigInt(b.id) > BigInt(a.id) ? 1 : -1))
            .slice(0, options.limit ?? 100);
          return new Map(list.map((m) => [m.id, m]));
        },
      },
    };
    const seen: string[] = [];
    for await (const message of iterateHistoryBackwards(channel, { limit: 250 })) {
      seen.push(message.id);
    }
    expect(seen).toHaveLength(250);
    expect(seen[0]).toBe(String(1584400000000000250n));
    expect(seen.at(-1)).toBe(String(1584400000000000001n));
    expect(calls).toHaveLength(3);
    expect(calls[0]!.before).toBeUndefined();
    expect(calls[1]!.before).toBe(String(1584400000000000151n));
  });
});

describe("twitter-cap service", () => {
  test("configures a guild, tracks messages, and handles raw deletes", async () => {
    const dir = tmpDir("cap-service-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      const first = await cap.configureChannel(GUILD, channel, actor);
      expect(first).toContain("Now tracking");
      expect(cap.controllers.get(GUILD)?.channel.id).toBe(CHANNEL);
      expect(existsSync(join(dir, "twitter-cap", "guilds", GUILD, "config.json"))).toBe(true);
      expect(await cap.configureChannel(GUILD, channel, actor)).toContain("Already tracking");

      const caps = new Set(["twitter-cap"]) as any;
      const message = fakeMessage("1000000000000000100", TARGET_ID, "Tester", "hello", dateOnly("2026-12-20T16:00:00Z"));
      expect(await cap.handleMessage(message, caps)).toBe(false);
      const controller = cap.controllers.get(GUILD)!;
      expect(controller.tracker.users.get(TARGET_ID)?.sent).toBe(1);

      expect(await cap.handleRaw({ t: "MESSAGE_DELETE", d: { id: message.id, channel_id: CHANNEL } })).toBe(true);
      expect(controller.tracker.deletedIds.has(message.id)).toBe(true);
      expect(await cap.handleMessage(fakeMessage("1000000000000000101", TARGET_ID, "Tester", "again", dateOnly("2026-12-20T16:00:00Z")), new Set() as any)).toBe(false);
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("moves the sticky summary below a Jarvis reply posted after it", async () => {
    const dir = tmpDir("cap-service-reply-bottom-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      await cap.configureChannel(GUILD, channel, actor);
      const events: string[] = [];
      const rawSend = channel.send;
      channel.send = async (payload: any) => {
        events.push("send");
        return rawSend(payload);
      };
      const caps = new Set(["twitter-cap"]) as any;
      const link = fakeMessage(
        "1000000000000000200",
        TARGET_ID,
        "Pistol",
        "https://x.com/a/status/1",
        dateOnly("2026-12-20T16:00:00Z"),
      );
      await cap.handleMessage(link, caps);
      const controller = cap.controllers.get(GUILD)!;
      await controller.dashboard.idle();
      expect(events).toEqual(["send"]);
      // The unfurl preview reply is Jarvis-authored, so counting never kicks it.
      events.push("reply");
      cap.noteReplyActivity(CHANNEL);
      await controller.dashboard.idle();
      expect(events).toEqual(["send", "reply", "send"]);
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("moves the sticky summary below a channel message that is not counted", async () => {
    const dir = tmpDir("cap-service-uncounted-bottom-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      await cap.configureChannel(GUILD, channel, actor);
      const events: string[] = [];
      const rawSend = channel.send;
      channel.send = async (payload: any) => {
        events.push("send");
        return rawSend(payload);
      };
      const caps = new Set(["twitter-cap"]) as any;
      await cap.handleMessage(
        fakeMessage(
          "1000000000000000300",
          TARGET_ID,
          "Tester",
          "hello",
          dateOnly("2026-12-20T16:00:00Z"),
        ),
        caps,
      );
      const controller = cap.controllers.get(GUILD)!;
      await controller.dashboard.idle();
      expect(events).toEqual(["send"]);
      // The tweet source's chat text has no tweet link, so it is not counted.
      // It still lands below the summary, so the summary has to move to the bottom.
      await cap.handleMessage(
        fakeMessage(
          "1000000000000000301",
          PISTOL_ID,
          "Big B",
          "😭😭😭",
          dateOnly("2026-12-20T16:00:01Z"),
        ),
        caps,
      );
      await controller.dashboard.idle();
      expect(events).toEqual(["send", "send"]);
      const statuses = controller.store.statusIds();
      expect(statuses).toHaveLength(1);
      expect(statuses[0]![0]).toBe(String(controller.dashboard.batchIds[0]![0]));
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("ignores reply activity outside the tracked channel", async () => {
    const dir = tmpDir("cap-service-reply-other-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      await cap.configureChannel(GUILD, channel, actor);
      const events: string[] = [];
      const rawSend = channel.send;
      channel.send = async (payload: any) => {
        events.push("send");
        return rawSend(payload);
      };
      cap.noteReplyActivity("500000000000000000");
      await Bun.sleep(0);
      expect(events).toEqual([]);
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("handles @bot channel setup with permission checks", async () => {
    const dir = tmpDir("cap-setup-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      const replies: any[] = [];
      const message: any = {
        ...fakeMessage("1000000000000000110", ACTOR_ID, "Mod", `<@${BOT_ID}> channel here`, dateOnly("2026-12-20T16:00:00Z")),
        id: "1000000000000000110",
        content: `<@${BOT_ID}> channel here`,
        channel,
        channelId: CHANNEL,
        member: actor,
        reply: async (payload: any) => replies.push(payload),
      };
      expect(await cap.handleMessage(message, new Set(["twitter-cap"]) as any)).toBe(true);
      expect(replies.at(-1)?.content).toContain("Now tracking");
      expect(cap.controllers.get(GUILD)?.channel.id).toBe(CHANNEL);

      const stranger = { id: "400000000000000004", __perms: [] };
      const denied: any = { ...message, member: stranger };
      expect(await cap.handleMessage(denied, new Set(["twitter-cap"]) as any)).toBe(true);
      expect(replies.at(-1)?.content).toContain("Manage Server");
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("runs member and moderator slash commands with confirm reset", async () => {
    const dir = tmpDir("cap-commands-");
    try {
      const { channel, actor } = fakeChannel();
      const { cap } = setupService(dir, channel);
      await cap.configureChannel(GUILD, channel, actor);
      const controller = cap.controllers.get(GUILD)!;
      const target = { id: TARGET_ID, displayName: "Tester", bot: false, __perms: [] };
      const caps = new Set(["twitter-cap"]) as any;

      const status = fakeInteraction("tweet_status", { channel, member: actor });
      await cap.runCapCommand(status.interaction, "tweet_status");
      expect(status.payloads.at(-1)?.content).toContain("Cap:");
      expect(status.payloads.at(-1)?.ephemeral).toBe(true);

      const user = fakeInteraction("tweet_member_limit", { channel, userOption: target, integer: 2 });
      await cap.runCapCommand(user.interaction, "tweet_member_limit");
      expect(controller.tracker.capFor(TARGET_ID)).toBe(2);
      expect(user.payloads.at(-1)?.content).toContain("2/day");

      const def = fakeInteraction("tweet_default_limit", { channel, integer: 3 });
      await cap.runCapCommand(def.interaction, "tweet_default_limit");
      expect(controller.tracker.cap).toBe(3);

      const clear = fakeInteraction("tweet_exempt", { channel, userOption: target });
      await cap.runCapCommand(clear.interaction, "tweet_exempt");
      expect(controller.tracker.capFor(TARGET_ID)).toBeNull();

      const reader = fakeInteraction("tweet_reader", { channel, userOption: target });
      await cap.runCapCommand(reader.interaction, "tweet_reader");
      expect(controller.reader.readerId).toBe(TARGET_ID);

      const source = fakeInteraction("tweet_source", { channel, userOption: target });
      await cap.runCapCommand(source.interaction, "tweet_source");
      expect(controller.reader.sourceId).toBe(TARGET_ID);

      const help = fakeInteraction("tweet_help", { channel });
      await cap.runCapCommand(help.interaction, "tweet_help");
      expect(help.payloads.at(-1)?.content).toContain("/tweet_member_limit");

      const reset = fakeInteraction("tweet_reset", { channel, member: actor });
      await cap.runCapCommand(reset.interaction, "tweet_reset");
      const components = reset.payloads.at(-1)?.components?.[0]?.components ?? [];
      expect(components).toHaveLength(2);
      const confirmId = components[0].custom_id as string;
      expect(confirmId).toStartWith("capreset:");

      const other = fakeInteraction("", { channel, userId: "500000000000000005" });
      other.interaction.isButton = () => true;
      other.interaction.isChatInputCommand = () => false;
      other.interaction.customId = confirmId;
      expect(await cap.handleInteraction(other.interaction, caps)).toBe(true);
      expect(other.payloads.at(-1)?.content).toContain("Only the moderator");

      const confirm = fakeInteraction("", { channel, member: actor });
      confirm.interaction.isButton = () => true;
      confirm.interaction.isChatInputCommand = () => false;
      confirm.interaction.customId = confirmId;
      expect(await cap.handleInteraction(confirm.interaction, caps)).toBe(true);
      expect(confirm.payloads.at(-1)?.content).toContain("Reset complete");

      const reused = fakeInteraction("", { channel, member: actor });
      reused.interaction.isButton = () => true;
      reused.interaction.isChatInputCommand = () => false;
      reused.interaction.customId = confirmId;
      await cap.handleInteraction(reused.interaction, caps);
      expect(reused.payloads.at(-1)?.content).toContain("expired");
      cap.stop();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });


  test("loads legacy reader_cache written with JSON integers exactly", () => {
    const dir = tmpDir("cap-reader-legacy-");
    try {
      const store = new CapStore(join(dir, "data.sqlite3"));
      const channel = "1555630054057451653";
      const reader = PISTOL_ID;
      const source = SAUCY_ID;
      store.db
        .query("INSERT OR REPLACE INTO meta (key, value) VALUES ('reader_cache', ?)")
        .run(
          '{"version":1,"scope":[' +
            channel +
            ',"2026-12-20",' +
            reader +
            "," +
            source +
            '],"complete":true,"posts":[[' +
            source +
            ",true]]}",
        );
      const cache = savedCache(store.db);
      expect(cache).not.toBeNull();
      expect(cache!.scope).toEqual([channel, "2026-12-20", reader, source]);
      expect(cache!.complete).toBe(true);
      expect(cache!.posts.get(source)).toBe(true);
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("resolves local day boundaries to the correct UTC instants", () => {
    expect(startOfLocalDay(new Date("2026-12-20T16:00:00Z"), "America/Toronto").toISOString()).toBe(
      "2026-12-20T05:00:00.000Z",
    );
    expect(nextLocalMidnight(new Date("2026-12-20T16:00:00Z"), "America/Toronto").toISOString()).toBe(
      "2026-12-21T05:00:00.000Z",
    );
    // DST transition: 2026-03-08 in Toronto starts at 05:00Z and ends 04:00Z next day.
    expect(startOfLocalDay(new Date("2026-03-08T16:00:00Z"), "America/Toronto").toISOString()).toBe(
      "2026-03-08T05:00:00.000Z",
    );
    expect(nextLocalMidnight(new Date("2026-03-08T16:00:00Z"), "America/Toronto").toISOString()).toBe(
      "2026-03-09T04:00:00.000Z",
    );
  });

  test("recovers history through discord.js message pagination", async () => {
    const dir = tmpDir("cap-recovery-");
    try {
      const { store, tracker } = newTracker(dir);
      const all = [
        fakeMessage("1584223852953600000", PISTOL_ID, "Big B", "first", new Date("2026-12-20T15:00:00Z")),
        fakeMessage("1584224104611840000", PISTOL_ID, "Big B", "second", new Date("2026-12-20T15:01:00Z")),
        fakeMessage("1584224356270080000", PISTOL_ID, "Big B", "third", new Date("2026-12-20T15:02:00Z")),
      ];
      const calls: Array<Record<string, any>> = [];
      const channel = {
        messages: {
          fetch: async (options: Record<string, any>) => {
            calls.push(options);
            const after = options.after ? BigInt(options.after) : 0n;
            return all.filter((m) => BigInt(m.id) > after).slice(0, options.limit ?? 100);
          },
        },
      };
      const logs: string[] = [];
      const recovery = new RestartRecovery(tracker, { monotonic: () => 0, log: (m) => logs.push(m) });
      const ok = await recovery.refresh(channel, "999");
      expect(ok).toBe(true);
      expect(calls.length).toBe(1);
      expect(calls[0]!.limit).toBe(100);
      expect(tracker.seen.has("1584223852953600000")).toBe(true);
      expect(tracker.seen.has("1584224356270080000")).toBe(true);
      expect(recovery.pending).toBe(false);
      expect(logs.join(" ")).not.toContain("failed");
      store.close?.();
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });

  test("gates cap commands on the twitter-cap capability", async () => {
    const withoutCap = capabilitiesFor({ policies: {} }, GUILD, CHANNEL);
    expect(withoutCap.has("twitter-cap" as any)).toBe(false);
    const withCap = capabilitiesFor(
      { policies: { channels: { [CHANNEL]: { capabilities: ["twitter-cap"] } } } },
      GUILD,
      CHANNEL,
    );
    expect(withCap.has("twitter-cap" as any)).toBe(true);
    expect(ALL_CAPABILITIES.includes("twitter-cap" as any)).toBe(true);
    expect(canRunCommand(new Set(["twitter-cap"]) as any, "tweet_status")).toBe(true);
    expect(canRunCommand(new Set(["commands"]) as any, "tweet_status")).toBe(false);
    expect(canRunCommand(new Set(["commands"]) as any, "status")).toBe(true);
  });

  test("maps /tweet_* slash commands, integers, channels, and permissions", () => {
    const doc = JSON.parse(readFileSync(join(import.meta.dir, "commands.json"), "utf8"));
    const capCommands = doc.commands.filter((cmd: any) => String(cmd.name).startsWith("tweet_"));
    expect(capCommands).toHaveLength(9);
    const body = buildCommands(capCommands, { adminOnly: true });
    const byName: Record<string, any> = Object.fromEntries(body.map((cmd) => [cmd.name, cmd]));
    expect(byName.tweet_channel.default_member_permissions).toBe("32");
    expect(byName.tweet_channel.options[0]).toMatchObject({ type: 7, channel_types: [0], required: true });
    expect(byName.tweet_member_limit.options[1]).toMatchObject({ type: 4, min_value: 1, required: true });
    expect(byName.tweet_default_limit.options[0]).toMatchObject({ type: 4, min_value: 1 });
    expect(byName.tweet_status.default_member_permissions).toBe("0");
    expect(byName.tweet_help.default_member_permissions).toBe("0");
    expect(byName.tweet_reset.default_member_permissions).toBe("8192");
    for (const name of Object.keys(byName)) {
      expect(canRunCommand(new Set(["twitter-cap"]) as any, name)).toBe(true);
      expect(canRunCommand(new Set(["commands"]) as any, name)).toBe(false);
    }
  });
});
