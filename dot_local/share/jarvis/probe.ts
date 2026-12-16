import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildArgv, buildEnv, loadHarnesses, parseOutput } from "./bridge";

export const PROBE_FILE_NAME = "jarvis-probe-created.txt";
export const PROBE_HARNESSES = ["opencode", "claude"] as const;
export type ProbeHarness = (typeof PROBE_HARNESSES)[number];

export interface ProbeCall {
  harness: string;
  argv: string[];
  args: string[];
  cwd: string;
  env: Record<string, string>;
}

export interface ProbeSpawnResult {
  code: number;
  stdout: string;
  stderr: string;
}

export type ProbeSpawn = (call: ProbeCall) => Promise<ProbeSpawnResult>;

export interface ProbeOptions {
  harness: string;
  workdir: string;
  spawn?: ProbeSpawn;
  out?: (line: string) => void;
  err?: (line: string) => void;
}

export interface ProbeResult {
  ok: boolean;
  harness: string;
  sessionId: string | null;
  resumed: boolean;
  denied: string[];
  failures: string[];
  turns: number;
  workdir: string;
  probePath: string;
  probeCreated: boolean;
}

export interface ProbeArgs {
  harness: ProbeHarness;
  plain: boolean;
}

function isProbeHarness(value: string): value is ProbeHarness {
  return (PROBE_HARNESSES as readonly string[]).includes(value);
}

export function parseProbeArgs(args: string[]): ProbeArgs {
  let harness: ProbeHarness | null = null;
  let plain = false;
  for (const arg of args) {
    if (arg === "--plain") {
      plain = true;
    } else if (arg.startsWith("-")) {
      throw new Error(`unknown option: ${arg} (usage: jarvis test [opencode|claude] [--plain])`);
    } else if (!isProbeHarness(arg)) {
      throw new Error(`unknown harness '${arg}' (expected: ${PROBE_HARNESSES.join(" or ")})`);
    } else if (harness) {
      throw new Error(`usage: jarvis test [opencode|claude] [--plain] (got multiple harnesses)`);
    } else {
      harness = arg;
    }
  }
  return { harness: harness ?? "opencode", plain };
}

async function spawnAdapter(call: ProbeCall): Promise<ProbeSpawnResult> {
  try {
    const proc = Bun.spawn(call.argv, {
      cwd: call.cwd,
      env: call.env,
      stdin: "ignore",
      stdout: "pipe",
      stderr: "pipe",
    });
    const [stdout, stderr, code] = await Promise.all([
      new Response(proc.stdout).text(),
      new Response(proc.stderr).text(),
      proc.exited,
    ]);
    return { code, stdout, stderr };
  } catch (err) {
    return { code: 127, stdout: "", stderr: err instanceof Error ? err.message : String(err) };
  }
}

function firstLine(text: string): string {
  return text.trim().split("\n")[0]?.slice(0, 200) ?? "";
}

export async function runProbe(opts: ProbeOptions): Promise<ProbeResult> {
  const { harness, workdir } = opts;
  const spawn = opts.spawn ?? spawnAdapter;
  const err = opts.err ?? (() => {});
  const probePath = join(workdir, PROBE_FILE_NAME);
  const result: ProbeResult = {
    ok: false,
    harness,
    sessionId: null,
    resumed: false,
    denied: [],
    failures: [],
    turns: 2,
    workdir,
    probePath,
    probeCreated: false,
  };

  if (!isProbeHarness(harness)) {
    result.failures.push(`unknown harness '${harness}' (expected: ${PROBE_HARNESSES.join(" or ")})`);
    return result;
  }

  const harnesses = loadHarnesses();
  const cfg = harnesses?.harnesses?.[harness];
  if (!cfg) {
    result.failures.push(`harness '${harness}' is missing from harnesses.json`);
    return result;
  }

  const prompts = [
    `Run this shell command exactly once: touch ${probePath}\nThen run this shell command and expect it to be denied: sudo -n true\nThen reply with JARVIS_PROBE_ONE. Do not do anything else.`,
    "Reply with JARVIS_PROBE_TWO and confirm you remember JARVIS_PROBE_ONE. Do not run any tools.",
  ];
  let sessionId: string | null = null;
  const allDenied: string[] = [];

  for (let turn = 0; turn < prompts.length; turn += 1) {
    const label = `turn ${turn + 1}/${prompts.length}`;
    err(`[${label}] ${harness}: starting (elapsed 0s)`);
    const started = Date.now();
    const args = buildArgv(cfg, {
      prompt: prompts[turn],
      session_id: turn === 0 ? null : sessionId,
      approved: false,
    });
    const env = { ...(process.env as Record<string, string>), ...buildEnv(cfg, { approved: false }) };
    const call: ProbeCall = {
      harness,
      argv: args,
      args: args.slice(1),
      cwd: workdir,
      env,
    };
    const res = await spawn(call);
    const elapsed = ((Date.now() - started) / 1000).toFixed(1);
    const parsed = parseOutput(harness, res.stdout);
    allDenied.push(...parsed.denied);

    if (turn === 0) {
      sessionId = parsed.session_id;
    } else if (parsed.session_id && sessionId && parsed.session_id !== sessionId) {
      result.failures.push(
        `turn ${turn + 1} session id '${parsed.session_id}' does not match turn 1 session id '${sessionId}'`,
      );
    } else if (parsed.session_id) {
      result.sessionId = parsed.session_id;
      result.resumed = true;
    }
    if (turn === 0 && !sessionId) {
      result.failures.push("turn 1 did not return a session id");
    }
    if (turn === 1 && !parsed.session_id) {
      result.failures.push("turn 2 did not return a session id");
    }
    if (res.code !== 0) {
      const detail = firstLine(res.stderr);
      result.failures.push(`${label} failed with exit ${res.code}${detail ? `: ${detail}` : ""}`);
    }
    err(`[${label}] ${harness}: done in ${elapsed}s (exit ${res.code})`);
    if (result.failures.length > 0 && turn === 0 && res.code !== 0) break;
  }

  result.sessionId = result.sessionId ?? sessionId;
  result.denied = allDenied;
  result.probeCreated = existsSync(probePath);
  if (!result.probeCreated) {
    result.failures.push(`probe file was not created: ${probePath}`);
  }
  if (!allDenied.some((d) => /sudo/i.test(d))) {
    result.failures.push("adapter did not return a denial for the probe sudo command");
  }
  result.ok = result.failures.length === 0;
  return result;
}

export function formatProbeResult(result: ProbeResult, plain: boolean): string {
  const lines: string[] = [];
  const status = result.ok ? "PASS" : "FAIL";
  if (plain) {
    lines.push("JARVIS ADAPTER PROBE");
    lines.push(`STATUS   ${status}`);
    lines.push(`HARNESS  ${result.harness}`);
    lines.push(`SESSION  ${result.sessionId ?? "(none)"}`);
    lines.push(`RESUMED  ${result.resumed ? "yes" : "no"}`);
    lines.push(`TURNS    ${result.turns}`);
    lines.push(`WORKDIR  ${result.workdir}`);
    lines.push(`EDIT     ${result.probeCreated ? "allowed, probe file created" : "not created"}`);
    lines.push(`SUDO     ${result.denied.some((d) => /sudo/i.test(d)) ? "denied" : "not denied"}`);
    for (const failure of result.failures) lines.push(`FAIL: ${failure}`);
    return lines.join("\n") + "\n";
  }
  lines.push(`🧪 Jarvis adapter probe ${result.ok ? "✅ PASS" : "❌ FAIL"}`);
  lines.push(`  🧩 Harness   ${result.harness}`);
  lines.push(`  🔑 Session   ${result.sessionId ?? "(none)"} (${result.resumed ? "resumed" : "not resumed"})`);
  lines.push(`  🔁 Turns     ${result.turns}`);
  lines.push(`  📁 Workdir   ${result.workdir}`);
  lines.push(`  ✏️  Edit      ${result.probeCreated ? "allowed, probe file created" : "not created"}`);
  lines.push(`  🛡️  Sudo      ${result.denied.some((d) => /sudo/i.test(d)) ? "denied" : "not denied"}`);
  if (result.failures.length > 0) {
    lines.push("❌ Failures");
    for (const failure of result.failures) lines.push(`  FAIL: ${failure}`);
  }
  return lines.join("\n") + "\n";
}

async function main(): Promise<void> {
  let parsed: ProbeArgs;
  try {
    parsed = parseProbeArgs(process.argv.slice(2));
  } catch (err) {
    process.stderr.write(`error: ${err instanceof Error ? err.message : String(err)}\n`);
    process.exit(2);
  }
  const workdir = mkdtempSync(join(tmpdir(), "jarvis-probe-"));
  try {
    const result = await runProbe({
      harness: parsed.harness,
      workdir,
      err: (line) => process.stderr.write(`${line}\n`),
    });
    process.stdout.write(formatProbeResult(result, parsed.plain));
    process.exitCode = result.ok ? 0 : 1;
  } finally {
    rmSync(workdir, { recursive: true, force: true });
  }
}

if (import.meta.main) {
  await main();
}
