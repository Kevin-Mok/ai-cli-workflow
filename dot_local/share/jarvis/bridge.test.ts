import { describe, expect, test, beforeAll, afterAll } from "bun:test";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, chmodSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";
import { execFileSync } from "node:child_process";
import {
  buildArgv,
  buildEnv,
  parseOutput,
  resolveChat,
  applyCommand,
  ChatQueue,
  filterOutbound,
  chunk,
  createApproval,
  consumeApproval,
  loadHarnesses,
  isOwner,
  requireOwner,
  workdirError,
  parseApprovalText,
  pickApprovalsChannelId,
  pickSessionUpdate,
  approvalComponents,
  approvalChallengeText,
  parseModels,
  loadModels,
  collectProcess,
  stripOptionalAddress,
  capabilitiesFor,
  canRunCommand,
  commandsForCapabilities,
  guildCommandCapabilities,
  ALL_CAPABILITIES,
  APPROVAL_TTL_MS,
  AUTO_APPROVE_TURNS,
  condenseInstruction,
  splitUnderstanding,
  resolveSessionKey,
  withUnderstandingPrefix,
  resumeCommand,
  resolveAlias,
  modelChoices,
  checkinText,
  understandingFromOutputLine,
  outboundPayload,
  chatMode,
  hasGroupChatConflict,
  formatUsageReport,
  paceUseNow,
  jarvisPersonaPath,
  mePersonaPath,
  leoPersonaPath,
  leoAssetDir,
  writeBridgeHeartbeat,
  HEARTBEAT_INTERVAL_MS,
  HEARTBEAT_STALE_MS,
  parsePersonalityVersion,
  personalityContentAtVersion,
  personalityVersion,
  personalityVersionAvailable,
  personalityVersionChoices,
  personalityVersionHistory,
  personalityVersions,
} from "./bridge";

const H = loadHarnesses();
const defaultState = () => ({
  harness: "opencode",
  model: "opencode-go/deepseek-v4.1-flash",
  effort: "low",
  workdir: "/tmp/work",
  session_id: null as string | null,
  personality: "jarvis" as "jarvis" | "me" | "leo",
});

describe("1. buildArgv", () => {
  test("normal bridge turns always run auto-approved", () => {
    expect(AUTO_APPROVE_TURNS).toBe(true);
  });

  test("substitutes prompt and model alias, omits session args when no session", () => {
    const argv = buildArgv(H.harnesses.opencode, {
      prompt: "hello world",
      session_id: null,
      model: "1214",
      effort: "low",
    });
    expect(argv).toEqual([
      "opencode", "run", "--standalone", "hello world", "-m",
      "opencode-go/deepseek-v4.1-flash#low", "--format", "json",
    ]);
    expect(argv).not.toContain("--auto");
  });

  test("safe profile allows project edits, denies external paths, and asks for sudo; never uses --auto", () => {
    const safe = buildArgv(H.harnesses.opencode, { prompt: "hi", model: "1214", effort: "low" });
    expect(safe).toContain("--standalone");
    expect(safe).not.toContain("--auto");
    const approved = buildArgv(H.harnesses.opencode, { prompt: "hi", model: "1214", effort: "low", approved: true });
    expect(approved).toContain("--standalone");
    expect(approved).not.toContain("--auto");
    const safeEnv = JSON.parse(Object.values(buildEnv(H.harnesses.opencode, {}))[0]);
    const approvedEnv = JSON.parse(Object.values(buildEnv(H.harnesses.opencode, { approved: true }))[0]);
    expect(safeEnv.permissions).toContainEqual({ action: "external_directory", resource: "*", effect: "deny" });
    expect(safeEnv.permissions).toContainEqual({ action: "shell", resource: "*sudo*", effect: "ask" });
    expect(approvedEnv.permissions).toEqual([{ action: "*", resource: "*", effect: "allow" }]);
  });

  test("claude profiles stay restricted and accept project edits without bypassPermissions", () => {
    const safe = buildArgv(H.harnesses.claude, { prompt: "p", model: "opus", effort: "medium" });
    expect(safe[safe.indexOf("--permission-mode") + 1]).toBe("acceptEdits");
    expect(safe).toContain("--restricted");
    expect(safe[safe.indexOf("--setting-sources") + 1]).toBe("");
    expect(safe).toContain("--disallowedTools");
    expect(safe.join(" ")).toContain("Bash(*sudo*)");
    expect(safe).not.toContain("bypassPermissions");
    const approved = buildArgv(H.harnesses.claude, { prompt: "p", model: "opus", effort: "medium", approved: true });
    expect(approved[approved.indexOf("--permission-mode") + 1]).toBe("bypassPermissions");
    expect(approved).not.toContain("--restricted");
    expect(approved).not.toContain("--disallowedTools");
  });

  test("prompt starting with dash is prefixed with a space", () => {
    const argv = buildArgv(H.harnesses.opencode, { prompt: "--help", model: "1214", effort: "low" });
    expect(argv[argv.indexOf("--standalone") + 1]).toBe(" --help");
    expect(argv).not.toContain("--help");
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
    expect(out).toEqual({ text: "hello", session_id: "s1", denied: [] });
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
    expect(out.text).toBe("Hello \n\nworld\n\n!");
    expect(out.denied).toEqual([]);
  });

  test("tolerates empty or garbage output", () => {
    expect(parseOutput("opencode", "garbage\n")).toEqual({ text: "", session_id: null, denied: [] });
    expect(parseOutput("claude", "not json")).toEqual({ text: "", session_id: null, denied: [] });
  });

  test("claude permission_denials described as tool: command/path", () => {
    const out = parseOutput("claude", JSON.stringify({
      result: "blocked",
      session_id: "s1",
      permission_denials: [
        { tool_name: "Bash", tool_input: { command: "rm -rf /tmp/x" } },
        { tool_name: "Edit", tool_input: { file_path: "/repo/a.ts" } },
      ],
    }));
    expect(out.denied).toEqual(["Bash: rm -rf /tmp/x", "Edit: /repo/a.ts"]);
  });

  test("opencode rejected tool_use events become denied actions", () => {
    const lines = [
      JSON.stringify({
        type: "tool_use",
        sessionID: "ses_x",
        part: {
          type: "tool",
          tool: "shell",
          state: {
            status: "error",
            input: { command: "rm -rf foo" },
            error: "This non-interactive run cannot ask the user for permission, so the request was rejected.",
          },
        },
      }),
      JSON.stringify({
        type: "tool_use",
        part: {
          type: "tool",
          tool: "write",
          state: { status: "error", input: { filePath: "/tmp/a" }, error: "permission denied" },
        },
      }),
    ].join("\n");
    const out = parseOutput("opencode", lines);
    expect(out.session_id).toBe("ses_x");
    expect(out.denied).toEqual(["shell: rm -rf foo"]);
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
      personality: "jarvis",
    });
  });

  test("channel binding overrides default; parent binding for threads", () => {
    const channels = {
      c1: { harness: "claude", model: "opus", effort: "high", workdir: "/repo", personality: "me" },
    };
    const s = resolveChat({}, channels, "c1");
    expect(s.harness).toBe("claude");
    expect(s.model).toBe("opus");
    expect(s.workdir).toBe("/repo");
    expect(s.personality).toBe("me");
    const t = resolveChat({}, channels, "thread1", "c1");
    expect(t.harness).toBe("claude");
    expect(t.model).toBe("opus");
    expect(t.workdir).toBe("/repo");
    expect(t.personality).toBe("me");
  });

  test("thread session state overrides channel binding", () => {
    const channels = { c1: { harness: "claude", model: "opus", effort: "high", workdir: "/repo" } };
    const sessions = { t1: { harness: "opencode", model: "zai-coding-plan/glm-5.4", effort: "low", workdir: "/repo", session_id: "ses_t" } };
    const s = resolveChat(sessions, channels, "t1", "c1");
    expect(s.harness).toBe("opencode");
    expect(s.model).toBe("zai-coding-plan/glm-5.4");
    expect(s.session_id).toBe("ses_t");
  });

  test("expands ~ workdirs from channels.json to absolute paths", () => {
    const s = resolveChat({}, { c: { workdir: "~/linux-config" } }, "c");
    expect(s.workdir).toBe(join(homedir(), "linux-config"));
    expect(s.workdir.startsWith("/")).toBe(true);
  });

  test("workdirError reports missing or non-dir workdirs", () => {
    const dir = mkdtempSync(join(tmpdir(), "jarvis-wd-"));
    try {
      expect(workdirError(dir)).toBeNull();
      expect(workdirError(join(dir, "nope"))).toContain("does not exist");
      const file = join(dir, "file.txt");
      writeFileSync(file, "x");
      expect(workdirError(file)).toContain("not a directory");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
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

  test("alias harness claude sets haiku medium", () => {
    const r = applyCommand(defaultState(), "h", ["claude"]);
    expect(r.state.harness).toBe("claude");
    expect(r.state.model).toBe("haiku");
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

  test("default resets harness/model/effort/personality", () => {
    const cur = {
      ...defaultState(),
      harness: "claude",
      model: "opus",
      effort: "high",
      workdir: "/keep",
      personality: "me" as const,
      personality_version: "v1.0.0",
    };
    const r = applyCommand(cur, "d", []);
    expect(r.state.harness).toBe("opencode");
    expect(r.state.model).toBe("opencode-go/deepseek-v4.1-flash");
    expect(r.state.effort).toBe("low");
    expect(r.state.workdir).toBe("/keep");
    expect(r.state.personality).toBe("jarvis");
    expect(r.state.personality_version).toBeNull();
  });

  test("personality switches between jarvis and me and validates", () => {
    const cur = defaultState();
    const me = applyCommand(cur, "p", ["me"]);
    expect(me.state.personality).toBe("me");
    expect(me.reply).toContain("me");
    const jarvis = applyCommand(me.state, "personality", ["jarvis"]);
    expect(jarvis.state.personality).toBe("jarvis");
    const bad = applyCommand(me.state, "personality", ["other"]);
    expect(bad.state).toEqual(me.state);
    expect(bad.reply).toContain("unknown personality");
    const unavailable = applyCommand(cur, "personality", ["me"], { personaAvailable: { me: false } });
    expect(unavailable.state).toEqual(cur);
    expect(unavailable.reply).toContain("unavailable");
  });

  test("personality swaps to an available historical version and reverts", () => {
    const cur = { ...defaultState(), personality_version: "v2.0.0" };
    const checked: Array<[string, string]> = [];
    const old = applyCommand(cur, "p", ["jarvis", "v1.0.0"], {
      personalityVersionCheck: (name, version) => {
        checked.push([name, version]);
        return true;
      },
    });
    expect(checked).toEqual([["jarvis", "v1.0.0"]]);
    expect(old.state.personality).toBe("jarvis");
    expect(old.state.personality_version).toBe("v1.0.0");
    expect(old.reply).toBe("personality set to jarvis (v1.0.0)");
    expect(applyCommand(old.state, "s", []).reply).toContain("personality: jarvis (v1.0.0)");
    expect(applyCommand(old.state, "b", []).reply).toContain("jarvis (v1.0.0)");

    const latest = applyCommand(old.state, "personality", ["jarvis"]);
    expect(latest.state.personality_version).toBeNull();
    expect(latest.reply).toBe("personality set to jarvis");

    const minor = applyCommand(cur, "p", ["me", "v1.1.0"], {
      personalityVersionCheck: () => true,
    });
    expect(minor.state.personality_version).toBe("v1.1.0");

    const invalid = applyCommand(cur, "p", ["jarvis", "v1.1"], {
      personalityVersionCheck: () => true,
    });
    expect(invalid.state).toEqual(cur);
    expect(invalid.reply).toContain("invalid personality version");
    const unavailable = applyCommand(cur, "p", ["me", "v9.0.0"], {
      personalityVersionCheck: () => false,
    });
    expect(unavailable.state).toEqual(cur);
    expect(unavailable.reply).toContain('version v9.0.0 unavailable');
  });

  test("resolveChat keeps valid personality versions and omits invalid ones", () => {
    expect(
      resolveChat({ c1: { personality: "me", personality_version: "v1.0.0" } }, {}, "c1"),
    ).toMatchObject({ personality: "me", personality_version: "v1.0.0" });
    expect(
      resolveChat({ c1: { personality: "me", personality_version: "latest" } }, {}, "c1"),
    ).not.toHaveProperty("personality_version");
    expect(
      resolveChat({ c1: { personality_version: null } }, { c1: { personality_version: "v2.0.0" } }, "c1"),
    ).not.toHaveProperty("personality_version");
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
    const cur = { ...defaultState(), session_id: "ses_x", personality: "me" as const };
    const st = applyCommand(cur, "s", []);
    expect(st.reply).toContain("opencode-go/deepseek-v4.1-flash");
    expect(st.reply).toContain("ses_x");
    expect(st.reply).toContain("personality: me");
    expect(applyCommand(cur, "b", []).reply).toContain("bound");
    expect(applyCommand(cur, "a", ["abc123"]).reply).toContain("abc123");
    expect(applyCommand(cur, "x", ["abc123"]).reply).toContain("abc123");
    expect(applyCommand(cur, "approve", []).reply).toContain("usage");
    expect(applyCommand(cur, "nope", []).reply).toContain("unknown command");
  });

  test("version lists all personalities or one, validates, and reports unavailable", () => {
    const cur = defaultState();
    const versions = { jarvis: "v2.0.0", me: "v1.0.0", leo: null };
    const all = applyCommand(cur, "v", [], { personalityVersions: versions });
    expect(all.state).toEqual(cur);
    expect(all.reply).toBe("jarvis: v2.0.0\nme: v1.0.0\nleo: unavailable");
    const one = applyCommand(cur, "version", ["jarvis"], { personalityVersions: versions });
    expect(one.reply).toBe("jarvis: v2.0.0");
    const bad = applyCommand(cur, "version", ["other"], { personalityVersions: versions });
    expect(bad.state).toEqual(cur);
    expect(bad.reply).toContain("unknown personality");
    expect(bad.reply).toContain("jarvis, me, leo");
  });
});

describe("4b. usage command formatting", () => {
  const pacePayload = () => ({
    roles: { planning: { command: "claude --model sonnet --effort low -p" } },
    codex: { model: "gpt-6-luna" },
    opencode_go: { interactive_model: "opencode-go/deepseek-v4.1-flash" },
    free_pool: { status: "BUFFER", remaining_steps: 0, remaining_tokens: 0 },
    lanes: [
      {
        provider: "claude", name: "Claude Pro", available: true, status: "ON PACE",
        windows: [
          { id: "five_hour", label: "5h", remaining_pct: 100, burn_multiple: null, status: "ON PACE" },
          { id: "seven_day", label: "7d", remaining_pct: 98, burn_multiple: 0.1, status: "ON PACE" },
        ],
      },
      {
        provider: "zai", name: "Z.ai Lite", available: true, status: "SURPLUS",
        windows: [
          { id: "five_hour", label: "5h", remaining_pct: 56, burn_multiple: 0.9, status: "ON PACE" },
          { id: "weekly", label: "7d", remaining_pct: 38, burn_multiple: 0.7, status: "SURPLUS" },
        ],
      },
      {
        provider: "opencode-go", name: "OpenCode Go", available: true, status: "THROTTLE",
        windows: [{ id: "rolling", label: "5h", remaining_pct: 78, burn_multiple: 2.5, status: "THROTTLE" }],
      },
    ],
  });

  test("formats quota lanes as one horizontal line with push rate plus Use now", () => {
    const report = formatUsageReport(pacePayload());
    expect(report).toBe(
      [
        "📊 **Quota**",
        "🟩 **Claude Pro** · 5h 100% · 7d 98% · push 10x · → sonnet",
        "🟨 **Z.ai Lite** · 5h 56% · 7d 38% · push 1.4x · → glm-5.4",
        "🟩 **OpenCode Go** · 5h 78% · 2.5x fast · ease off · → ds-1214",
        "🆓 **OpenCode Free** · buffer · 0 steps",
        "👉 **Use now:** sonnet · Claude Pro (7d 98% left · push 10x)",
      ].join("\n"),
    );
    expect(report.split("\n").filter((line) => line.startsWith("🟩") && line.includes("Claude Pro"))).toHaveLength(1);
    expect(report).not.toContain("```");
    expect(report).not.toContain("AI usage");
    expect(report).not.toContain("sessions");
  });

  test("adds the clock, OpenDesign spend and the free-pool reset time", () => {
    const pace = pacePayload();
    pace.toronto = "Sun 2026-12-20 21:18 EST";
    pace.free_pool = { status: "BUFFER", remaining_steps: 0, remaining_tokens: 0, resets_in: "17h 2m" };
    pace.opendesign = { spend_7d_usd: 0.02, pool_7d_usd: 74 };
    pace.lanes.push({
      provider: "opendesign", name: "OpenDesign Go-Plus", available: true, status: "INFO",
      windows: [{ id: "rolling_7d", label: "7d", remaining_pct: null, status: "INFO" }],
    });
    const lines = formatUsageReport(pace).split("\n");
    expect(lines[0]).toBe("📊 **Quota** · Sun 21:18 EST");
    expect(lines).toContain("💰 **OpenDesign Go-Plus** · $0.02/$74 7d · manual check");
    expect(lines).toContain("🆓 **OpenCode Free** · buffer · 0 steps · reset 17h 2m");
  });

  test("pace use-now picks free pool first and honors expiring and throttle", () => {
    const free = pacePayload();
    free.free_pool.status = "FREE";
    expect(paceUseNow(free)).toBe("👉 **Use now:** ds-1214-free · OpenCode Free (24h open)");

    const expiring = pacePayload();
    expiring.lanes[1].status = "USE NOW (EXPIRING)";
    expect(paceUseNow(expiring)).toContain("Z.ai Lite (7d 38% left · push 1.4x)");

    const allThrottled = pacePayload();
    allThrottled.lanes = allThrottled.lanes.map((l: any) => ({ ...l, status: "THROTTLE" }));
    expect(paceUseNow(allThrottled)).toBe("👉 **Use now:** no usable quota lane");
  });

  test("handles missing pace data without throwing", () => {
    expect(formatUsageReport(null)).toBe("usage unavailable: ai-pace returned no data");
    expect(formatUsageReport({ lanes: [] })).toBe("usage unavailable: ai-pace returned no quota lanes");
  });

  test("registers /usage and /u with the commands capability", () => {
    expect(applyCommand(defaultState(), "usage", []).reply).toContain("unknown command");
    expect(canRunCommand(new Set(["commands"]), "usage")).toBe(true);
    expect(canRunCommand(new Set(["commands"]), "u")).toBe(true);
    expect(canRunCommand(new Set(["remind"]), "usage")).toBe(false);
  });

  test("registers /weather and /w with the commands capability", () => {
    expect(canRunCommand(new Set(["commands"]), "weather")).toBe(true);
    expect(canRunCommand(new Set(["commands"]), "w")).toBe(true);
    expect(canRunCommand(new Set(["remind"]), "weather")).toBe(false);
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
    expect(consumeApproval(store, id, "owner1", "")).toBe(false);
  });

  test("consumeApproval rejects approvals older than 24h", () => {
    const store: any = {};
    const old = createApproval(store, "chan1", "prompt");
    store[old].created = Date.now() - APPROVAL_TTL_MS - 1000;
    expect(consumeApproval(store, old, "owner1", "owner1")).toBe(false);
    expect(store[old].used).toBe(false);
    const fresh = createApproval(store, "chan1", "p2");
    store[fresh].created = Date.now() - 23 * 60 * 60 * 1000;
    expect(consumeApproval(store, fresh, "owner1", "owner1")).toBe(true);
  });
});

describe("9. owner security", () => {
  test("isOwner rejects empty owner", () => {
    expect(isOwner("u1", "u1")).toBe(true);
    expect(isOwner("u1", "")).toBe(false);
    expect(isOwner("", "")).toBe(false);
    expect(isOwner("u1", "u2")).toBe(false);
  });

  test("requireOwner throws when access.json has no owner", () => {
    expect(() => requireOwner({})).toThrow();
    expect(() => requireOwner({ channels: ["c"] })).toThrow();
    expect(requireOwner({ owner: "u1" })).toBe("u1");
  });
});

describe("10. approval helpers", () => {
  test("parseApprovalText handles APPROVE/DENY forms", () => {
    expect(parseApprovalText("APPROVE abc123")).toEqual({ action: "approve", id: "abc123" });
    expect(parseApprovalText("deny abc123")).toEqual({ action: "deny", id: "abc123" });
    expect(parseApprovalText("APPROVE")).toBeNull();
    expect(parseApprovalText("hello APPROVE abc")).toBeNull();
  });

  test("pickApprovalsChannelId picks named approvals or fallback", () => {
    const names: Record<string, string> = { c1: "lc", c2: "approvals" };
    expect(pickApprovalsChannelId(["c1", "c2"], (id) => names[id], "c1")).toBe("c2");
    expect(pickApprovalsChannelId(["c1"], (id) => names[id], "c1")).toBe("c1");
  });

  test("approval challenge includes denied actions, note, and buttons", () => {
    const text = approvalChallengeText("abc123", ["shell: rm -rf x"]);
    expect(text).toContain("shell: rm -rf x");
    expect(text).toContain("abc123");
    expect(text).toContain("project-scoped permissions (no full-PC bypass)");
    const ids = JSON.stringify(approvalComponents("abc123"));
    expect(ids).toContain("approve:abc123");
    expect(ids).toContain("deny:abc123");
  });
});

describe("11. session update after run", () => {
  const cur = { harness: "opencode", model: "zai", effort: "low", workdir: "/w", session_id: "ses_old" };

  test("writes session into current state when harness unchanged", () => {
    const next = pickSessionUpdate(cur, { harness: "opencode", resetToken: 0 }, 0, "ses_new");
    expect(next).toEqual({ ...cur, session_id: "ses_new" });
  });

  test("ignores session when harness changed mid-run", () => {
    const changed = { ...cur, harness: "claude" };
    expect(pickSessionUpdate(changed, { harness: "opencode", resetToken: 0 }, 0, "ses_new")).toBeNull();
  });

  test("/new mid-run wins via reset token", () => {
    const afterNew = { ...cur, session_id: null };
    expect(pickSessionUpdate(afterNew, { harness: "opencode", resetToken: 0 }, 1, "ses_new")).toBeNull();
  });

  test("preserves /m change and only updates session_id", () => {
    const changedModel = { ...cur, model: "other" };
    const next = pickSessionUpdate(changedModel, { harness: "opencode", resetToken: 0 }, 0, "ses_new");
    expect(next?.model).toBe("other");
    expect(next?.session_id).toBe("ses_new");
  });

  test("null session yields null", () => {
    expect(pickSessionUpdate(cur, { harness: "opencode", resetToken: 0 }, 0, null)).toBeNull();
  });
});

describe("12. models and process output", () => {
  test("parseModels keeps lines containing slash", () => {
    expect(parseModels("opencode-go/a\nnoise\nzai/b \n\nopencode-go/a\n")).toEqual(["opencode-go/a", "zai/b"]);
  });

  test("loadModels runs modelsCmd and parses stdout", async () => {
    const models = await loadModels(["bun", "-e", "console.log('opencode-go/a\\nno\\nzai/b')"]);
    expect(models).toEqual(["opencode-go/a", "zai/b"]);
    expect(await loadModels(undefined)).toEqual([]);
  });

  test("collectProcess reads large stdout and stderr concurrently", async () => {
    const code = "process.stdout.write('a'.repeat(300000)); process.stderr.write('b'.repeat(300000));";
    const proc = Bun.spawn(["bun", "-e", code], { stdin: "ignore", stdout: "pipe", stderr: "pipe" });
    const res = await collectProcess(proc, 10_000);
    expect(res.timedOut).toBe(false);
    expect(res.code).toBe(0);
    expect(res.stdout.length).toBe(300000);
    expect(res.stderr.length).toBe(300000);
  });
});

// Shapes captured from real CLI runs (2026-12-16).
test("parseOutput claude reads the result event from an event array", async () => {
  const { parseOutput } = await import("./bridge");
  const out = JSON.stringify([
    { type: "system", subtype: "init", session_id: "s1" },
    { type: "result", result: "hi", session_id: "s1", permission_denials: [{ tool_name: "Bash", tool_input: { command: "touch A" } }] },
  ]);
  expect(parseOutput("claude", out)).toEqual({ text: "hi", session_id: "s1", denied: ["Bash: touch A"] });
});

test("claude safe profile ignores user settings and confines file tools to workdir", async () => {
  const { buildArgv, loadHarnesses } = await import("./bridge");
  const argv = buildArgv(loadHarnesses().harnesses.claude, { prompt: "x" });
  expect(argv[argv.indexOf("--permission-mode") + 1]).toBe("acceptEdits");
  expect(argv).toContain("--restricted");
  expect(argv[argv.indexOf("--setting-sources") + 1]).toBe("");
});

test("parseOutput opencode separates multiple text parts", async () => {
  const { parseOutput } = await import("./bridge");
  const line = (t: string) => JSON.stringify({ type: "text", sessionID: "s", part: { type: "text", text: t } });
  expect(parseOutput("opencode", `${line("one")}\n${line("two")}`).text).toBe("one\n\ntwo");
});

describe("13. optional jarvis address", () => {
  test("strips a leading jarvis address so bare and addressed messages match", () => {
    expect(stripOptionalAddress("health")).toBe("health");
    expect(stripOptionalAddress("jarvis health")).toBe("health");
    expect(stripOptionalAddress("Jarvis, health")).toBe("health");
    expect(stripOptionalAddress("  jarvis   health  ")).toBe("health");
    expect(stripOptionalAddress("jarvis health check please")).toBe("health check please");
  });

  test("leaves words merely starting with jarvis untouched", () => {
    expect(stripOptionalAddress("jarvishedge")).toBe("jarvishedge");
    expect(stripOptionalAddress("health jarvis")).toBe("health jarvis");
  });

  test("keeps a lone jarvis address", () => {
    expect(stripOptionalAddress("jarvis")).toBe("jarvis");
  });
});

describe("14. guild capability policies", () => {
  const HEVIN = "430798446723727367";
  const PC = "1582831201968980202";
  const accessWithPolicy = {
    owner: "100000000000000001",
    channels: ["1582846931049128007", "1582831690252812300"],
    policies: {
      guilds: {
        [HEVIN]: { capabilities: ["remind"] },
        [PC]: { capabilities: [...ALL_CAPABILITIES] },
      },
      channels: {
        "special-channel": { capabilities: ["remind", "agent"] },
      },
    },
  };

  test("no policy defaults to legacy capabilities and keeps tweet-unfurl opt-in", () => {
    const caps = capabilitiesFor({ owner: "o", channels: [] }, PC, "any");
    expect([...caps].sort()).toEqual(["agent", "approvals", "commands", "remind"]);
    expect(caps.has("tweet-unfurl")).toBe(false);
    expect(ALL_CAPABILITIES.includes("tweet-unfurl")).toBe(true);
  });

  test("group-chat is opt-in, excluded from legacy defaults, and wins precedence over chat", () => {
    expect(ALL_CAPABILITIES.includes("group-chat")).toBe(true);
    const legacy = capabilitiesFor({ owner: "o", channels: [] }, PC, "any");
    expect(legacy.has("chat")).toBe(false);
    expect(legacy.has("group-chat")).toBe(false);
    const access = {
      policies: {
        channels: {
          group: { capabilities: ["group-chat"] },
          both: { capabilities: ["chat", "group-chat"] },
          priv: { capabilities: ["chat"] },
        },
      },
    };
    expect([...capabilitiesFor(access, "g", "group")]).toEqual(["group-chat"]);
    expect([...capabilitiesFor(access, "g", "both")].sort()).toEqual(["chat", "group-chat"]);
    expect(chatMode(capabilitiesFor(access, "g", "both"))).toBe("group");
    expect(chatMode(capabilitiesFor(access, "g", "priv"))).toBe("private");
    expect(chatMode(legacy)).toBeNull();
    expect(hasGroupChatConflict(access)).toBe(true);
    expect(hasGroupChatConflict({ policies: { channels: { priv: { capabilities: ["chat"] } } } })).toBe(false);
  });

  test("leo personality resolves, switches, validates, and resets", () => {
    const s = resolveChat({ c1: { personality: "leo" } }, {}, "c1");
    expect(s.personality).toBe("leo");
    expect(resolveChat({ c1: { personality: "bogus" } }, {}, "c1").personality).toBe("jarvis");
    const cur = defaultState();
    const leo = applyCommand(cur, "p", ["leo"]);
    expect(leo.state.personality).toBe("leo");
    expect(leo.reply).toContain("leo");
    const unavailable = applyCommand(cur, "personality", ["leo"], { personaAvailable: { leo: false } });
    expect(unavailable.state).toEqual(cur);
    expect(unavailable.reply).toContain('personality "leo" unavailable');
    expect(applyCommand(cur, "personality", ["me"], { personaAvailable: { leo: false } }).state.personality).toBe("me");
    expect(applyCommand({ ...cur, personality: "leo" as const }, "default", []).state.personality).toBe("jarvis");
    expect(applyCommand(cur, "personality", ["other"]).reply).toContain("jarvis, me, leo");
  });

  test("outboundPayload attaches files", () => {
    expect(outboundPayload("hi", { files: ["/a.gif"] })).toEqual({ content: "hi", files: ["/a.gif"] });
    expect(outboundPayload("hi", { replyTo: "m1", files: ["/a.gif"] })).toEqual({
      content: "hi",
      reply: { messageReference: "m1", failIfNotExists: false },
      allowedMentions: { repliedUser: false },
      files: ["/a.gif"],
    });
    expect(outboundPayload("hi", { files: [] })).toBe("hi");
  });

  test("sendOutbound payload keeps private reply mention behavior and passes group allowlists", () => {
    expect(outboundPayload("plain")).toBe("plain");
    expect(outboundPayload("hi", { replyTo: "m1" })).toEqual({
      content: "hi",
      reply: { messageReference: "m1", failIfNotExists: false },
      allowedMentions: { repliedUser: false },
    });
    const allowed = { parse: [], repliedUser: false, users: ["1", "2"] };
    expect(outboundPayload("group", { replyTo: "m2", allowedMentions: allowed })).toEqual({
      content: "group",
      reply: { messageReference: "m2", failIfNotExists: false },
      allowedMentions: allowed,
    });
  });

  test("tweet-unfurl is granted only when a policy explicitly lists it", () => {
    const access = {
      policies: {
        guilds: { g: { capabilities: ["remind"] } },
        channels: {
          c: { capabilities: ["tweet-unfurl"] },
          parent: { capabilities: ["agent", "tweet-unfurl"] },
        },
      },
    };
    expect([...capabilitiesFor(access, "g", "c")]).toEqual(["tweet-unfurl"]);
    expect([...capabilitiesFor(access, "g", "thread", "parent")].sort()).toEqual(["agent", "tweet-unfurl"]);
    expect([...capabilitiesFor(access, "g", "other")]).toEqual(["remind"]);
  });

  test("hevin guild resolves to reminders only", () => {
    const caps = capabilitiesFor(accessWithPolicy, HEVIN, "1582846931049128007");
    expect([...caps]).toEqual(["remind"]);
    expect(canRunCommand(caps, "remind")).toBe(true);
    expect(canRunCommand(caps, "r")).toBe(true);
    expect(canRunCommand(caps, "status")).toBe(false);
    expect(canRunCommand(caps, "harness")).toBe(false);
    expect(canRunCommand(caps, "approve")).toBe(false);
    expect(canRunCommand(caps, "deny")).toBe(false);
    expect(caps.has("agent")).toBe(false);
    expect(caps.has("approvals")).toBe(false);
  });

  test("PC guild resolves to full capabilities", () => {
    const caps = capabilitiesFor(accessWithPolicy, PC, "1582831690252812300");
    expect([...caps].sort()).toEqual([...ALL_CAPABILITIES].sort());
    expect(canRunCommand(caps, "remind")).toBe(true);
    expect(canRunCommand(caps, "status")).toBe(true);
    expect(canRunCommand(caps, "approve")).toBe(true);
    expect(caps.has("agent")).toBe(true);
  });

  test("channel policy overrides guild policy and thread inherits parent", () => {
    const caps = capabilitiesFor(accessWithPolicy, PC, "special-channel");
    expect([...caps].sort()).toEqual(["agent", "remind"]);
    const threadCaps = capabilitiesFor(accessWithPolicy, PC, "thread-id", "special-channel");
    expect([...threadCaps].sort()).toEqual(["agent", "remind"]);
  });

  test("explicit empty or unknown-only policy denies all capabilities", () => {
    const access = {
      policies: {
        guilds: {
          empty: { capabilities: [] },
          unknown: { capabilities: ["teleport"] },
        },
      },
    };
    expect([...capabilitiesFor(access, "empty", "c")]).toEqual([]);
    expect([...capabilitiesFor(access, "unknown", "c")]).toEqual([]);
    expect(canRunCommand(capabilitiesFor(access, "empty", "c"), "remind")).toBe(false);
  });

  test("unknown capability names are ignored while known ones remain", () => {
    const access = { policies: { guilds: { g: { capabilities: ["remind", "teleport"] } } } };
    expect([...capabilitiesFor(access, "g", "c")]).toEqual(["remind"]);
  });

  test("guild command registration filters commands by capabilities", () => {
    const commands = [
      { name: "harness", aliases: ["h"], description: "h" },
      { name: "status", aliases: ["s"], description: "s" },
      { name: "approve", aliases: ["a"], description: "a" },
      { name: "remind", aliases: ["r"], description: "r" },
    ];
    const hevin = commandsForCapabilities(commands, capabilitiesFor(accessWithPolicy, HEVIN, "c"));
    expect(hevin.map((c) => c.name)).toEqual(["remind"]);
    expect(hevin[0].aliases).toEqual(["r"]);
    const pc = commandsForCapabilities(commands, capabilitiesFor(accessWithPolicy, PC, "c"));
    expect(pc.map((c) => c.name)).toEqual(["harness", "status", "approve", "remind"]);
  });

  test("guild command registration includes channel policy overrides from that guild", () => {
    const access = {
      policies: {
        guilds: {
          [HEVIN]: { capabilities: ["remind"] },
          [PC]: { capabilities: ["remind"] },
        },
        channels: {
          "hevin-extra": { capabilities: ["remind", "commands"] },
          "pc-extra": { capabilities: ["agent"] },
        },
      },
    };
    const channelGuildIds = { "hevin-extra": HEVIN, "pc-extra": PC };
    const hevinCaps = guildCommandCapabilities(access, HEVIN, channelGuildIds);
    expect([...hevinCaps].sort()).toEqual(["commands", "remind"]);
    const pcCaps = guildCommandCapabilities(access, PC, channelGuildIds);
    expect([...pcCaps].sort()).toEqual(["agent", "remind"]);
    expect(canRunCommand(hevinCaps, "personality")).toBe(true);
    expect(canRunCommand(pcCaps, "personality")).toBe(false);
  });
});

describe("15. read-back, resume hint, model choices, check-in", () => {
  const state = {
    harness: "opencode",
    model: "opencode-go/deepseek-v4.1-flash",
    effort: "low",
    workdir: "/home/kevin/repo",
  };

  test("condenseInstruction keeps the first meaningful line and flattens whitespace", () => {
    expect(condenseInstruction("\n\n  fix   the   bug\nsecond line")).toBe("fix the bug");
    expect(condenseInstruction("   ")).toBe("");
    expect(condenseInstruction("x".repeat(300)).length).toBe(180);
  });

  test("splitUnderstanding separates the AI paraphrase from the reply body", () => {
    const split = splitUnderstanding("🪨 understood: fix the flaky test\n\nDone, test passes.\nMore detail.");
    expect(split.summary).toBe("🪨 understood: fix the flaky test");
    expect(split.body).toBe("Done, test passes.\nMore detail.");
    expect(splitUnderstanding("plain reply")).toEqual({ summary: null, body: "plain reply" });
    expect(splitUnderstanding("🪨 understood: only summary")).toEqual({
      summary: "🪨 understood: only summary",
      body: "",
    });
  });

  test("understandingFromOutputLine extracts only a leading opencode text understanding", () => {
    const event = (text: string) =>
      JSON.stringify({ type: "text", sessionID: "s", part: { type: "text", text } });
    expect(understandingFromOutputLine(event("🪨 understood: fix the flaky test\n\nDone."))).toBe(
      "🪨 understood: fix the flaky test",
    );
    expect(understandingFromOutputLine(event("plain body\n🪨 understood: late"))).toBeNull();
    expect(understandingFromOutputLine("not json")).toBeNull();
    expect(understandingFromOutputLine(JSON.stringify({ type: "step_start", sessionID: "s" }))).toBeNull();
  });

  test("resolveSessionKey continues referenced sessions and starts new task keys", () => {
    const aliases = { "bot-1": "msg:c:m1" };
    expect(
      resolveSessionKey(aliases, { id: "u2", channelId: "c", reference: { messageId: "bot-1" }, channel: { isThread: () => false } }),
    ).toBe("msg:c:m1");
    expect(
      resolveSessionKey(aliases, { id: "u2", channelId: "c", reference: { messageId: "unknown" }, channel: { isThread: () => false } }),
    ).toBe("msg:c:u2");
    expect(
      resolveSessionKey(aliases, { id: "u3", channelId: "c", reference: null, channel: { isThread: () => false } }),
    ).toBe("msg:c:u3");
    expect(
      resolveSessionKey(aliases, { id: "u4", channelId: "t1", reference: null, channel: { isThread: () => true } }),
    ).toBe("t1");
  });

  test("per-message session keys still use the channel binding defaults", () => {
    const channels = {
      c1: { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low", workdir: "/repo" },
    };
    const sessions = {"msg:c1:u1": { session_id: "ses_task" }};
    const st = resolveChat(sessions, channels, "msg:c1:u1", null, "c1");
    expect(st.workdir).toBe("/repo");
    expect(st.session_id).toBe("ses_task");
  });

  test("withUnderstandingPrefix prepends a one-line understanding instruction and keeps the task", () => {
    const wrapped = withUnderstandingPrefix("fix the flaky test\nbe careful");
    expect(wrapped).toContain("🪨 understood:");
    expect(wrapped).toContain("one-sentence paraphrase");
    expect(wrapped.endsWith("fix the flaky test\nbe careful")).toBe(true);
  });

  test("resumeCommand renders a copy-paste resume for each harness", () => {
    expect(resumeCommand("claude", "sess-1", state)).toBe(
      "cd /home/kevin/repo && claude --resume sess-1",
    );
    expect(resumeCommand("opencode", "ses_1", state)).toBe(
      "cd /home/kevin/repo && opencode -s ses_1",
    );
    expect(resumeCommand("codex", "job-1", state)).toBe("cd /home/kevin/repo && codex resume job-1");
  });

  test("1214-free resolves to the free flash model", () => {
    expect(resolveAlias("1214-free", H.aliases)).toBe("opencode/deepseek-v4.1-flash-free");
    expect(resolveAlias("1214", H.aliases)).toBe("opencode-go/deepseek-v4.1-flash");
  });

  test("modelChoices lists short aliases plus all Claude models, no raw OpenCode ids", () => {
    const choices = modelChoices(H, ["opencode-go/deepseek-v4.1-flash", "opencode/deepseek-v4.1-flash-free"]);
    expect(choices).toEqual(["1214", "1214-free", "glm", "sonnet", "opus", "haiku", "fable"]);
    expect(choices).not.toContain("opencode-go/deepseek-v4.1-flash");
    expect(choices).not.toContain("opencode/deepseek-v4.1-flash-free");
    expect(choices).not.toContain("zai-coding-plan/glm-5.4");
  });

  test("checkinText reports run state, queue and resume command", () => {
    const text = checkinText({ ...state, session_id: "ses_1" }, 2, 1);
    expect(text).toContain("opencode-go/deepseek-v4.1-flash#low");
    expect(text).toContain("2 waiting");
    expect(text).toContain("1 running");
    expect(text).toContain("opencode -s ses_1");
    expect(text).not.toContain("opencode run");
    expect(text).not.toContain("continue");
    const idle = checkinText({ ...state, session_id: null }, 0, 0);
    expect(idle).toContain("no session yet");
  });
});

test("personality versions come from explicit manual tags", () => {
  const root = mkdtempSync(join(tmpdir(), "jarvis-persona-versions-"));
  const repo = join(root, "repo");
  const git = (args: string[]) =>
    execFileSync("git", ["-C", repo, ...args], {
      encoding: "utf8",
      env: {
        ...process.env,
        GIT_AUTHOR_NAME: "Test",
        GIT_AUTHOR_EMAIL: "test@example.com",
        GIT_COMMITTER_NAME: "Test",
        GIT_COMMITTER_EMAIL: "test@example.com",
      },
    });
  try {
    mkdirSync(join(repo, "personas"), { recursive: true });
    execFileSync("git", ["init", "-q", repo]);
    writeFileSync(join(repo, "personas", "jarvis.md"), "jarvis one\n");
    writeFileSync(join(repo, "personas", "me.md"), "me one\n");
    git(["add", "."]);
    git(["commit", "-q", "-m", "initial"]);
    expect(personalityVersion("jarvis", repo)).toBeNull();
    expect(personalityVersion("me", repo)).toBeNull();
    expect(personalityVersion("leo", repo)).toBeNull();

    git(["tag", "personas/jarvis/v1.0.0"]);
    git(["tag", "personas/me/v1.0.0"]);
    expect(personalityVersion("jarvis", repo)).toBe("v1.0.0");
    expect(personalityVersion("me", repo)).toBe("v1.0.0");
    expect(personalityVersion("leo", repo)).toBeNull();

    writeFileSync(join(repo, "personas", "jarvis.md"), "jarvis two\n");
    git(["add", "personas/jarvis.md"]);
    git(["commit", "-q", "-m", "update jarvis"]);
    expect(personalityVersion("jarvis", repo)).toBe("v1.0.0");
    expect(personalityVersion("me", repo)).toBe("v1.0.0");
    expect(personalityVersion("leo", repo)).toBeNull();

    git(["tag", "personas/jarvis/v2.0.0"]);
    expect(personalityVersion("jarvis", repo)).toBe("v2.0.0");
    expect(personalityVersions(repo)).toEqual({ jarvis: "v2.0.0", me: "v1.0.0", leo: null });

    writeFileSync(join(repo, "personas", "leo.md"), "leo one\n");
    git(["add", "personas/leo.md"]);
    git(["commit", "-q", "-m", "add leo"]);
    expect(personalityVersion("leo", repo)).toBeNull();
    git(["tag", "personas/leo/v1.0.0"]);
    expect(personalityVersion("leo", repo)).toBe("v1.0.0");

    writeFileSync(join(repo, "personas", "me.md"), "me two\n");
    git(["add", "personas/me.md"]);
    git(["commit", "-q", "-m", "update me 1.1"]);
    git(["tag", "personas/me/v1.1.0"]);
    writeFileSync(join(repo, "personas", "me.md"), "me three\n");
    git(["add", "personas/me.md"]);
    git(["commit", "-q", "-m", "update me 1.10"]);
    git(["tag", "personas/me/v1.10.0"]);
    expect(personalityVersion("me", repo)).toBe("v1.10.0");

    expect(parsePersonalityVersion("v1.0.0")).toEqual([1, 0, 0]);
    expect(parsePersonalityVersion("v1.1.0")).toEqual([1, 1, 0]);
    expect(parsePersonalityVersion("v12.3.4")).toEqual([12, 3, 4]);
    expect(parsePersonalityVersion("v0.0.0")).toBeNull();
    expect(parsePersonalityVersion("v01.0.0")).toBeNull();
    expect(parsePersonalityVersion("v1.1")).toBeNull();
    expect(parsePersonalityVersion("latest")).toBeNull();

    expect(personalityVersionHistory("jarvis", repo)).toEqual(["v2.0.0", "v1.0.0"]);
    expect(personalityVersionHistory("me", repo)).toEqual(["v1.10.0", "v1.1.0", "v1.0.0"]);
    expect(personalityVersionAvailable("jarvis", "v1.0.0", repo)).toBe(true);
    expect(personalityVersionAvailable("jarvis", "v2.0.0", repo)).toBe(true);
    expect(personalityVersionAvailable("jarvis", "v3.0.0", repo)).toBe(false);
    expect(personalityVersionAvailable("jarvis", "bad", repo)).toBe(false);
    expect(personalityContentAtVersion("jarvis", "v1.0.0", repo)).toBe("jarvis one");
    expect(personalityContentAtVersion("jarvis", "v2.0.0", repo)).toBe("jarvis two");
    expect(personalityContentAtVersion("jarvis", "v3.0.0", repo)).toBeNull();
    expect(personalityContentAtVersion("me", "v1.1.0", repo)).toBe("me two");
    expect(personalityContentAtVersion("me", "v1.10.0", repo)).toBe("me three");
    expect(personalityVersionChoices("jarvis", "", repo)).toEqual([
      { name: "v2.0.0 (current)", value: "v2.0.0" },
      { name: "v1.0.0", value: "v1.0.0" },
    ]);
    expect(personalityVersionChoices("jarvis", "v1", repo)).toEqual([
      { name: "v1.0.0", value: "v1.0.0" },
    ]);
    expect(personalityVersionChoices("", "me", repo)).toEqual([
      { name: "me v1.10.0", value: "v1.10.0" },
      { name: "me v1.1.0", value: "v1.1.0" },
      { name: "me v1.0.0", value: "v1.0.0" },
    ]);
    expect(personalityVersionChoices("", "leo", repo)).toEqual([
      { name: "leo v1.0.0", value: "v1.0.0" },
    ]);
    expect(personalityVersionChoices("", "other", repo)).toEqual([]);
  } finally {
    rmSync(root, { recursive: true, force: true });
  }
  expect(personalityVersion("jarvis", join(root, "missing"))).toBeNull();
});

test("private personas resolve from the personalities checkout before config fallback", () => {
  const root = mkdtempSync(join(tmpdir(), "jarvis-personas-"));
  const repo = join(root, "repo");
  const config = join(root, "config");
  mkdirSync(join(repo, "personas"), { recursive: true });
  mkdirSync(config, { recursive: true });
  const old = {
    dir: process.env.JARVIS_PERSONALITIES_DIR,
    config: process.env.JARVIS_CONFIG_DIR,
    jarvis: process.env.JARVIS_PERSONA_FILE,
    me: process.env.JARVIS_ME_PERSONA_FILE,
    leo: process.env.JARVIS_LEO_PERSONA_FILE,
    assets: process.env.JARVIS_LEO_ASSET_DIR,
  };
  try {
    process.env.JARVIS_PERSONALITIES_DIR = repo;
    process.env.JARVIS_CONFIG_DIR = config;
    delete process.env.JARVIS_PERSONA_FILE;
    delete process.env.JARVIS_ME_PERSONA_FILE;
    delete process.env.JARVIS_LEO_PERSONA_FILE;
    delete process.env.JARVIS_LEO_ASSET_DIR;
    expect(jarvisPersonaPath()).toBe(join(config, "personality-jarvis.md"));
    expect(mePersonaPath()).toBe(join(config, "personality-me.md"));
    expect(leoPersonaPath()).toBe(join(config, "personality-leo.md"));
    expect(leoAssetDir()).toBe(join(config, "leo"));
    for (const name of ["jarvis", "me", "leo"]) {
      writeFileSync(join(repo, "personas", `${name}.md`), `${name} persona`);
    }
    expect(jarvisPersonaPath()).toBe(join(repo, "personas", "jarvis.md"));
    expect(mePersonaPath()).toBe(join(repo, "personas", "me.md"));
    expect(leoPersonaPath()).toBe(join(repo, "personas", "leo.md"));
    mkdirSync(join(repo, "assets", "leo"), { recursive: true });
    expect(leoAssetDir()).toBe(join(repo, "assets", "leo"));
  } finally {
    for (const [key, value, env] of [
      ["dir", old.dir, "JARVIS_PERSONALITIES_DIR"],
      ["config", old.config, "JARVIS_CONFIG_DIR"],
      ["jarvis", old.jarvis, "JARVIS_PERSONA_FILE"],
      ["me", old.me, "JARVIS_ME_PERSONA_FILE"],
      ["leo", old.leo, "JARVIS_LEO_PERSONA_FILE"],
      ["assets", old.assets, "JARVIS_LEO_ASSET_DIR"],
    ] as const) {
      if (value === undefined) delete process.env[env];
      else process.env[env] = value;
    }
    rmSync(root, { recursive: true, force: true });
  }
});

describe("bridge heartbeat", () => {
  test("writes pid, timestamp, gateway status, and ping", () => {
    const root = mkdtempSync(join(tmpdir(), "jarvis-heartbeat-"));
    try {
      const path = join(root, "nested", "bridge-heartbeat.json");
      writeBridgeHeartbeat(path, { ws: { status: 0, ping: 42 } }, { now: new Date("2026-12-21T17:00:00.000Z"), pid: 1234 });
      const raw = readFileSync(path, "utf8");
      expect(JSON.parse(raw)).toEqual({
        pid: 1234,
        updated_at: "2026-12-21T17:00:00.000Z",
        gateway_status: 0,
        ping_ms: 42,
      });
      expect(raw.endsWith("\n")).toBe(true);
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });

  test("reports unknown gateway state as null", () => {
    const root = mkdtempSync(join(tmpdir(), "jarvis-heartbeat-"));
    try {
      const path = join(root, "bridge-heartbeat.json");
      writeBridgeHeartbeat(path, {});
      const data = JSON.parse(readFileSync(path, "utf8"));
      expect(data.pid).toBe(process.pid);
      expect(data.gateway_status).toBeNull();
      expect(data.ping_ms).toBeNull();
      expect(typeof data.updated_at).toBe("string");
    } finally {
      rmSync(root, { recursive: true, force: true });
    }
  });

  test("stale window tolerates several missed beats", () => {
    expect(HEARTBEAT_STALE_MS).toBeGreaterThanOrEqual(HEARTBEAT_INTERVAL_MS * 3);
  });
});
