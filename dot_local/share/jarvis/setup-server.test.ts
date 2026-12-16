import { describe, expect, test } from "bun:test";
import { promises as fs } from "node:fs";
import os from "node:os";
import path from "node:path";
import {
  applyLayout,
  pickNewGuild,
  type Api,
  type CommandDef,
  type Layout,
  type SetupCtx,
} from "./setup-server";

class MockDiscord {
  channels: any[] = [];
  webhooks = new Map<string, any[]>();
  guildPatch: any = null;
  commands: any = null;
  mutations: string[] = [];
  private seq = 0;
  botUserId = "bot1";
  appId = "app1";

  api: Api = {
    get: async (p: string) => {
      let m = p.match(/^\/guilds\/(\w+)\/channels$/);
      if (m) return this.channels;
      m = p.match(/^\/channels\/(\w+)\/webhooks$/);
      if (m) return this.webhooks.get(m[1]) ?? [];
      throw new Error(`unexpected GET ${p}`);
    },
    post: async (p: string, body: any) => {
      this.mutations.push(`POST ${p}`);
      let m = p.match(/^\/guilds\/(\w+)\/channels$/);
      if (m) {
        const ch = { id: `ch${++this.seq}`, ...body };
        this.channels.push(ch);
        return ch;
      }
      m = p.match(/^\/channels\/(\w+)\/webhooks$/);
      if (m) {
        const wh = {
          id: `wh${++this.seq}`,
          channel_id: m[1],
          name: body.name,
          token: `tok${this.seq}`,
          user: { id: this.botUserId },
        };
        const list = this.webhooks.get(m[1]) ?? [];
        list.push(wh);
        this.webhooks.set(m[1], list);
        return wh;
      }
      throw new Error(`unexpected POST ${p}`);
    },
    patch: async (p: string, body: any) => {
      this.mutations.push(`PATCH ${p}`);
      if (/^\/guilds\/\w+$/.test(p)) {
        this.guildPatch = body;
        return {};
      }
      throw new Error(`unexpected PATCH ${p}`);
    },
    put: async (p: string, body: any) => {
      this.mutations.push(`PUT ${p}`);
      this.commands = body;
      return body;
    },
  };
}

async function tempEnv() {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), "jarvis-setup-test-"));
  const configDir = path.join(root, "config");
  const stateDir = path.join(root, "state");
  const legacyAccessPath = path.join(root, "legacy-access.json");
  await fs.mkdir(configDir, { recursive: true });
  await fs.mkdir(stateDir, { recursive: true });
  return { root, configDir, stateDir, legacyAccessPath };
}

async function loadFixtures() {
  const layout = JSON.parse(
    await fs.readFile(path.join(import.meta.dir, "server-layout.json"), "utf8"),
  ) as Layout;
  const commands = (
    JSON.parse(await fs.readFile(path.join(import.meta.dir, "commands.json"), "utf8")) as {
      commands: CommandDef[];
    }
  ).commands;
  return { layout, commands };
}

function makeCtx(env: Awaited<ReturnType<typeof tempEnv>>, dryRun = false): SetupCtx {
  return {
    appId: "app1",
    botUserId: "bot1",
    configDir: env.configDir,
    stateDir: env.stateDir,
    dryRun,
    legacyAccessPath: env.legacyAccessPath,
  };
}

describe("pickNewGuild", () => {
  test("existing guild only -> null", () => {
    expect(pickNewGuild(["g1"], [{ id: "g1", name: "saved" }])).toBeNull();
  });

  test("one new guild -> that id", () => {
    expect(
      pickNewGuild(["g1"], [
        { id: "g1", name: "saved" },
        { id: "g2", name: "new" },
      ]),
    ).toEqual({ id: "g2" });
  });

  test("two new guilds -> ambiguous", () => {
    expect(
      pickNewGuild(["g1"], [
        { id: "g1", name: "saved" },
        { id: "g2", name: "new-a" },
        { id: "g3", name: "new-b" },
      ]),
    ).toBe("ambiguous");
  });
});

describe("applyLayout", () => {
  test("first run creates everything; second run keeps all", async () => {
    const env = await tempEnv();
    const { layout, commands } = await loadFixtures();
    await fs.writeFile(env.legacyAccessPath, JSON.stringify({ allowFrom: ["owner-legacy"] }));
    const mock = new MockDiscord();
    const ctx = makeCtx(env);

    const first = await applyLayout(mock.api, "guild1", layout, commands, ctx);
    expect(first.length).toBe(13);
    expect(first.every((r) => r.action === "created")).toBe(true);
    expect(first.filter((r) => r.webhook).length).toBe(8);

    // categories + channels
    expect(mock.channels.filter((c) => c.type === 4).map((c) => c.name).sort()).toEqual([
      "CONTROL",
      "INBOX",
      "SIGNALS",
      "TALK",
    ]);
    expect(mock.channels.filter((c) => c.type !== 4).length).toBe(13);
    expect(mock.guildPatch).toEqual({ default_message_notifications: 1 });

    // forum tags
    const tasks = mock.channels.find((c) => c.name === "tasks");
    expect(tasks.type).toBe(15);
    expect(tasks.available_tags.map((t: any) => t.name)).toEqual([
      "queued",
      "running",
      "needs-approval",
      "done",
    ]);

    // read-only overwrites
    const signalsCat = mock.channels.find((c) => c.type === 4 && c.name === "SIGNALS");
    const prReady = mock.channels.find((c) => c.name === "pr-ready");
    expect(prReady.parent_id).toBe(signalsCat.id);
    expect(prReady.topic).toBe("PR ready for review");
    expect(prReady.permission_overwrites).toEqual([
      { id: "guild1", type: 0, allow: "0", deny: "2048" },
      { id: "bot1", type: 1, allow: "2048", deny: "0" },
    ]);
    const bts = mock.channels.find((c) => c.name === "bts");
    expect(bts.topic).toBe("v2: subagent dispatch summaries");
    expect(bts.permission_overwrites).toBeUndefined();

    // webhooks
    const totalWebhooks = [...mock.webhooks.values()].reduce((n, l) => n + l.length, 0);
    expect(totalWebhooks).toBe(8);
    const webhookEnv = await fs.readFile(path.join(env.configDir, "webhooks.env"), "utf8");
    expect(webhookEnv).toContain("JARVIS_WEBHOOK_PR_READY=https://discord.com/api/webhooks/");
    expect(webhookEnv.trim().split("\n").length).toBe(8);

    // commands: single bulk PUT with canonical names + aliases
    expect(mock.mutations.filter((m) => m.startsWith("PUT"))).toEqual([
      "PUT /applications/app1/guilds/guild1/commands",
    ]);
    const names = mock.commands.map((c: any) => c.name);
    expect(names).toContain("harness");
    expect(names).toContain("h");
    expect(names.length).toBe(20);
    expect(mock.commands.every((c: any) => c.type === 1 && c.default_member_permissions === "8")).toBe(
      true,
    );
    const harness = mock.commands.find((c: any) => c.name === "harness");
    expect(harness.options[0]).toMatchObject({
      name: "name",
      type: 3,
      required: true,
      choices: [
        { name: "opencode", value: "opencode" },
        { name: "claude", value: "claude" },
      ],
    });
    const model = mock.commands.find((c: any) => c.name === "m");
    expect(model.options[0].autocomplete).toBe(true);

    // channels.json bindings
    const channelsJson = JSON.parse(
      await fs.readFile(path.join(env.configDir, "channels.json"), "utf8"),
    );
    const jarvisId = mock.channels.find((c) => c.name === "jarvis").id;
    const lcId = mock.channels.find((c) => c.name === "lc").id;
    expect(Object.keys(channelsJson).sort()).toEqual([jarvisId, lcId].sort());
    expect(channelsJson[jarvisId]).toEqual({
      key: "jarvis",
      harness: "opencode",
      model: "opencode-go/deepseek-v4.1-flash",
      effort: "low",
      workdir: "~/.local/state/jarvis/home",
    });

    // access.json: owner seeded from legacy, TALK+CONTROL ids added
    const access = JSON.parse(await fs.readFile(path.join(env.configDir, "access.json"), "utf8"));
    expect(access.owner).toBe("owner-legacy");
    const talkControlIds = mock.channels
      .filter(
        (c) =>
          c.type !== 4 &&
          ["TALK", "CONTROL"].includes(
            mock.channels.find((p) => p.id === c.parent_id)?.name ?? "",
          ),
      )
      .map((c) => c.id);
    expect(access.channels.sort()).toEqual(talkControlIds.sort());
    expect(access.channels.length).toBe(5);

    // modes + guild-id
    expect(await fs.readFile(path.join(env.stateDir, "guild-id"), "utf8")).toBe("guild1");
    expect((await fs.stat(path.join(env.configDir, "access.json"))).mode & 0o777).toBe(0o600);
    expect((await fs.stat(path.join(env.configDir, "webhooks.env"))).mode & 0o777).toBe(0o600);
    expect((await fs.stat(path.join(env.configDir, "channels.json"))).mode & 0o777).toBe(0o600);

    // second run: all kept, nothing new created
    mock.mutations = [];
    const second = await applyLayout(mock.api, "guild1", layout, commands, ctx);
    expect(second.length).toBe(13);
    expect(second.every((r) => r.action === "kept")).toBe(true);
    expect(second.map((r) => r.id).sort()).toEqual(first.map((r) => r.id).sort());
    expect(mock.mutations.filter((m) => m.startsWith("POST"))).toEqual([]);
    expect(mock.channels.length).toBe(17);
    expect([...mock.webhooks.values()].reduce((n, l) => n + l.length, 0)).toBe(8);
    expect(mock.mutations.filter((m) => m.startsWith("PUT")).length).toBe(1);
  });

  test("reuses existing 'Jarvis Signals' webhook owned by the bot", async () => {
    const env = await tempEnv();
    const { layout, commands } = await loadFixtures();
    const mock = new MockDiscord();
    const ctx = makeCtx(env);
    await applyLayout(mock.api, "guild1", layout, commands, ctx);

    const prReadyId = mock.channels.find((c) => c.name === "pr-ready").id;
    mock.webhooks.set(prReadyId, [
      { id: "other", name: "Other Hook", token: "nope", user: { id: "bot1" } },
      {
        id: "existingwh",
        name: "Jarvis Signals",
        token: "existingtok",
        channel_id: prReadyId,
        user: { id: "bot1" },
      },
    ]);
    mock.mutations = [];

    const summary = await applyLayout(mock.api, "guild1", layout, commands, ctx);
    const row = summary.find((r) => r.key === "pr-ready")!;
    expect(row.action).toBe("kept");
    expect(row.webhook).toBe(true);
    expect(mock.mutations.filter((m) => m.startsWith("POST"))).toEqual([]);
    expect(mock.webhooks.get(prReadyId)!.length).toBe(2);
    const webhookEnv = await fs.readFile(path.join(env.configDir, "webhooks.env"), "utf8");
    expect(webhookEnv).toContain(
      "JARVIS_WEBHOOK_PR_READY=https://discord.com/api/webhooks/existingwh/existingtok",
    );
  });

  test("preserves existing access.json and writes a backup", async () => {
    const env = await tempEnv();
    const { layout, commands } = await loadFixtures();
    const mock = new MockDiscord();
    const ctx = makeCtx(env);
    const original = JSON.stringify({ owner: "ownerX", channels: ["oldChan"] });
    await fs.writeFile(path.join(env.configDir, "access.json"), original);

    await applyLayout(mock.api, "guild1", layout, commands, ctx);

    const access = JSON.parse(await fs.readFile(path.join(env.configDir, "access.json"), "utf8"));
    expect(access.owner).toBe("ownerX");
    expect(access.channels).toContain("oldChan");
    expect(access.channels.length).toBe(6);

    const files = await fs.readdir(env.configDir);
    const backups = files.filter((f) => f.startsWith("access.json.bak-"));
    expect(backups.length).toBe(1);
    expect(await fs.readFile(path.join(env.configDir, backups[0]), "utf8")).toBe(original);
  });

  test("dryRun computes summary with zero mutations and zero files", async () => {
    const env = await tempEnv();
    const { layout, commands } = await loadFixtures();
    const mock = new MockDiscord();
    const ctx = makeCtx(env, true);

    const summary = await applyLayout(mock.api, "guild1", layout, commands, ctx);
    expect(summary.length).toBe(13);
    expect(summary.every((r) => r.action === "created")).toBe(true);
    expect(mock.mutations).toEqual([]);
    expect(mock.channels.length).toBe(0);
    expect([...mock.webhooks.values()].length).toBe(0);
    expect(await fs.readdir(env.configDir)).toEqual([]);
    expect(await fs.readdir(env.stateDir)).toEqual([]);
  });
});
