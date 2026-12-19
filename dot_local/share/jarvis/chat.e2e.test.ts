import { afterEach, describe, expect, spyOn, test } from "bun:test";
import { Collection } from "discord.js";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startBridge } from "./bridge";
import { conversationPath, memoryPath } from "./chat";
import { groupConversationPath } from "./group-chat";
import { usersPath } from "./users";
import { DENY_ALL_PERMISSIONS } from "./tweet-unfurl";

type Sent = {
  id: string;
  channelId: string;
  content: string;
  replyTo: string | null;
  allowedMentions?: any;
};

type OpenCodeCall = {
  argv: string[];
  cwd: string;
  xdg: string;
  config: string;
  prompt: string;
  files: Array<{ path: string; bytes: string | null }>;
};

const SYNTHETIC_USER = "200000000000000001";
const SYNTHETIC_USER_2 = "200000000000000002";
const BOT_ID = "900000000000000099";

function fakeClient() {
  const handlers = new Map<string, (arg: any) => any>();
  const channels = new Map<string, any>();
  return {
    handlers,
    application: null,
    user: { id: BOT_ID },
    channels: { cache: channels, fetch: async (id: string) => channels.get(id) ?? null },
    on(event: string, handler: (arg: any) => any) {
      handlers.set(event, handler);
      return this;
    },
    async login() {
      return BOT_ID;
    },
  };
}

function channelFor(channelId: string, sent: Sent[], name = "chat-smoke") {
  return {
    id: channelId,
    name,
    sendTyping() {},
    isThread: () => false,
    send: async (payload: any) => {
      const content = typeof payload === "string" ? payload : payload.content;
      const replyTo = typeof payload === "string" ? null : payload.reply?.messageReference ?? null;
      const allowedMentions = typeof payload === "string" ? undefined : payload.allowedMentions;
      const id = `bot-${sent.length + 1}`;
      sent.push({ id, channelId, content, replyTo, allowedMentions });
      return { id };
    },
  };
}

function writeFakeChatOpencode(bin: string, logPath: string, counterPath: string): void {
  const fakeOpencode = join(bin, "opencode");
  writeFileSync(
    fakeOpencode,
    `#!/usr/bin/env bun
import { appendFileSync, existsSync, readFileSync, writeFileSync } from "node:fs";
const args = process.argv.slice(2);
if (args[0] === "models") {
  console.log("opencode-go/deepseek-v4.1-flash");
  console.log("opencode/deepseek-v4.1-flash-free");
  process.exit(0);
}
const rawPrompt = args[args.indexOf("--standalone") + 1] ?? "";
const isExtract = rawPrompt.startsWith("You maintain the private memory file");
const files = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--file" && args[i + 1]) {
    files.push({ path: args[i + 1], bytes: existsSync(args[i + 1]) ? readFileSync(args[i + 1]).toString("base64") : null });
  }
}
appendFileSync(${JSON.stringify(logPath)}, JSON.stringify({
  argv: args,
  cwd: process.cwd(),
  xdg: process.env.XDG_CONFIG_HOME ?? "",
  config: process.env.OPENCODE_CONFIG_CONTENT ?? "",
  prompt: rawPrompt,
  files,
}) + "\\n");
const spoken = /^User said: (.*)$/m.exec(rawPrompt)?.[1] ?? "";
if (spoken.includes("FAIL_REPLY")) {
  console.error("synthetic model failure");
  process.exit(1);
}
if (isExtract && spoken.includes("BAD_EXTRACT")) {
  console.log(JSON.stringify({ type: "text", sessionID: "extract", part: { type: "text", text: "not json at all" } }));
  process.exit(0);
}
if (isExtract) {
  let update;
  if (/\\bbye\\b/i.test(spoken)) {
    update = {
      facts_add: [],
      facts_remove: [],
      preferences_add: [],
      preferences_remove: [],
      summary: "Sam signed off after sharing a favorite snack.",
      open_loops: ["Follow up with Sam about purple moon cheese."],
    };
  } else if (/favorite color is emerald green/i.test(spoken)) {
    const extractSpeaker = /^Speaker: ([^\\n(]+)/m.exec(rawPrompt)?.[1].trim() || "Alex";
    update = {
      facts_add: ["favorite color is emerald green"],
      facts_remove: [],
      preferences_add: [],
      preferences_remove: [],
      summary: extractSpeaker + " shared a favorite color.",
      open_loops: [],
    };
  } else if (/favorite snack is purple moon cheese/i.test(spoken)) {
    update = {
      facts_add: ["favorite snack is purple moon cheese"],
      facts_remove: [],
      preferences_add: [],
      preferences_remove: [],
      summary: "Sam shared a favorite snack.",
      open_loops: ["Remember Sam's favorite snack."],
    };
  } else if (/what did I tell you/i.test(spoken)) {
    update = {
      facts_add: [],
      facts_remove: [],
      preferences_add: [],
      preferences_remove: [],
      summary: "Sam asked what they had shared before.",
      open_loops: [],
    };
  } else {
    update = {
      facts_add: [],
      facts_remove: [],
      preferences_add: [],
      preferences_remove: [],
      summary: "Brief greeting with Sam.",
      open_loops: [],
    };
  }
  console.log(JSON.stringify({ type: "text", sessionID: "extract", part: { type: "text", text: JSON.stringify(update) } }));
  process.exit(0);
}
const sIdx = args.indexOf("-s");
const resumed = sIdx >= 0;
let session = resumed ? args[sIdx + 1] : "";
if (!resumed) {
  const n = (existsSync(${JSON.stringify(counterPath)}) ? Number(readFileSync(${JSON.stringify(counterPath)}, "utf8")) : 0) + 1;
  writeFileSync(${JSON.stringify(counterPath)}, String(n));
  session = "ses_chat_" + n;
}
const speaker = /^Speaker: ([^\\n(]+)/m.exec(rawPrompt)?.[1].trim() || "Discord user";
let reply;
if (/\\bbye\\b/i.test(spoken)) {
  reply = "Goodbye, " + speaker + ". I shall be here when you return.";
} else if (/favorite snack is purple moon cheese/i.test(spoken)) {
  reply = "Noted, " + speaker + ". Purple moon cheese is a fine choice.";
} else if (/favorite color is emerald green/i.test(spoken)) {
  reply = "Noted, " + speaker + ". Emerald green is a fine color.";
} else if (/what did I tell you/i.test(spoken)) {
  reply = rawPrompt.includes("purple moon cheese")
    ? "You told me your favorite snack is purple moon cheese."
    : "You have not told me that yet.";
} else if (/MENTION_TEST/i.test(spoken)) {
  reply = "Ping <@200000000000000001> <@200000000000000002> <@999999999999999999> <@&123456> @everyone @here";
} else if (/can u see this/i.test(spoken)) {
  reply = files.length && rawPrompt.includes("Attached image files:")
    ? "Yes sir, I can see the attached image."
    : "No image has come through on my end, sir.";
} else if (/\\bhi\\b/i.test(spoken)) {
  reply = "Good evening, " + speaker + ". JARVIS at your service.";
} else {
  reply = "Acknowledged, " + speaker + ".";
}
console.log(JSON.stringify({ type: "text", sessionID: session, part: { type: "text", text: reply } }));
`,
  );
  chmodSync(fakeOpencode, 0o755);
}

type Workspace = {
  root: string;
  cfg: string;
  state: string;
  repo: string;
  client: ReturnType<typeof fakeClient>;
  channel: ReturnType<typeof channelFor>;
  noChatChannel: ReturnType<typeof channelFor>;
  groupChannel: ReturnType<typeof channelFor>;
  bothChannel: ReturnType<typeof channelFor>;
  sent: Sent[];
  noChatSent: Sent[];
  groupSent: Sent[];
  bothSent: Sent[];
  logPath: string;
};

function makeWorkspace(): Workspace {
  const root = mkdtempSync(join(tmpdir(), "jarvis-chat-e2e-"));
  const cfg = join(root, "config");
  const state = join(root, "state");
  const repo = join(root, "repo");
  const bin = join(root, "bin");
  for (const dir of [cfg, state, repo, bin]) mkdirSync(dir, { recursive: true });
  writeFileSync(join(cfg, ".env"), "DISCORD_BOT_TOKEN=test-token\n", { mode: 0o600 });
  writeFileSync(
    join(cfg, "access.json"),
    JSON.stringify({
      owner: "owner-1",
      channels: ["chan-chat", "chan-nochat", "chan-group", "chan-both"],
      policies: {
        channels: {
          "chan-chat": { capabilities: ["chat"] },
          "chan-nochat": { capabilities: ["agent"] },
          "chan-group": { capabilities: ["group-chat"] },
          "chan-both": { capabilities: ["chat", "group-chat"] },
        },
      },
    }),
    { mode: 0o600 },
  );
  writeFileSync(
    join(cfg, "channels.json"),
    JSON.stringify({
      "chan-chat": { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low", workdir: repo },
      "chan-nochat": { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low", workdir: repo },
      "chan-group": { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low", workdir: repo },
      "chan-both": { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low", workdir: repo },
    }),
    { mode: 0o600 },
  );
  writeFileSync(
    usersPath(cfg),
    JSON.stringify({
      users: {
        [SYNTHETIC_USER]: { name: "Sam", notes: "prefers short replies" },
        [SYNTHETIC_USER_2]: { name: "Alex", notes: "likes tea" },
      },
      reminder_ping_users: [],
    }),
    { mode: 0o600 },
  );
  const personaPath = join(root, "persona.md");
  writeFileSync(personaPath, "PERSONA PROMPT FOR E2E", { mode: 0o600 });
  const logPath = join(root, "opencode-calls.jsonl");
  writeFakeChatOpencode(bin, logPath, join(root, "session-counter"));

  process.env.JARVIS_CONFIG_DIR = cfg;
  process.env.JARVIS_STATE_DIR = state;
  process.env.JARVIS_PERSONA_FILE = personaPath;
  process.env.PATH = `${bin}:${process.env.PATH ?? ""}`;

  const sent: Sent[] = [];
  const noChatSent: Sent[] = [];
  const groupSent: Sent[] = [];
  const bothSent: Sent[] = [];
  const client = fakeClient();
  const channel = channelFor("chan-chat", sent);
  const noChatChannel = channelFor("chan-nochat", noChatSent, "tasks");
  const groupChannel = channelFor("chan-group", groupSent, "group-chat");
  const bothChannel = channelFor("chan-both", bothSent, "both-chat");
  client.channels.cache.set("chan-chat", channel);
  client.channels.cache.set("chan-nochat", noChatChannel);
  client.channels.cache.set("chan-group", groupChannel);
  client.channels.cache.set("chan-both", bothChannel);
  return {
    root,
    cfg,
    state,
    repo,
    client,
    channel,
    noChatChannel,
    groupChannel,
    bothChannel,
    sent,
    noChatSent,
    groupSent,
    bothSent,
    logPath,
  };
}

function message(
  workspace: Workspace,
  opts: {
    id: string;
    content: string;
    channelId?: string;
    channel?: any;
    guildId?: string | null;
    authorId?: string;
    bot?: boolean;
    username?: string;
    attachments?: any;
    reference?: any;
    referencedMessage?: any;
  },
) {
  const channelId = opts.channelId ?? "chan-chat";
  return {
    id: opts.id,
    author: { id: opts.authorId ?? SYNTHETIC_USER, username: opts.username ?? "sam", bot: opts.bot ?? false },
    guildId: opts.guildId === undefined ? "guild-1" : opts.guildId,
    channelId,
    content: opts.content,
    channel: opts.channel ?? workspace.channel,
    reference: opts.reference ?? null,
    attachments: opts.attachments ?? [],
    ...(opts.referencedMessage ? { referencedMessage: opts.referencedMessage } : {}),
  };
}

function readCalls(workspace: Workspace): OpenCodeCall[] {
  if (!existsSync(workspace.logPath)) return [];
  const raw = readFileSync(workspace.logPath, "utf8").trim();
  if (!raw) return [];
  return raw.split("\n").map((line) => JSON.parse(line) as OpenCodeCall);
}

let workspace: Workspace | null = null;
let oldConfig: string | undefined;
let oldState: string | undefined;
let oldPersona: string | undefined;
let oldPath: string | undefined;

function captureEnv() {
  oldConfig = process.env.JARVIS_CONFIG_DIR;
  oldState = process.env.JARVIS_STATE_DIR;
  oldPersona = process.env.JARVIS_PERSONA_FILE;
  oldPath = process.env.PATH;
}

afterEach(() => {
  if (oldConfig === undefined) delete process.env.JARVIS_CONFIG_DIR;
  else process.env.JARVIS_CONFIG_DIR = oldConfig;
  if (oldState === undefined) delete process.env.JARVIS_STATE_DIR;
  else process.env.JARVIS_STATE_DIR = oldState;
  if (oldPersona === undefined) delete process.env.JARVIS_PERSONA_FILE;
  else process.env.JARVIS_PERSONA_FILE = oldPersona;
  if (oldPath === undefined) delete process.env.PATH;
  else process.env.PATH = oldPath;
  if (workspace) rmSync(workspace.root, { recursive: true, force: true });
  workspace = null;
});

describe("e2e mention chat with private memory", () => {
  test(
    "four-step script: greet, remember a fact, say goodbye, recall it in a new session",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent, state, repo, logPath } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      expect(onMessage).toBeTruthy();

      await onMessage!(message(workspace!, { id: "m1", content: `<@${BOT_ID}> hi`, channel }));
      expect(sent).toHaveLength(1);
      expect(sent[0].replyTo).toBe("m1");
      expect(sent[0].content).toContain("Sam");
      let conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
      const firstSession = conv.session_id;
      expect(firstSession).toBe("ses_chat_1");
      expect(conv.status).toBe("active");
      expect(conv.turns).toBe(1);
      expect(conv.session_id).toBeTruthy();

      await onMessage!(
        message(workspace!, {
          id: "m2",
          content: `<@!${BOT_ID}> remember my favorite snack is purple moon cheese`,
          channel,
        }),
      );
      expect(sent).toHaveLength(2);
      expect(sent[1].replyTo).toBe("m2");
      expect(sent[1].content).toContain("Noted, Sam");
      const memory = JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER), "utf8"));
      expect(memory.user_id).toBe(SYNTHETIC_USER);
      expect(memory.facts).toEqual([{ text: "favorite snack is purple moon cheese" }]);
      expect(memory.summary).toContain("favorite snack");
      expect(memory.open_loops).toEqual(["Remember Sam's favorite snack."]);
      conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
      expect(conv.session_id).toBe(firstSession);
      expect(conv.turns).toBe(2);

      await onMessage!(message(workspace!, { id: "m3", content: `<@${BOT_ID}> bye`, channel }));
      expect(sent).toHaveLength(3);
      expect(sent[2].replyTo).toBe("m3");
      expect(sent[2].content).toContain("Goodbye, Sam");
      conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
      expect(conv.status).toBe("ended");
      const endedMemory = JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER), "utf8"));
      expect(endedMemory.summary).toContain("signed off");
      expect(endedMemory.open_loops).toEqual(["Follow up with Sam about purple moon cheese."]);

      await onMessage!(
        message(workspace!, { id: "m4", content: `<@${BOT_ID}> what did I tell you?`, channel }),
      );
      expect(sent).toHaveLength(4);
      expect(sent[3].replyTo).toBe("m4");
      expect(sent[3].content).toContain("purple moon cheese");
      conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
      expect(conv.session_id).toBe("ses_chat_2");
      expect(conv.session_id).not.toBe(firstSession);
      expect(conv.status).toBe("active");
      expect(conv.turns).toBe(1);

      const calls = readCalls(workspace!);
      expect(calls).toHaveLength(8);
      expect(calls[0].cwd).toBe(join(state, "chat-home"));
      expect(calls[1].cwd).toBe(join(state, "chat-extract-home"));
      expect(calls[0].argv).not.toContain("-s");
      expect(calls[2].argv.slice(-2)).toEqual(["-s", firstSession]);
      expect(calls[4].argv.slice(-2)).toEqual(["-s", firstSession]);
      expect(calls[6].argv).not.toContain("-s");
      for (const call of calls) {
        expect(call.argv).not.toContain("--auto");
        expect(call.argv).toContain("--archived");
        expect(call.xdg).toBe(join(state, "chat-config"));
        expect(call.config).toBe(DENY_ALL_PERMISSIONS);
      }
      expect(calls[6].prompt).toContain("favorite snack is purple moon cheese");

      const homeAgents = join(state, "chat-home", "AGENTS.md");
      expect(readFileSync(homeAgents, "utf8")).toBe("PERSONA PROMPT FOR E2E");
      expect(statSync(homeAgents).mode & 0o777).toBe(0o600);
      expect(statSync(memoryPath(state, SYNTHETIC_USER)).mode & 0o777).toBe(0o600);
      expect(statSync(conversationPath(state, SYNTHETIC_USER, "chan-chat")).mode & 0o777).toBe(0o600);
      expect(readdirSync(repo)).toEqual([]);
      expect(statSync(logPath).isFile()).toBe(true);
    },
    30_000,
  );

  test("gates by chat policy, ping, bot author, DM, and empty mention", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, noChatChannel, sent, noChatSent } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    await onMessage!(
      message(workspace!, {
        id: "g1",
        content: `<@${BOT_ID}> hi`,
        channelId: "chan-nochat",
        channel: noChatChannel,
        authorId: "200000000000000002",
      }),
    );
    await onMessage!(
      message(workspace!, {
        id: "g2",
        content: `<@${BOT_ID}> hi`,
        channel,
        bot: true,
      }),
    );
    await onMessage!(
      message(workspace!, {
        id: "g3",
        content: `<@${BOT_ID}> hi`,
        channel,
        guildId: null,
      }),
    );
    await onMessage!(
      message(workspace!, {
        id: "g4",
        content: "hi without a ping",
        channel,
      }),
    );
    expect(sent).toEqual([]);
    expect(noChatSent).toEqual([]);
    expect(readCalls(workspace!)).toEqual([]);

    const longMessage = `<@${BOT_ID}> ` + "x".repeat(1200);
    await onMessage!(
      message(workspace!, {
        id: "g6",
        content: longMessage,
        channel,
      }),
    );
    expect(sent).toHaveLength(1);
    const calls = readCalls(workspace!);
    expect(calls).toHaveLength(2);
    expect(calls[0].prompt).toContain(`User said: ${"x".repeat(1000)}`);
    expect(calls[0].prompt).not.toContain("x".repeat(1001));
  });

  test("model failure sends fixed warning; bad extraction leaves memory unchanged", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, sent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    const spy = spyOn(console, "error").mockImplementation(() => {});
    try {
      await onMessage!(
        message(workspace!, {
          id: "f1",
          content: `<@${BOT_ID}> FAIL_REPLY`,
          channel,
        }),
      );
      expect(sent).toHaveLength(1);
      expect(sent[0].replyTo).toBe("f1");
      expect(sent[0].content).toBe("Jarvis is unavailable right now. Please try again shortly.");
      expect(existsSync(memoryPath(state, SYNTHETIC_USER))).toBe(false);
      expect(existsSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"))).toBe(false);

      await onMessage!(
        message(workspace!, {
          id: "b1",
          content: `<@${BOT_ID}> remember BAD_EXTRACT`,
          channel,
        }),
      );
      expect(sent).toHaveLength(2);
      expect(sent[1].replyTo).toBe("b1");
      expect(sent[1].content.length).toBeGreaterThan(0);
      expect(existsSync(memoryPath(state, SYNTHETIC_USER))).toBe(false);
      const conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
      expect(conv.status).toBe("active");
      expect(conv.turns).toBe(1);
    } finally {
      spy.mockRestore();
    }
  });

  test("pinged hi starts, unpinged follow-ups work for five minutes, and pinged bye ends", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, sent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    await onMessage!(message(workspace!, { id: "c0", content: `<@${BOT_ID}>`, channel }));
    expect(sent).toEqual([]);
    expect(readCalls(workspace!)).toEqual([]);

    await onMessage!(message(workspace!, { id: "c1", content: `<@${BOT_ID}> hi`, channel }));
    expect(sent).toHaveLength(1);
    expect(sent[0].replyTo).toBe("c1");
    expect(sent[0].content).toContain("Good evening, Sam");
    let conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
    expect(conv.status).toBe("active");
    expect(conv.turns).toBe(1);
    const firstSession = conv.session_id;
    expect(firstSession).toBeTruthy();

    await onMessage!(
      message(workspace!, { id: "c2", content: "remember my favorite snack is purple moon cheese", channel }),
    );
    expect(sent).toHaveLength(2);
    expect(sent[1].replyTo).toBe("c2");
    expect(sent[1].content).toContain("Noted, Sam");
    conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
    expect(conv.session_id).toBe(firstSession);
    expect(conv.turns).toBe(2);
    expect(conv.last_active).toBeGreaterThan(0);
    const memory = JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER), "utf8"));
    expect(memory.facts).toEqual([{ text: "favorite snack is purple moon cheese" }]);

    await onMessage!(message(workspace!, { id: "c3", content: `<@${BOT_ID}> bye`, channel }));
    expect(sent).toHaveLength(3);
    expect(sent[2].replyTo).toBe("c3");
    expect(sent[2].content).toContain("Goodbye, Sam");
    conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
    expect(conv.status).toBe("ended");
    expect(readCalls(workspace!)).toHaveLength(6);

    await onMessage!(message(workspace!, { id: "c4", content: "what did I tell you?", channel }));
    expect(sent).toHaveLength(3);
    expect(readCalls(workspace!)).toHaveLength(6);

    await onMessage!(message(workspace!, { id: "c5", content: `<@${BOT_ID}> hi`, channel }));
    expect(sent).toHaveLength(4);
    conv = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
    expect(conv.status).toBe("active");
    expect(conv.session_id).not.toBe(firstSession);

    conv.last_active = Date.now() - 5 * 60_000 - 1;
    writeFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), JSON.stringify(conv), { mode: 0o600 });
    await onMessage!(message(workspace!, { id: "c6", content: "are you still there?", channel }));
    expect(sent).toHaveLength(4);
  });

  test("referenced Discord image passes to the 1214 reply turn as --file and is cleaned up", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, sent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");
    const pngBase64 = "iVBORw0KGgo=";
    await onMessage!(
      message(workspace!, {
        id: "img-reply",
        content: `<@${BOT_ID}> can u see this img`,
        channel,
        reference: { messageId: "img-source" },
        referencedMessage: {
          id: "img-source",
          attachments: [
            {
              url: `data:image/png;base64,${pngBase64}`,
              name: "mugs.png",
              contentType: "image/png",
              size: 8,
            },
          ],
        },
      }),
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].replyTo).toBe("img-reply");
    expect(sent[0].content).toBe("Yes sir, I can see the attached image.");
    const calls = readCalls(workspace!);
    expect(calls).toHaveLength(2);
    expect(calls[0].files).toHaveLength(1);
    expect(calls[0].files[0].path).toContain(join(state, "chat-images-"));
    expect(calls[0].files[0].bytes).toBe(pngBase64);
    expect(calls[0].prompt).toContain("Attached image files: 1. mugs.png (referenced message).");
    expect(calls[1].argv).not.toContain("--file");
    expect(calls[1].files).toEqual([]);
    expect(readdirSync(state).filter((name) => name.startsWith("chat-images-"))).toEqual([]);
  });

  test("direct Discord Collection image passes to the 1214 reply turn as --file", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, sent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");
    const pngBase64 = "iVBORw0KGgo=";
    await onMessage!(
      message(workspace!, {
        id: "img-direct",
        content: `<@${BOT_ID}> can u see this`,
        channel,
        attachments: new Collection<string, any>([
          [
            "1",
            {
              url: `data:image/png;base64,${pngBase64}`,
              name: "PXL_20261218_214754754.png",
              contentType: "image/png",
              size: 8,
            },
          ],
        ]),
      }),
    );
    expect(sent).toHaveLength(1);
    expect(sent[0].replyTo).toBe("img-direct");
    expect(sent[0].content).toBe("Yes sir, I can see the attached image.");
    const calls = readCalls(workspace!);
    expect(calls).toHaveLength(2);
    expect(calls[0].files).toHaveLength(1);
    expect(calls[0].files[0].path).toContain(join(state, "chat-images-"));
    expect(calls[0].files[0].bytes).toBe(pngBase64);
    expect(calls[0].prompt).toContain("Attached image files: 1. PXL_20261218_214754754.png (this message).");
    expect(calls[1].argv).not.toContain("--file");
    expect(calls[1].files).toEqual([]);
    expect(readdirSync(state).filter((name) => name.startsWith("chat-images-"))).toEqual([]);
  });

  test("owner task turn in an agent-only channel stays on the normal agent path", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, noChatChannel, noChatSent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    await onMessage!(
      message(workspace!, {
        id: "o1",
        content: "fix the build",
        channelId: "chan-nochat",
        channel: noChatChannel,
        authorId: "owner-1",
      }),
    );
    const deadline = Date.now() + 10_000;
    while (noChatSent.length === 0 && Date.now() < deadline) await Bun.sleep(25);
    expect(noChatSent.length).toBeGreaterThan(0);
    expect(noChatSent[0].replyTo).toBe("o1");
    expect(noChatSent.every((m) => m.channelId === "chan-nochat")).toBe(true);
    expect(existsSync(memoryPath(state, "owner-1"))).toBe(false);
    expect(existsSync(join(state, "chat-home", "AGENTS.md"))).toBe(false);
    const calls = readCalls(workspace!);
    expect(calls.length).toBeGreaterThan(0);
    expect(calls.every((c) => !c.prompt.includes("You are JARVIS"))).toBe(true);
  });
});

describe("e2e group chat with shared context and per-user memory", () => {
  test(
    "ping starts, other members continue unpinged in one session, mentions are allowlisted, goodbye ends, inactive ignored",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, groupChannel, groupSent, state } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      const groupPath = groupConversationPath(state, "chan-group");

      await onMessage!(
        message(workspace!, { id: "m1", content: `<@${BOT_ID}> hi`, channelId: "chan-group", channel: groupChannel }),
      );
      expect(groupSent).toHaveLength(1);
      expect(groupSent[0].replyTo).toBe("m1");
      expect(groupSent[0].content).toContain("Sam");
      let conv = JSON.parse(readFileSync(groupPath, "utf8"));
      expect(conv.session_id).toBe("ses_chat_1");
      expect(conv.status).toBe("active");
      expect(conv.turns).toBe(1);
      expect(conv.participants.map((p: any) => p.id)).toEqual([SYNTHETIC_USER]);
      const firstSession = conv.session_id;

      await onMessage!(
        message(workspace!, {
          id: "m2",
          content: "remember my favorite snack is purple moon cheese",
          channelId: "chan-group",
          channel: groupChannel,
        }),
      );
      expect(groupSent).toHaveLength(2);
      expect(groupSent[1].content).toContain("Noted, Sam");
      conv = JSON.parse(readFileSync(groupPath, "utf8"));
      expect(conv.session_id).toBe(firstSession);
      expect(conv.turns).toBe(2);
      expect(JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER), "utf8")).facts).toEqual([
        { text: "favorite snack is purple moon cheese" },
      ]);

      await onMessage!(
        message(workspace!, {
          id: "m3",
          content: "remember my favorite color is emerald green",
          channelId: "chan-group",
          channel: groupChannel,
          authorId: SYNTHETIC_USER_2,
          username: "alex",
        }),
      );
      expect(groupSent).toHaveLength(3);
      expect(groupSent[2].content).toContain("Noted, Alex");
      conv = JSON.parse(readFileSync(groupPath, "utf8"));
      expect(conv.session_id).toBe(firstSession);
      expect(conv.turns).toBe(3);
      expect(conv.participants.map((p: any) => p.name)).toEqual(["Sam", "Alex"]);
      expect(JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER), "utf8")).facts).toEqual([
        { text: "favorite snack is purple moon cheese" },
      ]);
      const alexMemory = JSON.parse(readFileSync(memoryPath(state, SYNTHETIC_USER_2), "utf8"));
      expect(alexMemory.user_id).toBe(SYNTHETIC_USER_2);
      expect(alexMemory.facts).toEqual([{ text: "favorite color is emerald green" }]);
      expect(alexMemory.summary).toContain("Alex");

      const calls = readCalls(workspace!);
      expect(calls).toHaveLength(6);
      const alexReplyPrompt = calls[4].prompt;
      expect(calls[4].argv.slice(-2)).toEqual(["-s", firstSession]);
      expect(alexReplyPrompt).toContain("Speaker: Alex (likes tea)");
      expect(alexReplyPrompt).toContain("Participants:");
      expect(alexReplyPrompt).toContain(`Sam: <@${SYNTHETIC_USER}>`);
      expect(alexReplyPrompt).toContain(`Alex: <@${SYNTHETIC_USER_2}>`);
      expect(alexReplyPrompt).toContain("Participant memories:");
      expect(alexReplyPrompt).toContain("purple moon cheese");
      expect(alexReplyPrompt).toContain("Recent group messages:");
      expect(alexReplyPrompt).toContain(`Sam (<@${SYNTHETIC_USER}>): remember my favorite snack is purple moon cheese`);
      expect(alexReplyPrompt).toContain("JARVIS: Noted, Sam.");
      expect(alexReplyPrompt).toContain("User said: remember my favorite color is emerald green");
      expect(calls[5].prompt).toContain("Speaker: Alex");

      await onMessage!(
        message(workspace!, {
          id: "m4",
          content: "MENTION_TEST please",
          channelId: "chan-group",
          channel: groupChannel,
        }),
      );
      expect(groupSent).toHaveLength(4);
      expect(groupSent[3].content).toContain(`<@${SYNTHETIC_USER}>`);
      expect(groupSent[3].content).toContain(`<@${SYNTHETIC_USER_2}>`);
      expect(groupSent[3].content).not.toContain("999999999999999999");
      expect(groupSent[3].content).not.toContain("<@&");
      expect(groupSent[3].content).not.toContain("@everyone");
      expect(groupSent[3].content).not.toContain("@here");
      expect(groupSent[3].allowedMentions?.parse).toEqual([]);
      expect(groupSent[3].allowedMentions?.repliedUser).toBe(false);
      expect([...groupSent[3].allowedMentions?.users].sort()).toEqual([SYNTHETIC_USER, SYNTHETIC_USER_2].sort());

      await onMessage!(
        message(workspace!, {
          id: "m5",
          content: "bye",
          channelId: "chan-group",
          channel: groupChannel,
        }),
      );
      expect(groupSent).toHaveLength(5);
      expect(groupSent[4].content).toContain("Goodbye, Sam");
      conv = JSON.parse(readFileSync(groupPath, "utf8"));
      expect(conv.status).toBe("ended");

      await onMessage!(
        message(workspace!, {
          id: "m6",
          content: "are you still there",
          channelId: "chan-group",
          channel: groupChannel,
          authorId: SYNTHETIC_USER_2,
        }),
      );
      expect(groupSent).toHaveLength(5);
      await onMessage!(
        message(workspace!, {
          id: "m7",
          content: `<@${BOT_ID}> hi again`,
          channelId: "chan-group",
          channel: groupChannel,
          authorId: SYNTHETIC_USER_2,
        }),
      );
      expect(groupSent).toHaveLength(6);
      conv = JSON.parse(readFileSync(groupPath, "utf8"));
      expect(conv.status).toBe("active");
      expect(conv.session_id).toBe("ses_chat_2");
      expect(conv.session_id).not.toBe(firstSession);
      expect(conv.turns).toBe(1);
      expect(statSync(groupPath).mode & 0o777).toBe(0o600);
    },
    30_000,
  );

  test("group-chat takes precedence over chat when a channel policy lists both", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, bothChannel, bothSent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    await onMessage!(
      message(workspace!, { id: "b1", content: `<@${BOT_ID}> hi`, channelId: "chan-both", channel: bothChannel }),
    );
    expect(bothSent).toHaveLength(1);
    expect(existsSync(groupConversationPath(state, "chan-both"))).toBe(true);
    expect(existsSync(conversationPath(state, SYNTHETIC_USER, "chan-both"))).toBe(false);

    await onMessage!(
      message(workspace!, {
        id: "b2",
        content: "second turn",
        channelId: "chan-both",
        channel: bothChannel,
        authorId: SYNTHETIC_USER_2,
        username: "alex",
      }),
    );
    expect(bothSent).toHaveLength(2);
    const conv = JSON.parse(readFileSync(groupConversationPath(state, "chan-both"), "utf8"));
    expect(conv.turns).toBe(2);
    expect(existsSync(conversationPath(state, SYNTHETIC_USER, "chan-both"))).toBe(false);
    expect(existsSync(conversationPath(state, SYNTHETIC_USER_2, "chan-both"))).toBe(false);
  }, 30_000);

  test("private chat conversations remain per-user when a second user pings the same channel", async () => {
    captureEnv();
    workspace = makeWorkspace();
    const { client, channel, sent, state } = workspace;
    await startBridge({ client: client as any });
    const onMessage = client.handlers.get("messageCreate");

    await onMessage!(message(workspace!, { id: "p1", content: `<@${BOT_ID}> hi`, channel }));
    await onMessage!(
      message(workspace!, {
        id: "p2",
        content: `<@${BOT_ID}> hi`,
        channel,
        authorId: SYNTHETIC_USER_2,
        username: "alex",
      }),
    );
    expect(sent).toHaveLength(2);
    const sam = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER, "chan-chat"), "utf8"));
    const alex = JSON.parse(readFileSync(conversationPath(state, SYNTHETIC_USER_2, "chan-chat"), "utf8"));
    expect(sam.session_id).toBe("ses_chat_1");
    expect(alex.session_id).toBe("ses_chat_2");
    expect(sam.session_id).not.toBe(alex.session_id);
  }, 30_000);
});

