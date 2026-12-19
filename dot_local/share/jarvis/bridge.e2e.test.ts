import { afterEach, describe, expect, test } from "bun:test";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startBridge } from "./bridge";

type Sent = {
  id: string;
  channelId: string;
  content: string;
  replyTo: string | null;
  embeds?: any[];
  files?: any[];
  allowedMentions?: any;
};

function fakeClient() {
  const handlers = new Map<string, (arg: any) => any>();
  const channels = new Map<string, any>();
  return {
    handlers,
    application: null,
    user: { id: "bot" },
    channels: { cache: channels, fetch: async (id: string) => channels.get(id) ?? null },
    on(event: string, handler: (arg: any) => any) {
      handlers.set(event, handler);
      return this;
    },
    async login() {
      return "bot";
    },
  };
}

function channelFor(channelId: string, sent: Sent[]) {
  return {
    id: channelId,
    sendTyping() {},
    isThread: () => false,
    send: async (payload: any) => {
      const content = typeof payload === "string" ? payload : payload.content;
      const replyTo = typeof payload === "string" ? null : payload.reply?.messageReference ?? null;
      const id = `bot-${sent.length + 1}`;
      sent.push({
        id,
        channelId,
        content,
        replyTo,
        embeds: typeof payload === "string" ? undefined : payload.embeds,
        files: typeof payload === "string" ? undefined : payload.files,
        allowedMentions: typeof payload === "string" ? undefined : payload.allowedMentions,
      });
      return { id };
    },
  };
}

function userMessage(
  channelId: string,
  content: string,
  channel: any,
  id: string,
  referenceMessageId?: string,
  authorId = "owner-1",
  bot = false,
) {
  const message: any = {
    id,
    author: { id: authorId, bot },
    guildId: null,
    channelId,
    content,
    channel,
    reference: referenceMessageId ? { messageId: referenceMessageId } : null,
    suppressed: false,
    async suppressEmbeds(suppress = true) {
      this.suppressed = suppress;
      return this;
    },
  };
  return message;
}

async function waitFor(check: () => boolean, label: string, timeoutMs = 10_000): Promise<void> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (check()) return;
    await Bun.sleep(20);
  }
  throw new Error(`timed out waiting for ${label}`);
}

function writeFakeOpencode(bin: string, logPath: string, eventsPath: string, counterPath: string): void {
  const fakeOpencode = join(bin, "opencode");
  writeFileSync(
    fakeOpencode,
    `#!/usr/bin/env bun
import { appendFileSync, existsSync, readFileSync, unlinkSync, writeFileSync } from "node:fs";
const args = process.argv.slice(2);
if (args[0] === "models") {
  console.log("opencode-go/deepseek-v4.1-flash");
  console.log("opencode/deepseek-v4.1-flash-free");
  process.exit(0);
}
appendFileSync(${JSON.stringify(logPath)}, JSON.stringify(args) + "\\n");
const rawPrompt = args[args.indexOf("--standalone") + 1] ?? "";
const marker = "User task:" + String.fromCharCode(10);
const prompt = rawPrompt.includes(marker) ? rawPrompt.slice(rawPrompt.indexOf(marker) + marker.length) : rawPrompt;
if (prompt.includes("boom")) {
  console.error("kaboom: no provider available");
  process.exit(1);
}
const sIdx = args.indexOf("-s");
const resumed = sIdx >= 0;
let session = resumed ? args[sIdx + 1] : "";
if (!resumed) {
  const lock = ${JSON.stringify(counterPath)} + ".lock";
  let locked = false;
  const until = Date.now() + 3000;
  while (!locked && Date.now() < until) {
    try {
      writeFileSync(lock, String(process.pid), { flag: "wx" });
      locked = true;
    } catch {
      await Bun.sleep(2);
    }
  }
  try {
    const n = (existsSync(${JSON.stringify(counterPath)}) ? Number(readFileSync(${JSON.stringify(counterPath)}, "utf8")) : 0) + 1;
    writeFileSync(${JSON.stringify(counterPath)}, String(n));
    session = "ses_e2e_" + n;
  } finally {
    if (locked) unlinkSync(lock);
  }
}
const label = prompt.split("\\n")[0];
appendFileSync(${JSON.stringify(eventsPath)}, "start " + label + "\\n");
if (prompt.includes("slow")) await Bun.sleep(250);
console.log(JSON.stringify({ type: "step_start", sessionID: session }));
if (prompt.includes("deferred")) {
  console.log(JSON.stringify({
    type: "text",
    sessionID: session,
    part: { type: "text", text: "🪨 understood: " + label },
  }));
  appendFileSync(${JSON.stringify(eventsPath)}, "understood " + label + "\\n");
  await Bun.sleep(1500);
  console.log(JSON.stringify({
    type: "text",
    sessionID: session,
    part: { type: "text", text: "late body" },
  }));
  appendFileSync(${JSON.stringify(eventsPath)}, "end " + label + "\\n");
  process.exit(0);
}
console.log(JSON.stringify({
  type: "text",
  sessionID: session,
  part: { type: "text", text: "🪨 understood: " + label + "\\n\\n" + (resumed ? "resumed " : "heard ") + prompt },
}));
appendFileSync(${JSON.stringify(eventsPath)}, "end " + label + "\\n");
`,
  );
  chmodSync(fakeOpencode, 0o755);
}

type Workspace = {
  root: string;
  repo: string;
  client: ReturnType<typeof fakeClient>;
  channel: ReturnType<typeof channelFor>;
  sent: Sent[];
};

function makeWorkspace(pending?: unknown, accessOverride?: unknown): Workspace {
  const root = mkdtempSync(join(tmpdir(), "jarvis-bridge-e2e-"));
  const cfg = join(root, "config");
  const st = join(root, "state");
  const repo = join(root, "repo");
  const bin = join(root, "bin");
  for (const dir of [cfg, st, repo, bin]) mkdirSync(dir, { recursive: true });

  writeFileSync(join(cfg, ".env"), "DISCORD_BOT_TOKEN=test-token\n", { mode: 0o600 });
  writeFileSync(
    join(cfg, "access.json"),
    JSON.stringify(accessOverride ?? { owner: "owner-1", channels: ["chan-1"] }),
  );
  writeFileSync(
    join(cfg, "channels.json"),
    JSON.stringify({
      "chan-1": {
        harness: "opencode",
        model: "opencode-go/deepseek-v4.1-flash",
        effort: "low",
        workdir: repo,
      },
    }),
  );
  if (pending) writeFileSync(join(st, "pending.json"), JSON.stringify(pending), { mode: 0o600 });
  writeFakeOpencode(
    bin,
    join(root, "opencode-calls.jsonl"),
    join(root, "events.log"),
    join(root, "session-counter"),
  );

  process.env.JARVIS_CONFIG_DIR = cfg;
  process.env.JARVIS_STATE_DIR = st;
  process.env.PATH = `${bin}:${process.env.PATH ?? ""}`;

  const sent: Sent[] = [];
  const client = fakeClient();
  const channel = channelFor("chan-1", sent);
  client.channels.cache.set("chan-1", channel);
  return { root, repo, client, channel, sent };
}

let workspace: Workspace | null = null;
let oldConfig: string | undefined;
let oldState: string | undefined;
let oldPath: string | undefined;

function captureEnv() {
  oldConfig = process.env.JARVIS_CONFIG_DIR;
  oldState = process.env.JARVIS_STATE_DIR;
  oldPath = process.env.PATH;
}

afterEach(() => {
  if (oldConfig === undefined) delete process.env.JARVIS_CONFIG_DIR;
  else process.env.JARVIS_CONFIG_DIR = oldConfig;
  if (oldState === undefined) delete process.env.JARVIS_STATE_DIR;
  else process.env.JARVIS_STATE_DIR = oldState;
  if (oldPath === undefined) delete process.env.PATH;
  else process.env.PATH = oldPath;
  if (workspace) rmSync(workspace.root, { recursive: true, force: true });
  workspace = null;
});

describe("e2e bridge: AI understanding, reply resume, task sessions", () => {
  test(
    "message gets AI summary, reply, resume command, then a bot-message reply resumes same session",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent, repo } = workspace;
      await startBridge({ client: client as any });

      const onMessage = client.handlers.get("messageCreate");
      expect(onMessage).toBeTruthy();

      await onMessage!(
        userMessage("chan-1", "caveman: fix the flaky test\nignore this second line", channel, "u-1"),
      );
      await waitFor(() => sent.length >= 3, "summary, reply, and resume messages");

      expect(sent[0].content).toBe("🪨 understood: caveman: fix the flaky test");
      expect(sent[0].content).not.toContain("ignore this second line");
      expect(sent[0].replyTo).toBe("u-1");
      expect(sent[1].content).toBe("heard caveman: fix the flaky test\nignore this second line");
      expect(sent[1].replyTo).toBe("u-1");
      expect(sent[2].content).toBe(`cd ${repo} && opencode -s ses_e2e_1`);
      expect(sent[2].replyTo).toBe("u-1");

      await onMessage!(userMessage("chan-1", "now show the resume works", channel, "u-2", sent[0].id));
      await waitFor(() => sent.length >= 6, "second summary, reply, and resume messages");

      expect(sent[3].content).toBe("🪨 understood: now show the resume works");
      expect(sent[3].replyTo).toBe("u-2");
      expect(sent[4].content).toBe("resumed now show the resume works");
      expect(sent[5].content).toContain("opencode -s ses_e2e_1");
      expect(sent[5].content).not.toContain("continue");
      expect(sent.some((s) => s.content.includes("🪨 read:"))).toBe(false);

      const calls = readFileSync(join(workspace.root, "opencode-calls.jsonl"), "utf8")
        .trim()
        .split("\n")
        .map((line) => JSON.parse(line) as string[]);
      expect(calls.length).toBe(2);
      expect(calls[0]).not.toContain("-s");
      expect(calls[0][calls[0].indexOf("--standalone") + 1]).toContain("🪨 understood:");
      expect(calls[0][calls[0].indexOf("--standalone") + 1]).toEndWith(
        "caveman: fix the flaky test\nignore this second line",
      );
      expect(calls[1].slice(-2)).toEqual(["-s", "ses_e2e_1"]);
      expect(calls[1][calls[1].indexOf("--standalone") + 1]).toEndWith("now show the resume works");
    },
    30_000,
  );

  test(
    "OpenCode understanding reply posts before a slow turn finishes",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent, repo } = workspace;
      await startBridge({ client: client as any });

      const onMessage = client.handlers.get("messageCreate");
      const started = Date.now();
      const handled = onMessage!(userMessage("chan-1", "deferred task omega", channel, "u-deferred"));
      await waitFor(() => sent.length >= 1, "early understanding reply", 1200);
      expect(Date.now() - started).toBeLessThan(1200);
      expect(sent[0].content).toBe("🪨 understood: deferred task omega");
      expect(sent[0].replyTo).toBe("u-deferred");
      expect(sent.length).toBe(1);

      await handled;
      await waitFor(() => sent.length >= 3, "late body and resume command");
      expect(sent[1].content).toBe("late body");
      expect(sent[1].replyTo).toBe("u-deferred");
      expect(sent[2].content).toBe(`cd ${repo} && opencode -s ses_e2e_1`);
      expect(sent.filter((s) => s.content.startsWith("🪨 understood:"))).toHaveLength(1);
    },
    30_000,
  );

  test(
    "separate tasks run in parallel sessions; replying to a bot message continues only that session",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent } = workspace;
      await startBridge({ client: client as any });

      const onMessage = client.handlers.get("messageCreate");
      await Promise.all([
        onMessage!(userMessage("chan-1", "slow task alpha", channel, "u-a")),
        onMessage!(userMessage("chan-1", "slow task beta", channel, "u-b")),
      ]);
      await waitFor(() => sent.length >= 6, "parallel summary, reply, and resume messages");

      const events = readFileSync(join(workspace.root, "events.log"), "utf8").trim().split("\n");
      expect(events.slice(0, 2).every((line) => line.startsWith("start "))).toBe(true);

      const alphaMsgs = sent.filter((s) => s.replyTo === "u-a");
      const betaMsgs = sent.filter((s) => s.replyTo === "u-b");
      expect(alphaMsgs.length).toBe(3);
      expect(betaMsgs.length).toBe(3);
      const alphaResume = alphaMsgs[2].content;
      const betaResume = betaMsgs[2].content;
      const alphaId = /-s (ses_e2e_\d+)/.exec(alphaResume)?.[1];
      const betaId = /-s (ses_e2e_\d+)/.exec(betaResume)?.[1];
      expect(alphaId).toBeTruthy();
      expect(betaId).toBeTruthy();
      expect(alphaId).not.toBe(betaId);

      const callsBefore = readFileSync(join(workspace.root, "opencode-calls.jsonl"), "utf8").trim().split("\n");
      expect(callsBefore.length).toBe(2);
      expect(callsBefore.every((line) => !(JSON.parse(line) as string[]).includes("-s"))).toBe(true);

      await onMessage!(userMessage("chan-1", "follow up alpha", channel, "u-a2", alphaMsgs[0].id));
      await waitFor(() => sent.length >= 9, "follow-up summary, reply, and resume");
      const followupMsgs = sent.filter((s) => s.replyTo === "u-a2");
      expect(followupMsgs.length).toBe(3);
      expect(followupMsgs[1].content).toContain("resumed follow up alpha");
      expect(followupMsgs[2].content).toContain(`-s ${alphaId}`);
      expect(followupMsgs[2].content).not.toContain(`-s ${betaId}`);

      const lastCall = JSON.parse(
        readFileSync(join(workspace.root, "opencode-calls.jsonl"), "utf8").trim().split("\n").at(-1)!,
      ) as string[];
      expect(lastCall.slice(-2)).toEqual(["-s", alphaId!]);
    },
    30_000,
  );
});

describe("e2e bridge: no silent drop in Discord", () => {
  test(
    "queued prompt persisted across restart is replayed in Discord",
    async () => {
      captureEnv();
      workspace = makeWorkspace([
        {
          id: "job-restart-1",
          chat_id: "chan-1",
          parent_id: null,
          prompt: "caveman: reply after restart\nignore this second line",
          created: Date.now(),
        },
      ]);
      const { client, sent, repo } = workspace;

      // startBridge replays pending jobs before returning.
      await startBridge({ client: client as any });

      expect(sent.length).toBe(4);
      expect(sent[0].content).toBe("↩ replay: caveman: reply after restart");
      expect(sent[0].content).not.toContain("ignore this second line");
      expect(sent[1].content).toBe("🪨 understood: caveman: reply after restart");
      expect(sent[2].content).toBe("heard caveman: reply after restart\nignore this second line");
      expect(sent[3].content).toBe(`cd ${repo} && opencode -s ses_e2e_1`);

      const pending = JSON.parse(readFileSync(join(workspace.root, "state", "pending.json"), "utf8"));
      expect(pending).toEqual([]);
    },
    30_000,
  );

  test(
    "failing harness reports the failure in Discord instead of staying silent",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent } = workspace;
      await startBridge({ client: client as any });

      const onMessage = client.handlers.get("messageCreate");
      await onMessage!(userMessage("chan-1", "please boom", channel, "u-fail"));
      await waitFor(() => sent.length >= 1, "failure reply");

      expect(sent.length).toBe(1);
      expect(sent[0].content).toContain("agent failed (exit 1)");
      expect(sent[0].content).toContain("kaboom: no provider available");
      expect(sent[0].replyTo).toBe("u-fail");

      const pending = JSON.parse(readFileSync(join(workspace.root, "state", "pending.json"), "utf8"));
      expect(pending).toEqual([]);
    },
    30_000,
  );
});


describe("e2e bridge: tweet unfurling", () => {
  const ENABLED_ACCESS = {
    owner: "owner-1",
    channels: ["chan-1"],
    policies: { channels: { "chan-1": { capabilities: ["tweet-unfurl"] } } },
  };
  const PHOTO_TWEET = {
    id: "900000000000000001",
    url: "https://x.com/photouser/status/900000000000000001",
    text: "photos",
    created_timestamp: 1797507739,
    author: {
      name: "Photo User",
      screen_name: "photouser",
      avatar_url: "https://pbs.twimg.com/profile_images/x.jpg",
      url: "https://x.com/photouser",
    },
    replies: 1,
    retweets: 2,
    likes: 3,
    views: 4,
    possibly_sensitive: false,
    lang: "en",
    media: {
      all: [{ type: "photo", url: "https://pbs.twimg.com/media/photo0.jpg?name=small" }],
      photos: [{ type: "photo", url: "https://pbs.twimg.com/media/photo0.jpg?name=small" }],
    },
  };

  function jsonTweet(tweet: unknown, counter?: { n: number }): Response {
    if (counter) counter.n += 1;
    return new Response(JSON.stringify({ code: 200, message: "OK", tweet }), {
      status: 200,
      headers: { "content-type": "application/json" },
    });
  }

  test(
    "non-owner tweet link in an enabled channel unfurls without enqueuing an agent turn",
    async () => {
      captureEnv();
      workspace = makeWorkspace(undefined, ENABLED_ACCESS);
      const { client, channel, sent, root } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      const originalFetch = globalThis.fetch;
      const fetches = { n: 0 };
      globalThis.fetch = (async () => jsonTweet(PHOTO_TWEET, fetches)) as any;
      try {
        const message = userMessage(
          "chan-1",
          "https://x.com/photouser/status/900000000000000001",
          channel,
          "u-tweet",
          undefined,
          "other-user",
        );
        await onMessage!(message);
        expect(message.suppressed).toBe(true);
      } finally {
        globalThis.fetch = originalFetch;
      }
      expect(fetches.n).toBe(1);
      expect(sent).toHaveLength(1);
      expect(sent[0].embeds).toHaveLength(1);
      expect(sent[0].embeds![0].description).toBe("photos");
      expect(sent[0].replyTo).toBe("u-tweet");
      expect(sent[0].allowedMentions).toEqual({ parse: [], repliedUser: false });
      expect(existsSync(join(root, "opencode-calls.jsonl"))).toBe(false);
    },
    30_000,
  );

  test(
    "non-owner tweet link in a channel without the capability gets no reply",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      const originalFetch = globalThis.fetch;
      const fetches = { n: 0 };
      globalThis.fetch = (async () => jsonTweet(PHOTO_TWEET, fetches)) as any;
      try {
        await onMessage!(
          userMessage(
            "chan-1",
            "https://x.com/photouser/status/900000000000000001",
            channel,
            "u-disabled",
            undefined,
            "other-user",
          ),
        );
      } finally {
        globalThis.fetch = originalFetch;
      }
      expect(fetches.n).toBe(0);
      expect(sent).toHaveLength(0);
    },
    30_000,
  );

  test(
    "bot-authored fxtwitter.com message does not loop",
    async () => {
      captureEnv();
      workspace = makeWorkspace(undefined, ENABLED_ACCESS);
      const { client, channel, sent } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      const originalFetch = globalThis.fetch;
      const fetches = { n: 0 };
      globalThis.fetch = (async () => jsonTweet(PHOTO_TWEET, fetches)) as any;
      try {
        await onMessage!(
          userMessage(
            "chan-1",
            "https://fxtwitter.com/photouser/status/900000000000000001",
            channel,
            "u-bot",
            undefined,
            "bot-user",
            true,
          ),
        );
      } finally {
        globalThis.fetch = originalFetch;
      }
      expect(fetches.n).toBe(0);
      expect(sent).toHaveLength(0);
    },
    30_000,
  );

  test(
    "owner prompt with a tweet link plus other text still runs an agent turn and does not unfurl",
    async () => {
      captureEnv();
      workspace = makeWorkspace(undefined, {
        owner: "owner-1",
        channels: ["chan-1"],
        policies: {
          channels: { "chan-1": { capabilities: ["tweet-unfurl", "agent"] } },
        },
      });
      const { client, channel, sent, root } = workspace;
      await startBridge({ client: client as any });
      const onMessage = client.handlers.get("messageCreate");
      const originalFetch = globalThis.fetch;
      const fetches = { n: 0 };
      globalThis.fetch = (async () => jsonTweet(PHOTO_TWEET, fetches)) as any;
      try {
        await onMessage!(
          userMessage(
            "chan-1",
            "https://x.com/photouser/status/900000000000000001 what do you think?",
            channel,
            "u-owner",
          ),
        );
        await waitFor(() => sent.length >= 3, "owner agent summary, reply, and resume");
      } finally {
        globalThis.fetch = originalFetch;
      }
      expect(fetches.n).toBe(0);
      expect(sent).toHaveLength(3);
      expect(sent.every((entry) => !entry.embeds)).toBe(true);
      expect(sent[0].content).toContain("understood:");
      expect(sent[0].replyTo).toBe("u-owner");
      expect(existsSync(join(root, "opencode-calls.jsonl"))).toBe(true);
    },
    30_000,
  );
});
