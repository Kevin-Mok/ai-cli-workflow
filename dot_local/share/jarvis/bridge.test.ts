import { describe, expect, test, beforeAll, afterAll } from "bun:test";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync, chmodSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  buildArgv,
  parseOutput,
  resolveChat,
  applyCommand,
  ChatQueue,
  filterOutbound,
  chunk,
  createApproval,
  consumeApproval,
  loadHarnesses,
} from "./bridge";

const H = loadHarnesses();
const defaultState = () => ({
  harness: "opencode",
  model: "opencode-go/deepseek-v4.1-flash",
  effort: "low",
  workdir: "/tmp/work",
  session_id: null as string | null,
});

describe("1. buildArgv", () => {
  test("substitutes prompt and model alias, omits session args when no session", () => {
    const argv = buildArgv(H.harnesses.opencode, {
      prompt: "hello world",
      session_id: null,
      model: "1214",
      effort: "low",
    });
    expect(argv).toEqual([
      "opencode", "run", "hello world", "-m",
      "opencode-go/deepseek-v4.1-flash#low", "--format", "json", "--auto",
    ]);
  });

  test("appends session_argv when session_id is set", () => {
    const argv = buildArgv(H.harnesses.opencode, {
      prompt: "hi",
      session_id: "ses_123",
      model: "glm",
      effort: "high",
    });
    expect(argv).toContain("zai-coding-plan/glm-5.4#high");
    expect(argv.slice(-2)).toEqual(["-s", "ses_123"]);
  });

  test("claude session resume and defaults", () => {
    const argv = buildArgv(H.harnesses.claude, {
      prompt: "p",
      session_id: "abc",
      model: "opus",
      effort: "medium",
    });
    expect(argv).toContain("--model");
    expect(argv[argv.indexOf("--model") + 1]).toBe("opus");
    expect(argv.slice(-2)).toEqual(["--resume", "abc"]);
  });
});

describe("2. parseOutput", () => {
  test("claude single JSON object", () => {
    const out = parseOutput("claude", JSON.stringify({ result: "hello", session_id: "s1" }));
    expect(out).toEqual({ text: "hello", session_id: "s1" });
  });

  test("opencode JSON lines with unknown shapes and non-JSON", () => {
    const lines = [
      "not json",
      JSON.stringify({ type: "step_start", sessionID: "ses_a" }),
      JSON.stringify({ type: "text", part: { type: "text", text: "Hello " } }),
      JSON.stringify({ part: { type: "text", text: "world", sessionID: "ses_a" } }),
      JSON.stringify({ text: "!" }),
      JSON.stringify({ weird: true }),
    ].join("\n");
    const out = parseOutput("opencode", lines);
    expect(out.session_id).toBe("ses_a");
    expect(out.text).toBe("Hello world!");
  });

  test("tolerates empty or garbage output", () => {
    expect(parseOutput("opencode", "garbage\n")).toEqual({ text: "", session_id: null });
    expect(parseOutput("claude", "not json")).toEqual({ text: "", session_id: null });
  });
});

describe("3. resolveChat", () => {
  let oldState: string | undefined;
  beforeAll(() => {
    oldState = process.env.JARVIS_STATE_DIR;
    process.env.JARVIS_STATE_DIR = "/tmp/jarvis-test-state";
  });
  afterAll(() => {
    if (oldState === undefined) delete process.env.JARVIS_STATE_DIR;
    else process.env.JARVIS_STATE_DIR = oldState;
  });

  test("falls back to 1214 default and neutral workdir", () => {
    const s = resolveChat({}, {}, "chan1");
    expect(s).toEqual({
      harness: "opencode",
      model: "opencode-go/deepseek-v4.1-flash",
      effort: "low",
      workdir: "/tmp/jarvis-test-state/home",
      session_id: null,
    });
  });

  test("channel binding overrides default; parent binding for threads", () => {
    const channels = {
      c1: { harness: "claude", model: "opus", effort: "high", workdir: "/repo" },
    };
    const s = resolveChat({}, channels, "c1");
    expect(s.harness).toBe("claude");
    expect(s.model).toBe("opus");
    expect(s.workdir).toBe("/repo");
    const t = resolveChat({}, channels, "thread1", "c1");
    expect(t.harness).toBe("claude");
    expect(t.model).toBe("opus");
    expect(t.workdir).toBe("/repo");
  });

  test("thread session state overrides channel binding", () => {
    const channels = { c1: { harness: "claude", model: "opus", effort: "high", workdir: "/repo" } };
    const sessions = { t1: { harness: "opencode", model: "zai-coding-plan/glm-5.4", effort: "low", workdir: "/repo", session_id: "ses_t" } };
    const s = resolveChat(sessions, channels, "t1", "c1");
    expect(s.harness).toBe("opencode");
    expect(s.model).toBe("zai-coding-plan/glm-5.4");
    expect(s.session_id).toBe("ses_t");
  });
});

describe("4. applyCommand", () => {
  let tmp: string;
  beforeAll(() => {
    tmp = mkdtempSync(join(tmpdir(), "jarvis-cmd-"));
    mkdirSync(join(tmp, "proj"));
    process.env.HOME = process.env.HOME; // keep real HOME for ~ expansion test
  });
  afterAll(() => rmSync(tmp, { recursive: true, force: true }));

  test("alias harness claude sets sonnet medium", () => {
    const r = applyCommand(defaultState(), "h", ["claude"]);
    expect(r.state.harness).toBe("claude");
    expect(r.state.model).toBe("sonnet");
    expect(r.state.effort).toBe("medium");
  });

  test("harness opencode sets 1214 default", () => {
    const cur = { ...defaultState(), harness: "claude", model: "opus", effort: "high" };
    const r = applyCommand(cur, "harness", ["opencode"]);
    expect(r.state.harness).toBe("opencode");
    expect(r.state.model).toBe("opencode-go/deepseek-v4.1-flash");
    expect(r.state.effort).toBe("low");
  });

  test("unknown harness rejected", () => {
    const cur = defaultState();
    const r = applyCommand(cur, "harness", ["codex"]);
    expect(r.state).toEqual(cur);
    expect(r.reply).toContain("unknown harness");
  });

  test("model alias resolves and validates", () => {
    const cur = { ...defaultState(), harness: "claude", model: "sonnet", effort: "medium" };
    const ok = applyCommand(cur, "m", ["opus"]);
    expect(ok.state.model).toBe("opus");
    const bad = applyCommand(cur, "model", ["nope"]);
    expect(bad.state.model).toBe("sonnet");
    expect(bad.reply).toContain("unknown model");
    expect(bad.reply).toContain("sonnet");
  });

  test("opencode provided model list validation", () => {
    const cur = defaultState();
    const ok = applyCommand(cur, "m", ["glm"], { opencodeModels: ["opencode-go/deepseek-v4.1-flash", "zai-coding-plan/glm-5.4"] });
    expect(ok.state.model).toBe("zai-coding-plan/glm-5.4");
    const bad = applyCommand(cur, "m", ["bogus"], { opencodeModels: ["opencode-go/deepseek-v4.1-flash"] });
    expect(bad.state.model).toBe("opencode-go/deepseek-v4.1-flash");
    expect(bad.reply).toContain("unknown model");
  });

  test("effort validates", () => {
    const cur = defaultState();
    expect(applyCommand(cur, "e", ["high"]).state.effort).toBe("high");
    const bad = applyCommand(cur, "effort", ["extreme"]);
    expect(bad.state.effort).toBe("low");
    expect(bad.reply).toContain("unknown effort");
  });

  test("default resets harness/model/effort", () => {
    const cur = { ...defaultState(), harness: "claude", model: "opus", effort: "high", workdir: "/keep" };
    const r = applyCommand(cur, "d", []);
    expect(r.state.harness).toBe("opencode");
    expect(r.state.model).toBe("opencode-go/deepseek-v4.1-flash");
    expect(r.state.effort).toBe("low");
    expect(r.state.workdir).toBe("/keep");
  });

  test("new clears session_id", () => {
    const cur = { ...defaultState(), session_id: "ses_1" };
    expect(applyCommand(cur, "n", []).state.session_id).toBeNull();
  });

  test("cd accepts existing absolute dir and ~ expansion, rejects bad", () => {
    const cur = defaultState();
    const ok = applyCommand(cur, "c", [join(tmp, "proj")]);
    expect(ok.state.workdir).toBe(join(tmp, "proj"));
    const rel = applyCommand(cur, "cd", ["relative/dir"]);
    expect(rel.state.workdir).toBe("/tmp/work");
    expect(rel.reply).toContain("absolute");
    const missing = applyCommand(cur, "cd", [join(tmp, "missing")]);
    expect(missing.state.workdir).toBe("/tmp/work");
    expect(missing.reply).toContain("does not exist");
    const home = applyCommand(cur, "cd", ["~/linux-config"]);
    expect(home.state.workdir).toContain("/linux-config");
    expect(home.state.workdir.startsWith("/")).toBe(true);
  });

  test("status, bind, approve, deny aliases", () => {
    const cur = { ...defaultState(), session_id: "ses_x" };
    const st = applyCommand(cur, "s", []);
    expect(st.reply).toContain("opencode-go/deepseek-v4.1-flash");
    expect(st.reply).toContain("ses_x");
    expect(applyCommand(cur, "b", []).reply).toContain("bound");
    expect(applyCommand(cur, "a", ["abc123"]).reply).toContain("abc123");
    expect(applyCommand(cur, "x", ["abc123"]).reply).toContain("abc123");
    expect(applyCommand(cur, "approve", []).reply).toContain("usage");
    expect(applyCommand(cur, "nope", []).reply).toContain("unknown command");
  });
});

describe("5. ChatQueue", () => {
  test("same chat jobs run strictly sequentially in FIFO order", async () => {
    const q = new ChatQueue();
    const log: string[] = [];
    const job = (label: string, ms: number) => () =>
      new Promise<void>((resolve) => {
        log.push(`start:${label}`);
        setTimeout(() => {
          log.push(`end:${label}`);
          resolve();
        }, ms);
      });
    const p1 = q.enqueue("a", job("1", 30));
    const p2 = q.enqueue("a", job("2", 5));
    const p3 = q.enqueue("a", job("3", 10));
    await Promise.all([p1, p2, p3]);
    expect(log).toEqual(["start:1", "end:1", "start:2", "end:2", "start:3", "end:3"]);
  });

  test("different chats run concurrently", async () => {
    const q = new ChatQueue();
    const log: string[] = [];
    let releaseA!: () => void;
    const aGate = new Promise<void>((r) => (releaseA = r));
    const pa = q.enqueue("a", async () => {
      log.push("a-start");
      await aGate;
      log.push("a-end");
    });
    const pb = q.enqueue("b", async () => {
      log.push("b-run");
    });
    await pb;
    expect(log).toEqual(["a-start", "b-run"]);
    releaseA();
    await pa;
    expect(log).toEqual(["a-start", "b-run", "a-end"]);
  });

  test("rejected job does not block later jobs", async () => {
    const q = new ChatQueue();
    const p1 = q.enqueue("a", () => Promise.reject(new Error("boom")));
    await expect(p1).rejects.toThrow("boom");
    expect(await q.enqueue("a", () => 42)).toBe(42);
  });
});

describe("6. filterOutbound", () => {
  let dir: string;
  let script: string;
  beforeAll(() => {
    dir = mkdtempSync(join(tmpdir(), "jarvis-filter-"));
    script = join(dir, "fake-filter.py");
    writeFileSync(
      script,
      [
        "import sys",
        "data = sys.stdin.read()",
        "if 'FAKE_TOKEN' in data:",
        "    sys.exit(1)",
        "sys.stdout.write(data.replace('secret', '[redacted]'))",
        "",
      ].join("\n"),
    );
    chmodSync(script, 0o700);
  });
  afterAll(() => rmSync(dir, { recursive: true, force: true }));

  test("returns sanitized stdout on exit 0", async () => {
    const out = await filterOutbound("my secret text", script);
    expect(out).toBe("my [redacted] text");
  });

  test("fails closed (null) on non-zero exit", async () => {
    expect(await filterOutbound("contains FAKE_TOKEN here", script)).toBeNull();
  });

  test("fails closed (null) on missing filter or bad exit", async () => {
    expect(await filterOutbound("hello", join(dir, "does-not-exist.py"))).toBeNull();
  });
});

describe("7. chunk", () => {
  test("returns [] for empty text", () => {
    expect(chunk("", 1900)).toEqual([]);
  });

  test("splits on newline boundaries and respects limit", () => {
    const text = ["aaa", "bbb", "ccc", "ddd"].join("\n");
    const parts = chunk(text, 7);
    expect(parts).toEqual(["aaa\nbbb", "ccc\nddd"]);
    for (const p of parts) expect(p.length).toBeLessThanOrEqual(7);
  });

  test("hard-splits long lines and never loses text", () => {
    const text = "x".repeat(25) + "\nshort";
    const parts = chunk(text, 10);
    for (const p of parts) expect(p.length).toBeLessThanOrEqual(10);
    expect(parts.join("").replace(/\n/g, "")).toBe("x".repeat(25) + "short");
  });

  test("1900 default limit with realistic long text", () => {
    const text = Array.from({ length: 200 }, (_, i) => `line ${i} ${"z".repeat(30)}`).join("\n");
    const parts = chunk(text);
    expect(parts.length).toBeGreaterThan(1);
    for (const p of parts) expect(p.length).toBeLessThanOrEqual(1900);
    expect(parts.join("\n")).toBe(text);
  });
});

describe("8. approvals", () => {
  test("createApproval returns short id and stores entry", () => {
    const store: any = {};
    const id = createApproval(store, "chan1", "run dangerous thing");
    expect(id.length).toBeGreaterThanOrEqual(4);
    expect(id.length).toBeLessThanOrEqual(16);
    expect(store[id].chat).toBe("chan1");
    expect(store[id].prompt).toBe("run dangerous thing");
    expect(store[id].used).toBe(false);
    const id2 = createApproval(store, "chan1", "other");
    expect(id2).not.toBe(id);
  });

  test("consumeApproval only once and only for owner", () => {
    const store: any = {};
    const id = createApproval(store, "chan1", "prompt");
    expect(consumeApproval(store, id, "intruder", "owner1")).toBe(false);
    expect(store[id].used).toBe(false);
    expect(consumeApproval(store, id, "owner1", "owner1")).toBe(true);
    expect(store[id].used).toBe(true);
    expect(consumeApproval(store, id, "owner1", "owner1")).toBe(false);
    expect(consumeApproval(store, "missing", "owner1", "owner1")).toBe(false);
  });
});
