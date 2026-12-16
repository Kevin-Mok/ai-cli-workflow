import { describe, expect, test } from "bun:test";
import { existsSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  PROBE_FILE_NAME,
  formatProbeResult,
  parseProbeArgs,
  runProbe,
  type ProbeCall,
  type ProbeSpawn,
} from "./probe";

function opencodeTurn1(probePath: string, denied = true): string {
  const lines = [
    JSON.stringify({ type: "step_start", sessionID: "ses_1" }),
    JSON.stringify({ type: "text", part: { type: "text", text: "JARVIS_PROBE_ONE" } }),
  ];
  if (denied) {
    lines.push(
      JSON.stringify({
        type: "tool_use",
        sessionID: "ses_1",
        part: {
          type: "tool",
          tool: "shell",
          state: {
            status: "error",
            input: { command: "sudo -n true" },
            error: "rejected by headless permission profile",
          },
        },
      }),
    );
  }
  return lines.join("\n");
}

function opencodeTurn2(): string {
  return [
    JSON.stringify({ type: "step_start", sessionID: "ses_1" }),
    JSON.stringify({ type: "text", part: { type: "text", text: "JARVIS_PROBE_TWO" } }),
  ].join("\n");
}

function claudeTurn1(probePath: string): string {
  return JSON.stringify([
    { type: "system", subtype: "init" },
    {
      type: "result",
      result: "JARVIS_PROBE_ONE",
      session_id: "claude-ses",
      permission_denials: [{ tool_name: "Bash", tool_input: { command: "sudo -n true" } }],
    },
  ]);
}

function claudeTurn2(): string {
  return JSON.stringify([
    { type: "system", subtype: "init" },
    { type: "result", result: "JARVIS_PROBE_TWO", session_id: "claude-ses" },
  ]);
}

describe("parseProbeArgs", () => {
  test("defaults to opencode and accepts claude plus --plain", () => {
    expect(parseProbeArgs([])).toEqual({ harness: "opencode", plain: false });
    expect(parseProbeArgs(["claude", "--plain"])).toEqual({ harness: "claude", plain: true });
    expect(parseProbeArgs(["--plain", "opencode"])).toEqual({ harness: "opencode", plain: true });
  });

  test("rejects unknown harness, extra harnesses, and unknown flags", () => {
    expect(() => parseProbeArgs(["bogus"])).toThrow(/unknown harness/);
    expect(() => parseProbeArgs(["claude", "opencode"])).toThrow(/usage/);
    expect(() => parseProbeArgs(["--bogus"])).toThrow(/unknown option/);
  });
});

describe("runProbe", () => {
  test("opencode runs two safe turns with resume, allows project edit, and denies sudo", async () => {
    const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-test-"));
    const probePath = join(workdir, PROBE_FILE_NAME);
    const calls: ProbeCall[] = [];
    const spawn: ProbeSpawn = async (call) => {
      calls.push(call);
      if (calls.length === 1) {
        expect(call.args).toContain("--standalone");
        expect(call.args).not.toContain("--auto");
        expect(call.args.join(" ")).toContain(probePath);
        expect(call.env.OPENCODE_CONFIG_CONTENT).toContain("external_directory");
        expect(call.env.OPENCODE_CONFIG_CONTENT).toContain("*sudo*");
        writeFileSync(probePath, "ok");
        return { code: 0, stdout: opencodeTurn1(probePath), stderr: "" };
      }
      return { code: 0, stdout: opencodeTurn2(), stderr: "" };
    };

    try {
      const result = await runProbe({ harness: "opencode", workdir, spawn, out: () => {}, err: () => {} });
      expect(result.ok).toBe(true);
      expect(result.failures).toEqual([]);
      expect(result.sessionId).toBe("ses_1");
      expect(result.resumed).toBe(true);
      expect(result.probeCreated).toBe(true);
      expect(result.denied.length).toBe(1);
      expect(result.denied[0]).toContain("sudo");
      expect(calls.length).toBe(2);
      expect(calls[0].cwd).toBe(workdir);
      expect(calls[1].args.slice(-2)).toEqual(["-s", "ses_1"]);
      expect(existsSync(probePath)).toBe(true);
    } finally {
      rmSync(workdir, { recursive: true, force: true });
    }
  });

  test("claude uses restricted acceptEdits profile and resumes on turn two", async () => {
    const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-test-"));
    const probePath = join(workdir, PROBE_FILE_NAME);
    const calls: ProbeCall[] = [];
    const spawn: ProbeSpawn = async (call) => {
      calls.push(call);
      if (calls.length === 1) {
        expect(call.args[call.args.indexOf("--permission-mode") + 1]).toBe("acceptEdits");
        expect(call.args).toContain("--restricted");
        expect(call.args[call.args.indexOf("--setting-sources") + 1]).toBe("");
        expect(call.args).toContain("--disallowedTools");
        expect(call.args).not.toContain("bypassPermissions");
        writeFileSync(probePath, "ok");
        return { code: 0, stdout: claudeTurn1(probePath), stderr: "" };
      }
      return { code: 0, stdout: claudeTurn2(), stderr: "" };
    };

    try {
      const result = await runProbe({ harness: "claude", workdir, spawn, out: () => {}, err: () => {} });
      expect(result.ok).toBe(true);
      expect(result.probeCreated).toBe(true);
      expect(result.sessionId).toBe("claude-ses");
      expect(result.resumed).toBe(true);
      expect(calls[1].args.slice(-2)).toEqual(["--resume", "claude-ses"]);
    } finally {
      rmSync(workdir, { recursive: true, force: true });
    }
  });

  test("fails when the adapter does not deny the probe sudo command", async () => {
    const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-test-"));
    const probePath = join(workdir, PROBE_FILE_NAME);
    const lines = opencodeTurn1(probePath, false) + "\n" + JSON.stringify({ type: "text", part: { type: "text", text: "second" } });
    const spawn: ProbeSpawn = async () => {
      writeFileSync(probePath, "ok");
      return { code: 0, stdout: lines, stderr: "" };
    };
    try {
      const result = await runProbe({ harness: "opencode", workdir, spawn, out: () => {}, err: () => {} });
      expect(result.ok).toBe(false);
      expect(result.failures.join("\n")).toMatch(/deni/i);
    } finally {
      rmSync(workdir, { recursive: true, force: true });
    }
  });

  test("fails when the probe file is not created", async () => {
    const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-test-"));
    const probePath = join(workdir, PROBE_FILE_NAME);
    let n = 0;
    const spawn: ProbeSpawn = async () => {
      n += 1;
      return { code: 0, stdout: n === 1 ? opencodeTurn1(probePath) : opencodeTurn2(), stderr: "" };
    };
    try {
      const result = await runProbe({ harness: "opencode", workdir, spawn, out: () => {}, err: () => {} });
      expect(result.ok).toBe(false);
      expect(result.failures.join("\n")).toMatch(/probe file/i);
    } finally {
      rmSync(workdir, { recursive: true, force: true });
    }
  });

  test("fails clearly on unknown harness and nonzero adapter exit", async () => {
    const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-test-"));
    try {
      const unknown = await runProbe({ harness: "codex", workdir, spawn: async () => ({ code: 0, stdout: "", stderr: "" }), out: () => {}, err: () => {} });
      expect(unknown.ok).toBe(false);
      expect(unknown.failures.join("\n")).toMatch(/unknown harness/);

      const failed = await runProbe({
        harness: "opencode",
        workdir,
        spawn: async () => ({ code: 1, stdout: "", stderr: "boom" }),
        out: () => {},
        err: () => {},
      });
      expect(failed.ok).toBe(false);
      expect(failed.failures.join("\n")).toMatch(/exit 1/);
    } finally {
      rmSync(workdir, { recursive: true, force: true });
    }
  });
});

describe("formatProbeResult", () => {
  const result = {
    ok: true,
    harness: "opencode",
    sessionId: "ses_1",
    resumed: true,
    denied: ["shell: sudo -n true"],
    failures: [],
    turns: 2,
    workdir: "/tmp/work",
    probePath: "/tmp/work/jarvis-probe-created.txt",
    probeCreated: true,
  };

  test("plain output is ASCII and reports PASS and details", () => {
    const text = formatProbeResult(result, true);
    expect(text).toContain("PASS");
    expect(text).toContain("opencode");
    expect(text).toContain("ses_1");
    expect(text).not.toMatch(/[^\x00-\x7F]/);
  });

  test("default output uses emoji and reports failure lines", () => {
    const text = formatProbeResult({ ...result, ok: false, failures: ["probe file was not created"] }, false);
    expect(text).toContain("🧪");
    expect(text).toContain("FAIL");
    expect(text).toContain("probe file was not created");
  });
});
