import { afterEach, describe, expect, test } from "bun:test";
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { startBridge } from "./bridge";

type Sent = { channelId: string; content: string };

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
    send: async (content: string) => {
      sent.push({ channelId, content });
    },
  };
}

function userMessage(channelId: string, content: string, channel: any) {
  return {
    author: { id: "owner-1", bot: false },
    guildId: null,
    channelId,
    content,
    channel,
  };
}

async function waitFor(check: () => boolean, label: string, timeoutMs = 10_000): Promise<void> {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    if (check()) return;
    await Bun.sleep(20);
  }
  throw new Error(`timed out waiting for ${label}`);
}

function writeFakeOpencode(bin: string, logPath: string): void {
  const fakeOpencode = join(bin, "opencode");
  writeFileSync(
    fakeOpencode,
    `#!/usr/bin/env bun
import { appendFileSync } from "node:fs";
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
const resumed = sIdx >= 0 && args[sIdx + 1] === "ses_e2e_1";
const session = "ses_e2e_1";
console.log(JSON.stringify({ type: "step_start", sessionID: session }));
console.log(JSON.stringify({
  type: "text",
  sessionID: session,
  part: { type: "text", text: resumed ? "resumed " + prompt : "heard " + prompt },
}));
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

function makeWorkspace(pending?: unknown): Workspace {
  const root = mkdtempSync(join(tmpdir(), "jarvis-bridge-e2e-"));
  const cfg = join(root, "config");
  const st = join(root, "state");
  const repo = join(root, "repo");
  const bin = join(root, "bin");
  for (const dir of [cfg, st, repo, bin]) mkdirSync(dir, { recursive: true });

  writeFileSync(join(cfg, ".env"), "DISCORD_BOT_TOKEN=test-token\n", { mode: 0o600 });
  writeFileSync(join(cfg, "access.json"), JSON.stringify({ owner: "owner-1", channels: ["chan-1"] }));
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
  writeFakeOpencode(bin, join(root, "opencode-calls.jsonl"));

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

describe("e2e bridge: caveman read-back and session resume", () => {
  test(
    "message gets caveman read-back, reply, resume command, then resumes same session",
    async () => {
      captureEnv();
      workspace = makeWorkspace();
      const { client, channel, sent, repo } = workspace;
      await startBridge({ client: client as any });

      const onMessage = client.handlers.get("messageCreate");
      expect(onMessage).toBeTruthy();

      await onMessage!(userMessage("chan-1", "caveman: fix the flaky test\nignore this second line", channel));
      await waitFor(() => sent.length >= 3, "first ack, reply, and resume messages");

      expect(sent[0].content).toContain("🪨 read: caveman: fix the flaky test");
      expect(sent[0].content).not.toContain("ignore this second line");
      expect(sent[0].content).toContain("opencode-go/deepseek-v4.1-flash#low");
      expect(sent[0].content).toContain(repo);
      expect(sent[1].content).toBe("heard caveman: fix the flaky test\nignore this second line");
      expect(sent[2].content).toContain("↩ resume:");
      expect(sent[2].content).toContain(`cd ${repo} && opencode run -s ses_e2e_1`);
      expect(sent[2].content).toContain('opencode-go/deepseek-v4.1-flash#low "continue"');

      await onMessage!(userMessage("chan-1", "now show the resume works", channel));
      await waitFor(() => sent.length >= 6, "second ack, reply, and resume messages");

      expect(sent[3].content).toContain("🪨 read: now show the resume works");
      expect(sent[4].content).toBe("resumed now show the resume works");
      expect(sent[5].content).toContain("opencode run -s ses_e2e_1");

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

      expect(sent.length).toBe(3);
      expect(sent[0].content).toBe("↩ replay: caveman: reply after restart");
      expect(sent[0].content).not.toContain("ignore this second line");
      expect(sent[1].content).toBe("heard caveman: reply after restart\nignore this second line");
      expect(sent[2].content).toContain("↩ resume:");
      expect(sent[2].content).toContain(`cd ${repo} && opencode run -s ses_e2e_1`);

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
      await onMessage!(userMessage("chan-1", "please boom", channel));
      await waitFor(() => sent.length >= 2, "read-back and failure reply");

      expect(sent[0].content).toContain("🪨 read: please boom");
      expect(sent[1].content).toContain("agent failed (exit 1)");
      expect(sent[1].content).toContain("kaboom: no provider available");

      const pending = JSON.parse(readFileSync(join(workspace.root, "state", "pending.json"), "utf8"));
      expect(pending).toEqual([]);
    },
    30_000,
  );
});
