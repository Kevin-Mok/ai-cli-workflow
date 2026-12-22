import { Client, GatewayIntentBits, Partials, REST } from "discord.js";
import { spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import {
  createReminder,
  dueReminders,
  loadReminders,
  parseReminderInput,
  reminderConfirmation,
  type ReminderStore,
} from "./reminders";
import {
  createFxTwitterClient,
  createTranslator,
  createTweetUnfurler,
  discordUploadLimitBytes,
} from "./tweet-unfurl";
import { PERSONALITIES, createChat, isPersonality, type LeoAssets, type Personality } from "./chat";
import { loadUsers } from "./users";
import { CapService } from "./cap";
import { fetchWeather, formatWeatherReport } from "./weather";

// ---------- paths / config ----------

export const SCRIPT_DIR = import.meta.dir;

export function configDir(): string {
  return process.env.JARVIS_CONFIG_DIR ?? join(homedir(), ".config", "jarvis");
}

export function personalitiesDir(): string {
  return process.env.JARVIS_PERSONALITIES_DIR ?? join(homedir(), "coding", "jarvis-personalities");
}

function privatePersonaPath(name: Personality, explicit: string | undefined): string {
  if (explicit !== undefined) return explicit;
  const external = join(personalitiesDir(), "personas", `${name}.md`);
  if (existsSync(external)) return external;
  return join(configDir(), `personality-${name}.md`);
}

export function jarvisPersonaPath(): string {
  return privatePersonaPath("jarvis", process.env.JARVIS_PERSONA_FILE);
}

export function mePersonaPath(): string {
  return privatePersonaPath("me", process.env.JARVIS_ME_PERSONA_FILE);
}

export function leoPersonaPath(): string {
  return privatePersonaPath("leo", process.env.JARVIS_LEO_PERSONA_FILE);
}

export function leoAssetDir(): string {
  if (process.env.JARVIS_LEO_ASSET_DIR !== undefined) return process.env.JARVIS_LEO_ASSET_DIR;
  const external = join(personalitiesDir(), "assets", "leo");
  return existsSync(external) ? external : join(configDir(), "leo");
}

export type PersonalityVersionParts = [number, number, number];

const PERSONALITY_VERSION_RE = /^v([1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/;
const PERSONALITY_VERSION_TAG_PREFIX = "personas";

export function parsePersonalityVersion(version: string): PersonalityVersionParts | null {
  const match = PERSONALITY_VERSION_RE.exec(String(version ?? "").trim());
  if (!match) return null;
  const parts: PersonalityVersionParts = [
    Number.parseInt(match[1], 10),
    Number.parseInt(match[2], 10),
    Number.parseInt(match[3], 10),
  ];
  return parts.every(Number.isFinite) ? parts : null;
}

function comparePersonalityVersions(a: PersonalityVersionParts, b: PersonalityVersionParts): number {
  for (let i = 0; i < 3; i++) {
    if (a[i] !== b[i]) return a[i] - b[i];
  }
  return 0;
}

type PersonalityVersionTag = { version: string; tag: string; parts: PersonalityVersionParts };

function personalityVersionTags(name: Personality, repoDir: string): PersonalityVersionTag[] {
  const res = spawnSync("git", ["-C", repoDir, "tag", "--list"], { encoding: "utf8" });
  if (res.status !== 0) return [];
  const prefix = `${PERSONALITY_VERSION_TAG_PREFIX}/${name}/`;
  const tags: PersonalityVersionTag[] = [];
  for (const line of (res.stdout ?? "").split(/\r?\n/)) {
    const tag = line.trim();
    if (!tag.startsWith(prefix)) continue;
    const version = tag.slice(prefix.length);
    const parts = parsePersonalityVersion(version);
    if (!parts) continue;
    tags.push({ version, tag, parts });
  }
  return tags.sort((a, b) => comparePersonalityVersions(b.parts, a.parts));
}

export function personalityVersion(name: Personality, repoDir: string = personalitiesDir()): string | null {
  return personalityVersionTags(name, repoDir)[0]?.version ?? null;
}

export function personalityVersions(repoDir: string = personalitiesDir()): Record<Personality, string | null> {
  const out = {} as Record<Personality, string | null>;
  for (const name of PERSONALITIES) out[name] = personalityVersion(name, repoDir);
  return out;
}

export function personalityVersionHistory(
  name: Personality,
  repoDir: string = personalitiesDir(),
): string[] {
  return personalityVersionTags(name, repoDir).map((tag) => tag.version);
}

export function personalityVersionAvailable(
  name: Personality,
  version: string,
  repoDir: string = personalitiesDir(),
): boolean {
  const cleaned = String(version ?? "").trim();
  if (parsePersonalityVersion(cleaned) === null) return false;
  return personalityVersionTags(name, repoDir).some((tag) => tag.version === cleaned)
    && personalityContentAtVersion(name, cleaned, repoDir) !== null;
}

export function personalityContentAtVersion(
  name: Personality,
  version: string,
  repoDir: string = personalitiesDir(),
): string | null {
  const cleaned = String(version ?? "").trim();
  if (parsePersonalityVersion(cleaned) === null) return null;
  const tag = personalityVersionTags(name, repoDir).find((candidate) => candidate.version === cleaned);
  if (!tag) return null;
  const res = spawnSync(
    "git",
    ["-C", repoDir, "show", `${tag.tag}:personas/${name}.md`],
    { encoding: "utf8", maxBuffer: 4 * 1024 * 1024 },
  );
  if (res.status !== 0) return null;
  const content = (res.stdout ?? "").trim();
  return content ? content : null;
}

export function personalityVersionChoices(
  name: string,
  focused: string,
  repoDir: string = personalitiesDir(),
): Array<{ name: string; value: string }> {
  const selected = isPersonality(name) ? name : "";
  const names = selected ? [selected] : [...PERSONALITIES];
  const needle = focused.trim().toLowerCase();
  const choices: Array<{ name: string; value: string }> = [];
  for (const persona of names) {
    const versions = personalityVersionHistory(persona, repoDir);
    for (const [index, version] of versions.entries()) {
      const label = selected
        ? index === 0 ? `${version} (current)` : version
        : `${persona} ${version}`;
      if (
        needle &&
        !label.toLowerCase().includes(needle) &&
        !version.toLowerCase().includes(needle)
      ) continue;
      choices.push({ name: label, value: version });
    }
  }
  return choices;
}

export function stateDir(): string {
  return process.env.JARVIS_STATE_DIR ?? join(homedir(), ".local", "state", "jarvis");
}

export function defaultWorkdir(): string {
  return join(stateDir(), "home");
}

export function loadJson<T = any>(path: string, fallback: T): T {
  try {
    return JSON.parse(readFileSync(path, "utf8")) as T;
  } catch {
    return fallback;
  }
}

export function writeJson0600(path: string, data: unknown): void {
  mkdirSync(join(path, ".."), { recursive: true });
  const tmp = `${path}.tmp.${process.pid}.${randomBytes(4).toString("hex")}`;
  writeFileSync(tmp, JSON.stringify(data, null, 2) + "\n", { mode: 0o600 });
  renameSync(tmp, path);
}

// Watchdog contract: the bridge refreshing this file proves the event loop is
// alive. `jarvis watchdog` restarts the unit when the file goes stale.
export const HEARTBEAT_INTERVAL_MS = 30_000;
export const HEARTBEAT_STALE_MS = 150_000;

export type HeartbeatClient = { ws?: { status?: unknown; ping?: unknown } | null } | null | undefined;

export function heartbeatPath(): string {
  return join(stateDir(), "bridge-heartbeat.json");
}

export function writeBridgeHeartbeat(
  path: string,
  client: HeartbeatClient,
  opts: { now?: Date; pid?: number } = {},
): void {
  const now = opts.now ?? new Date();
  const pid = opts.pid ?? process.pid;
  const ws = client?.ws;
  const status = typeof ws?.status === "number" && Number.isFinite(ws.status) ? ws.status : null;
  const ping = typeof ws?.ping === "number" && Number.isFinite(ws.ping) ? ws.ping : null;
  writeJson0600(path, {
    pid,
    updated_at: now.toISOString(),
    gateway_status: status,
    ping_ms: ping,
  });
}

let cachedHarnesses: any | null = null;
export function loadHarnesses(): any {
  if (!cachedHarnesses) cachedHarnesses = loadJson(join(SCRIPT_DIR, "harnesses.json"), {});
  return cachedHarnesses;
}

let cachedAliases: Record<string, string> | null = null;
export function commandAliases(): Record<string, string> {
  if (!cachedAliases) {
    const cmds = loadJson<any>(join(SCRIPT_DIR, "commands.json"), { commands: [] });
    const map: Record<string, string> = {};
    for (const c of cmds.commands ?? []) {
      map[c.name] = c.name;
      for (const a of c.aliases ?? []) map[a] = c.name;
    }
    cachedAliases = map;
  }
  return cachedAliases;
}

export function isOwner(userId: string | null | undefined, owner: string | null | undefined): boolean {
  return !!owner && userId === owner;
}

export function stripOptionalAddress(content: string): string {
  const trimmed = content.trim();
  const match = /^jarvis(?:\s*[:,]\s*|\s+)([\s\S]+)$/i.exec(trimmed);
  return match ? match[1].trim() : trimmed;
}

export function requireOwner(access: any): string {
  const owner = typeof access?.owner === "string" ? access.owner.trim() : "";
  if (!owner) throw new Error("access.json is missing owner");
  return owner;
}

export const ALL_CAPABILITIES = [
  "remind",
  "commands",
  "agent",
  "approvals",
  "tweet-unfurl",
  "chat",
  "group-chat",
  "twitter-cap",
] as const;
export const AUTO_APPROVE_TURNS = true;
export type Capability = (typeof ALL_CAPABILITIES)[number];
const OPT_IN_CAPABILITIES = new Set<Capability>([
  "tweet-unfurl",
  "chat",
  "group-chat",
  "twitter-cap",
]);

function policyCapabilities(entry: unknown): Set<Capability> {
  const caps = new Set<Capability>();
  if (!entry || typeof entry !== "object") return caps;
  const list = (entry as any).capabilities;
  if (!Array.isArray(list)) return caps;
  for (const value of list) {
    if (typeof value === "string" && (ALL_CAPABILITIES as readonly string[]).includes(value)) {
      caps.add(value as Capability);
    }
  }
  return caps;
}

export function capabilitiesFor(
  access: any,
  guildId: string | null | undefined,
  channelId?: string | null,
  parentId?: string | null,
): Set<Capability> {
  const policies = access?.policies;
  const channelPolicies = policies?.channels;
  let entry: unknown;
  let configured = false;
  if (channelId && channelPolicies && Object.prototype.hasOwnProperty.call(channelPolicies, channelId)) {
    entry = channelPolicies[channelId];
    configured = true;
  } else if (parentId && channelPolicies && Object.prototype.hasOwnProperty.call(channelPolicies, parentId)) {
    entry = channelPolicies[parentId];
    configured = true;
  } else if (guildId && policies?.guilds && Object.prototype.hasOwnProperty.call(policies.guilds, guildId)) {
    entry = policies.guilds[guildId];
    configured = true;
  }
  if (!configured) {
    return new Set<Capability>(ALL_CAPABILITIES.filter((cap) => !OPT_IN_CAPABILITIES.has(cap)));
  }
  return policyCapabilities(entry);
}

export function chatMode(capabilities: Set<Capability>): "group" | "private" | null {
  if (capabilities.has("group-chat")) return "group";
  if (capabilities.has("chat")) return "private";
  return null;
}

export function hasGroupChatConflict(access: any): boolean {
  for (const section of [access?.policies?.channels, access?.policies?.guilds]) {
    if (!section || typeof section !== "object") continue;
    for (const entry of Object.values(section)) {
      const list = (entry as any)?.capabilities;
      if (!Array.isArray(list)) continue;
      if (list.includes("chat") && list.includes("group-chat")) return true;
    }
  }
  return false;
}

export function canRunCommand(capabilities: Set<Capability>, commandName: string): boolean {
  const canonical = commandAliases()[commandName] ?? commandName;
  if (canonical === "remind") return capabilities.has("remind");
  if (canonical === "approve" || canonical === "deny") return capabilities.has("approvals");
  if (canonical.startsWith("tweet_")) return capabilities.has("twitter-cap");
  return capabilities.has("commands");
}

export function commandsForCapabilities(commands: any[], capabilities: Set<Capability>): any[] {
  return commands.filter((cmd) => canRunCommand(capabilities, String(cmd?.name ?? "")));
}

export function guildCommandCapabilities(
  access: any,
  guildId: string,
  channelGuildIds: Record<string, string> = {},
): Set<Capability> {
  const guildPolicies = access?.policies?.guilds;
  const ownGuild = guildPolicies && typeof guildPolicies === "object" && Object.prototype.hasOwnProperty.call(guildPolicies, guildId)
    ? guildPolicies[guildId]
    : undefined;
  const caps = policyCapabilities(ownGuild);
  const channelPolicies = access?.policies?.channels;
  if (channelPolicies && typeof channelPolicies === "object") {
    for (const [channelId, entry] of Object.entries(channelPolicies)) {
      if (channelGuildIds[channelId] !== guildId) continue;
      for (const cap of policyCapabilities(entry)) caps.add(cap);
    }
  }
  return caps;
}

export function expandHome(p: string): string {
  if (p === "~") return homedir();
  if (p.startsWith("~/")) return join(homedir(), p.slice(2));
  return p;
}

// ---------- 1. buildArgv ----------

export function buildArgv(
  harnessCfg: any,
  opts: { prompt: string; session_id?: string | null; model?: string; effort?: string; approved?: boolean },
  aliases: Record<string, string> = loadHarnesses().aliases ?? {},
): string[] {
  const model = resolveAlias(opts.model ?? harnessCfg?.defaults?.model ?? "", aliases);
  const effort = opts.effort ?? harnessCfg?.defaults?.effort ?? "";
  const vars: Record<string, string> = {
    prompt: opts.prompt.startsWith("-") ? " " + opts.prompt : opts.prompt,
    session: opts.session_id ?? "",
    model,
    effort,
  };
  const sub = (s: string) => s.replace(/\{(prompt|session|model|effort)\}/g, (_, k) => vars[k] ?? "");
  const argv = (harnessCfg?.argv ?? []).map(sub);
  const profileArgv = opts.approved ? harnessCfg?.approved_argv : harnessCfg?.safe_argv;
  for (const part of profileArgv ?? []) argv.push(sub(part));
  if (opts.session_id) {
    for (const part of harnessCfg?.session_argv ?? []) argv.push(sub(part));
  }
  return argv;
}

export function buildEnv(harnessCfg: any, opts: { approved?: boolean } = {}): Record<string, string> {
  const env = opts.approved
    ? (harnessCfg?.approved_env ?? harnessCfg?.safe_env)
    : harnessCfg?.safe_env;
  return { ...(env ?? {}) };
}

export function resolveAlias(model: string, aliases: Record<string, string> = loadHarnesses().aliases ?? {}): string {
  return aliases[model] ?? model;
}

export function condenseInstruction(prompt: string, max = 180): string {
  const first = prompt
    .split(/\r?\n/)
    .map((line) => line.trim())
    .find((line) => line.length > 0) ?? "";
  const flat = first.replace(/\s+/g, " ");
  return flat.length > max ? flat.slice(0, max - 1).trimEnd() + "…" : flat;
}

export function splitUnderstanding(text: string): { summary: string | null; body: string } {
  const match = /^\s*🪨\s*understood:\s*([^\n]*)(?:\n|$)/i.exec(text);
  if (!match) return { summary: null, body: text.trim() };
  const summary = `🪨 understood: ${match[1].trim()}`;
  const body = text.slice(match[0].length).replace(/^\s*\n/, "").trim();
  return { summary, body };
}

export function understandingFromOutputLine(line: string): string | null {
  let ev: any;
  try {
    ev = JSON.parse(line);
  } catch {
    return null;
  }
  if (!ev || typeof ev !== "object") return null;
  let text: string | null = null;
  if (ev.part && ev.part.type === "text" && typeof ev.part.text === "string") text = ev.part.text;
  else if (typeof ev.text === "string") text = ev.text;
  if (!text) return null;
  const match = /^\s*🪨\s*understood:\s*([^\n]*)(?:\n|$)/i.exec(text);
  if (!match) return null;
  return `🪨 understood: ${match[1].trim()}`;
}

export function resolveSessionKey(
  aliases: Record<string, string>,
  msg: { id?: string | null; channelId: string; reference?: { messageId?: string | null } | null; channel?: any },
): string {
  const refId = msg.reference?.messageId;
  if (refId && aliases[refId]) return aliases[refId];
  if (msg.channel?.isThread?.()) return msg.channelId;
  return `msg:${msg.channelId}:${msg.id ?? randomBytes(6).toString("hex")}`;
}

export function withUnderstandingPrefix(prompt: string): string {
  return [
    "Before starting, write one line in this exact format that paraphrases the task in one sentence:",
    "🪨 understood: <one-sentence paraphrase of what I am asking>",
    "Then a blank line, then do the task. Do not skip that line.",
    "",
    "User task:",
    prompt,
  ].join("\n");
}

export function resumeCommand(
  harness: string,
  sessionId: string,
  opts: { workdir: string; model: string; effort: string },
): string {
  const cd = `cd ${opts.workdir}`;
  if (harness === "claude") return `${cd} && claude --resume ${sessionId}`;
  if (harness === "opencode") {
    return `${cd} && opencode -s ${sessionId}`;
  }
  return `${cd} && ${harness} resume ${sessionId}`;
}

export function checkinText(
  state: { harness: string; model: string; effort: string; workdir: string; session_id: string | null },
  waiting: number,
  running: number,
): string {
  const resume = state.session_id
    ? resumeCommand(state.harness, state.session_id, state)
    : "no session yet";
  return [
    `🫡 online. ${state.harness} ${state.model}#${state.effort} in ${state.workdir}`,
    `⏳ ${waiting} waiting, ${running} running`,
    `↩ ${resume}`,
  ].join("\n");
}

// ---------- 2. parseOutput ----------

function describeDenied(tool: unknown, input: any): string {
  const name = String(tool ?? "tool");
  let detail = "";
  if (input && typeof input === "object") {
    if (input.command != null) detail = String(input.command);
    else if (input.file_path != null) detail = String(input.file_path);
    else if (input.filePath != null) detail = String(input.filePath);
    else detail = JSON.stringify(input);
  } else if (input != null) {
    detail = String(input);
  }
  return `${name}: ${detail}`;
}

export function parseOutput(
  harnessName: string,
  stdout: string,
): { text: string; session_id: string | null; denied: string[] } {
  if (harnessName === "claude") {
    try {
      const json = JSON.parse(stdout.trim());
      // Verbose configs make claude print every event as an array; the answer is the "result" one.
      const obj = Array.isArray(json) ? json.findLast((e: any) => e?.type === "result") : json;
      const denied: string[] = [];
      for (const d of Array.isArray(obj?.permission_denials) ? obj.permission_denials : []) {
        denied.push(describeDenied(d?.tool_name, d?.tool_input));
      }
      return {
        text: typeof obj?.result === "string" ? obj.result : "",
        session_id: typeof obj?.session_id === "string" ? obj.session_id : null,
        denied,
      };
    } catch {
      return { text: "", session_id: null, denied: [] };
    }
  }
  // opencode (and any JSON-lines harness): tolerate unknown shapes, ignore non-JSON.
  let session_id: string | null = null;
  const texts: string[] = [];
  const denied: string[] = [];
  for (const raw of stdout.split("\n")) {
    const line = raw.trim();
    if (!line) continue;
    let ev: any;
    try {
      ev = JSON.parse(line);
    } catch {
      continue;
    }
    if (!ev || typeof ev !== "object") continue;
    if (session_id === null) {
      if (typeof ev.sessionID === "string") session_id = ev.sessionID;
      else if (typeof ev.part?.sessionID === "string") session_id = ev.part.sessionID;
    }
    if (ev.part && ev.part.type === "text" && typeof ev.part.text === "string") {
      texts.push(ev.part.text);
    } else if (typeof ev.text === "string") {
      texts.push(ev.text);
    }
    if (
      ev.type === "tool_use" &&
      ev.part?.type === "tool" &&
      ev.part.state?.status === "error" &&
      typeof ev.part.state.error === "string" &&
      /rejected/i.test(ev.part.state.error)
    ) {
      denied.push(describeDenied(ev.part.tool, ev.part.state.input));
    }
  }
  return { text: texts.join("\n\n"), session_id, denied };
}

// ---------- 3. resolveChat ----------

export interface ChatState {
  harness: string;
  model: string;
  effort: string;
  workdir: string;
  session_id: string | null;
  personality: Personality;
  personality_version?: string | null;
}

export interface PendingJob {
  id: string;
  chat_id: string;
  parent_id: string | null;
  prompt: string;
  created: number;
  session_key?: string;
  message_id?: string | null;
}

export function resolveChat(
  sessions: Record<string, any>,
  channels: Record<string, any>,
  chatId: string,
  parentId?: string | null,
  bindingChatId: string = chatId,
): ChatState {
  const h = loadHarnesses();
  const def = h.default ?? { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low" };
  const binding = channels?.[bindingChatId] ?? (parentId ? channels?.[parentId] : undefined) ?? {};
  const sess = sessions?.[chatId] ?? {};
  const merged = { ...def, ...binding, ...sess };
  const harnessDefaults = h.harnesses?.[merged.harness]?.defaults ?? {};
  const personalityVersion =
    typeof merged.personality_version === "string" &&
    parsePersonalityVersion(merged.personality_version) !== null
      ? merged.personality_version
      : null;
  return {
    harness: merged.harness ?? def.harness,
    model: merged.model ?? harnessDefaults.model ?? def.model,
    effort: merged.effort ?? harnessDefaults.effort ?? def.effort,
    workdir: expandHome(merged.workdir ?? defaultWorkdir()),
    session_id: sess.session_id ?? null,
    personality: isPersonality(merged.personality) ? merged.personality : "jarvis",
    ...(personalityVersion ? { personality_version: personalityVersion } : {}),
  };
}

export function workdirError(workdir: string): string | null {
  try {
    if (!statSync(workdir).isDirectory()) return `workdir is not a directory: ${workdir}`;
  } catch {
    return `workdir does not exist: ${workdir}`;
  }
  return null;
}

// ---------- 4. applyCommand ----------

export interface CommandOpts {
  harnesses?: any;
  aliases?: Record<string, string>;
  opencodeModels?: string[];
  personaAvailable?: Partial<Record<Personality, boolean>>;
  personalityVersions?: Partial<Record<Personality, string | null>>;
  personalityVersionCheck?: (name: Personality, version: string) => boolean;
  personalitiesDir?: string;
}

function argsToStrings(args: unknown): string[] {
  if (args == null) return [];
  if (typeof args === "string") return args.trim().split(/\s+/).filter(Boolean);
  if (Array.isArray(args)) return args.map((x) => String(x));
  return [String(args)];
}

function errorReply(state: ChatState, reply: string) {
  return { state, reply };
}

export function applyCommand(
  state: ChatState,
  name: string,
  args: unknown = [],
  opts: CommandOpts = {},
): { state: ChatState; reply: string } {
  const h = opts.harnesses ?? loadHarnesses();
  const aliases = opts.aliases ?? h.aliases ?? {};
  const canonical = commandAliases()[name] ?? name;
  const a = argsToStrings(args);
  const first = a[0] ?? "";
  const def = h.default ?? { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low" };
  const next: ChatState = { ...state };

  switch (canonical) {
    case "harness": {
      const harness = first.trim();
      const hc = h.harnesses?.[harness];
      if (!harness || !hc) {
        return errorReply(state, `unknown harness "${harness}". Available: ${Object.keys(h.harnesses ?? {}).join(", ")}`);
      }
      const defaults = harness === "opencode"
        ? { model: def.model, effort: def.effort }
        : { model: hc.defaults?.model ?? "haiku", effort: hc.defaults?.effort ?? "medium" };
      if (next.harness !== harness) next.session_id = null;
      next.harness = harness;
      next.model = defaults.model;
      next.effort = defaults.effort;
      return { state: next, reply: `harness set to ${next.harness} (${next.model} ${next.effort})` };
    }
    case "model": {
      const raw = first.trim();
      if (!raw) return errorReply(state, "usage: model <id-or-alias>");
      const resolved = resolveAlias(raw, aliases);
      // The model decides the harness: Claude models run on "claude", everything else on "opencode".
      const claudeModels: string[] = h.harnesses?.claude?.models ?? ["sonnet", "opus", "haiku", "fable"];
      const targetHarness = claudeModels.includes(resolved) ? "claude" : "opencode";
      const allowed = allowedModels(targetHarness, h, opts.opencodeModels);
      if (!allowed.includes(resolved)) {
        const all = [...new Set([...claudeModels, ...allowedModels("opencode", h, opts.opencodeModels)])];
        return errorReply(state, `unknown model "${raw}". Available: ${all.join(", ")}`);
      }
      if (targetHarness !== next.harness) {
        const hc = h.harnesses?.[targetHarness];
        next.harness = targetHarness;
        next.session_id = null;
        next.effort = targetHarness === "opencode" ? def.effort : hc?.defaults?.effort ?? "medium";
      }
      next.model = resolved;
      return { state: next, reply: `model set to ${next.model} (${next.harness})` };
    }
    case "effort": {
      const level = first.trim();
      if (!["low", "medium", "high"].includes(level)) {
        return errorReply(state, `unknown effort "${level}". Available: low, medium, high`);
      }
      next.effort = level;
      return { state: next, reply: `effort set to ${level}` };
    }
    case "default": {
      next.harness = def.harness;
      next.model = def.model;
      next.effort = def.effort;
      next.personality = "jarvis";
      next.personality_version = null;
      return { state: next, reply: `reset to default: ${def.harness} ${def.model} ${def.effort}, personality jarvis` };
    }
    case "personality": {
      const requested = first.trim().toLowerCase();
      const version = a[1]?.trim() ?? "";
      if (!requested) {
        return {
          state,
          reply: `personality: ${state.personality ?? "jarvis"}\nusage: personality <${PERSONALITIES.join("|")}> [v<major>.<minor>.<patch>]`,
        };
      }
      if (!isPersonality(requested)) {
        return errorReply(state, `unknown personality "${first}". Available: ${PERSONALITIES.join(", ")}`);
      }
      if (version) {
        if (parsePersonalityVersion(version) === null) {
          return errorReply(state, `invalid personality version "${version}"; expected v<major>.<minor>.<patch>`);
        }
        const available = opts.personalityVersionCheck
          ? opts.personalityVersionCheck(requested, version)
          : personalityVersionAvailable(requested, version, opts.personalitiesDir);
        if (!available) {
          return errorReply(state, `personality "${requested}" version ${version} unavailable`);
        }
        next.personality = requested;
        next.personality_version = version;
        return { state: next, reply: `personality set to ${requested} (${version})` };
      }
      if (opts.personaAvailable?.[requested] === false) {
        return errorReply(state, `personality "${requested}" unavailable: private persona file missing or empty`);
      }
      next.personality = requested;
      next.personality_version = null;
      return { state: next, reply: `personality set to ${requested}` };
    }
    case "new": {
      next.session_id = null;
      return { state: next, reply: "started a fresh session" };
    }
    case "cd": {
      const raw = first.trim();
      if (!raw) return errorReply(state, "usage: cd <absolute-dir>");
      let dir = raw;
      if (dir === "~") dir = homedir();
      else if (dir.startsWith("~/")) dir = join(homedir(), dir.slice(2));
      if (!dir.startsWith("/")) return errorReply(state, `cd requires an absolute directory, got "${raw}"`);
      try {
        if (!statSync(dir).isDirectory()) return errorReply(state, `not a directory: ${dir}`);
      } catch {
        return errorReply(state, `directory does not exist: ${dir}`);
      }
      next.workdir = dir;
      return { state: next, reply: `workdir set to ${dir}` };
    }
    case "version": {
      const requested = first.trim().toLowerCase();
      if (requested && !isPersonality(requested)) {
        return errorReply(state, `unknown personality "${first}". Available: ${PERSONALITIES.join(", ")}`);
      }
      const versions = opts.personalityVersions ?? personalityVersions(opts.personalitiesDir);
      const names = requested ? [requested as Personality] : [...PERSONALITIES];
      return {
        state,
        reply: names.map((name) => `${name}: ${versions[name] ?? "unavailable"}`).join("\n"),
      };
    }
    case "status": {
      const lines = [
        `harness: ${state.harness}`,
        `model: ${state.model}`,
        `effort: ${state.effort}`,
        `workdir: ${state.workdir}`,
        `personality: ${state.personality ?? "jarvis"}${state.personality_version ? ` (${state.personality_version})` : ""}`,
        `session: ${state.session_id ?? "(none)"}`,
      ];
      return { state, reply: lines.join("\n") };
    }
    case "bind": {
      return {
        state,
        reply: `bound channel to ${state.harness} ${state.model} ${state.effort} in ${state.workdir}, personality ${state.personality ?? "jarvis"}${state.personality_version ? ` (${state.personality_version})` : ""}`,
      };
    }
    case "approve": {
      if (!first) return errorReply(state, "usage: approve <id>");
      return { state, reply: `approve ${first}` };
    }
    case "deny": {
      if (!first) return errorReply(state, "usage: deny <id>");
      return { state, reply: `deny ${first}` };
    }
    default:
      return errorReply(state, `unknown command "${name}". Try: ${Object.keys(commandAliases()).filter((k) => k.length > 1).join(", ")}`);
  }
}

export function allowedModels(harness: string, h: any = loadHarnesses(), opencodeModels?: string[]): string[] {
  if (harness === "claude") return h.harnesses?.claude?.models ?? ["sonnet", "opus", "haiku", "fable"];
  const cfgList = h.harnesses?.[harness]?.models;
  if (Array.isArray(cfgList) && cfgList.length) return cfgList;
  if (opencodeModels?.length) return opencodeModels;
  const claudeModels = new Set<string>(h.harnesses?.claude?.models ?? []);
  const list = new Set<string>();
  const dm = h.harnesses?.[harness]?.defaults?.model ?? h.default?.model;
  if (dm) list.add(dm);
  for (const v of Object.values(h.aliases ?? {})) {
    if (claudeModels.has(String(v)) && harness !== "claude") continue;
    list.add(String(v));
  }
  return [...list];
}

export function modelChoices(h: any = loadHarnesses(), _opencodeModels?: string[]): string[] {
  // Keep /model compact: short aliases for OpenCode/ZAI plus every Claude model.
  const names = Object.keys(h.aliases ?? {});
  const claude = allowedModels("claude", h);
  return [...new Set([...names, ...claude])];
}

// ---------- usage slash command ----------

export function formatUsageReport(pace: any | null): string {
  if (!pace || !Array.isArray(pace.lanes)) return "usage unavailable: ai-pace returned no data";
  const stamp = usageStamp(pace.toronto);
  const lines = [stamp ? `📊 **Quota** · ${stamp}` : "📊 **Quota**"];
  let shown = 0;
  for (const lane of pace.lanes) {
    const name = lane.name ?? lane.provider ?? "Unknown";
    const windows = (lane.windows ?? []).filter((w: any) => w && w.status !== "INFO");
    if (windows.length) {
      const lowest = Math.min(...windows.map((w: any) => Number(w.remaining_pct) || 0));
      // One horizontal line per lane keeps phone notifications scannable.
      const parts = windows.map(
        (w: any) => `${w.label ?? w.id ?? "quota"} ${Math.round(Number(w.remaining_pct) || 0)}%`,
      );
      const paceText = lanePaceText(laneBurn(lane));
      if (paceText) parts.push(paceText);
      const model = laneUseModel(lane, pace);
      if (model) parts.push(`→ ${model}`);
      const suffix = lane.available === false ? " · unavailable" : "";
      lines.push(`${usageIconFromRemaining(lowest)} **${name}**${suffix} · ${parts.join(" · ")}`);
      shown++;
      continue;
    }
    const pool = lane.provider === "opendesign" ? pace.opendesign : null;
    if (pool && typeof pool === "object") {
      const spend = Number(pool.spend_7d_usd ?? 0);
      const cap = Number(pool.pool_7d_usd ?? 0);
      lines.push(`💰 **${name}** · $${spend.toFixed(2)}/$${cap.toFixed(0)} 7d · manual check`);
      shown++;
    }
  }
  const free = pace.free_pool;
  if (free && typeof free === "object" && free.status) {
    const status = free.status === "FREE" ? "open" : String(free.status).toLowerCase();
    const parts = [status];
    if (free.status !== "FREE") {
      if (typeof free.remaining_steps === "number") parts.push(`${free.remaining_steps} steps`);
      if (free.resets_in) parts.push(`reset ${free.resets_in}`);
    }
    lines.push(`🆓 **OpenCode Free** · ${parts.join(" · ")}`);
  }
  if (!shown) return "usage unavailable: ai-pace returned no quota lanes";
  const useNow = paceUseNow(pace);
  if (useNow) lines.push(useNow);
  return lines.join("\n");
}

function usageStamp(clock: unknown): string {
  // ai-pace prints "Sun 2026-12-20 21:18 EST"; keep the day and time only.
  const match = /\b(\w{3}) \d{4}-\d{2}-\d{2} (\d{2}:\d{2}) (\w+)\b/.exec(String(clock ?? ""));
  return match ? `${match[1]} ${match[2]} ${match[3]}` : "";
}

function usageIconFromRemaining(remaining: number): string {
  const used = Math.max(0, Math.min(100, 100 - remaining));
  if (used >= 90) return "🟥";
  if (used >= 75) return "🟧";
  if (used >= 50) return "🟨";
  return "🟩";
}

const PACE_SESSION_IDS = new Set(["five_hour", "rolling"]);
const LANE_MODEL_PREFIX: Record<string, string> = {
  claude: "claude",
  zai: "zai-coding-plan",
  "opencode-go": "opencode-go",
  codex: "openai",
};
const DEFAULT_USE_MODEL: Record<string, string> = {
  claude: "sonnet",
  zai: "glm-5.4",
  "opencode-go": "ds-1214",
  codex: "codex",
  agy: "gemini-helium-low",
  opendesign: "ds-1214-eco",
};

function abbreviateModels(text: string): string {
  text = text.replace(/deepseek[-\s]+v4\.1[-\s]+flash(?:[-\s]+1214)?/gi, "ds-1214");
  text = text.replace(/deepseek[-\s]+flash(?:\s+1214)?/gi, "ds-1214");
  text = text.replace(/flash(?:[-\s]+1214)?/gi, "ds-1214");
  return text.replace(/deepseek/gi, "ds");
}

function laneUseModel(lane: any, state: any): string {
  const pid = lane?.provider;
  let model = "";
  if (pid === "claude") {
    const command = state?.roles?.planning?.command ?? "";
    model = command.includes("opus") ? "claude/opus" : "claude/sonnet";
  } else if (pid === "zai") {
    model = "zai-coding-plan/glm-5.4";
  } else if (pid === "opencode-go") {
    model = state?.opencode_go?.interactive_model || "opencode-go/deepseek-v4.1-flash";
  } else if (pid === "codex") {
    model = state?.codex?.model || "codex";
  } else {
    return DEFAULT_USE_MODEL[pid] ?? String(pid || "model");
  }
  const prefix = LANE_MODEL_PREFIX[pid];
  if (prefix && model.startsWith(prefix + "/")) model = model.slice(prefix.length + 1);
  return abbreviateModels(model);
}

function laneBurn(lane: any): number | null {
  const windows = lane?.windows ?? [];
  let burns = windows
    .filter((w: any) => !PACE_SESSION_IDS.has(w?.id) && w?.burn_multiple != null)
    .map((w: any) => Number(w.burn_multiple));
  if (!burns.length) {
    burns = windows.filter((w: any) => w?.burn_multiple != null).map((w: any) => Number(w.burn_multiple));
  }
  return burns.length ? Math.max(...burns) : null;
}

function lanePaceText(burn: number | null): string | null {
  if (burn == null) return null;
  if (burn < 0.85) {
    if (burn <= 0) return "full headroom";
    const room = 1 / burn;
    return "push " + (room < 10 ? `${room.toFixed(1)}x` : `${room.toFixed(0)}x`);
  }
  if (burn <= 1.25) return `on pace ${burn.toFixed(1)}x · hold`;
  return (burn < 10 ? `${burn.toFixed(1)}x` : `${burn.toFixed(0)}x`) + " fast · ease off";
}

function budgetWindows(lane: any): any[] {
  return (lane?.windows ?? [])
    .filter((w: any) => w && w.status !== "INFO")
    .sort((a: any, b: any) => {
      const sa = PACE_SESSION_IDS.has(a.id) ? 1 : 0;
      const sb = PACE_SESSION_IDS.has(b.id) ? 1 : 0;
      return sa - sb || (Number(a.remaining_pct) || 0) - (Number(b.remaining_pct) || 0);
    });
}

export function paceUseNow(state: any): string | null {
  const free = state?.free_pool ?? {};
  if (free.status === "FREE") return "👉 **Use now:** ds-1214-free · OpenCode Free (24h open)";
  const candidates = (state?.lanes ?? []).filter(
    (lane: any) => lane?.available && lane?.status !== "THROTTLE" && budgetWindows(lane).length > 0,
  );
  if (!candidates.length) return "👉 **Use now:** no usable quota lane";
  const score = (lane: any) => {
    const burn = laneBurn(lane);
    return [lane?.status !== "USE NOW (EXPIRING)", burn == null, burn ?? 0] as const;
  };
  const top = [...candidates].sort((a, b) => {
    const sa = score(a);
    const sb = score(b);
    return Number(sa[0]) - Number(sb[0]) || Number(sa[1]) - Number(sb[1]) || sa[2] - sb[2];
  })[0];
  const windows = budgetWindows(top);
  const low = windows.reduce((a: any, b: any) =>
    (Number(a.remaining_pct) || 0) <= (Number(b.remaining_pct) || 0) ? a : b,
  );
  const label = low?.label ?? low?.id ?? "quota";
  const pct = Math.round(Number(low?.remaining_pct) || 0);
  const model = laneUseModel(top, state);
  const name = top?.name ?? top?.provider ?? "Unknown";
  const pace = lanePaceText(laneBurn(top));
  const detail = `${label} ${pct}% left${pace ? ` · ${pace}` : ""}`;
  return `👉 **Use now:** ${model} · ${name} (${detail})`;
}

async function runUsageJson(bin: string, envVar: string, args: string[]): Promise<any | null> {
  try {
    const proc = Bun.spawn([process.env[envVar] || bin, ...args], {
      stdin: "ignore",
      stdout: "pipe",
      stderr: "pipe",
    });
    const res = await collectProcess(proc, 25_000);
    if (res.timedOut) {
      console.error(`${bin} timed out`);
      return null;
    }
    if (res.code !== 0) {
      console.error(`${bin} exited ${res.code}: ${res.stderr.trim().slice(0, 300)}`);
      return null;
    }
    return JSON.parse(res.stdout);
  } catch (err) {
    console.error(`${bin} unavailable:`, err);
    return null;
  }
}

// ---------- 5. ChatQueue ----------

export class ChatQueue {
  private tails = new Map<string, Promise<unknown>>();

  enqueue<T>(chatId: string, job: () => Promise<T> | T): Promise<T> {
    const prev = this.tails.get(chatId) ?? Promise.resolve();
    const run = prev.then(() => job());
    const tail = run.then(() => undefined, () => undefined);
    this.tails.set(chatId, tail);
    tail.then(() => {
      if (this.tails.get(chatId) === tail) this.tails.delete(chatId);
    });
    return run;
  }

  get activeChats(): number {
    return this.tails.size;
  }
}

// ---------- 6. filterOutbound ----------

export async function filterOutbound(text: string, filterPath: string, timeoutMs = 10_000): Promise<string | null> {
  let proc;
  try {
    proc = Bun.spawn(["python3", filterPath], {
      stdin: Buffer.from(text, "utf8"),
      stdout: "pipe",
      stderr: "pipe",
    });
  } catch {
    return null;
  }
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeout = new Promise<"timeout">((resolve) => {
    timer = setTimeout(() => {
      try { proc.kill(); } catch {}
      resolve("timeout");
    }, timeoutMs);
  });
  try {
    const result = await Promise.race([proc.exited, timeout]);
    if (result === "timeout") return null;
    if (result !== 0) return null;
    const out = await new Response(proc.stdout as ReadableStream).text();
    return out;
  } catch {
    return null;
  } finally {
    if (timer) clearTimeout(timer);
  }
}

// ---------- 7. chunk ----------

export function chunk(text: string, max = 1900): string[] {
  if (!text) return [];
  const out: string[] = [];
  let cur = "";
  for (const line of text.split("\n")) {
    const candidate = cur ? cur + "\n" + line : line;
    if (candidate.length <= max) {
      cur = candidate;
      continue;
    }
    if (cur) {
      out.push(cur);
      cur = "";
    }
    if (line.length <= max) {
      cur = line;
      continue;
    }
    for (let i = 0; i < line.length; i += max) {
      const part = line.slice(i, i + max);
      if (i + max < line.length) out.push(part);
      else cur = part;
    }
  }
  if (cur) out.push(cur);
  return out;
}

// ---------- 8. approvals ----------

export interface Approval {
  chat: string;
  prompt: string;
  created: number;
  used: boolean;
  session_key?: string;
  message_id?: string | null;
}

export function createApproval(store: Record<string, Approval>, chat: string, prompt: string): string {
  let id = "";
  do {
    id = randomBytes(3).toString("hex");
  } while (store[id]);
  store[id] = { chat, prompt, created: Date.now(), used: false };
  return id;
}

export const APPROVAL_TTL_MS = 24 * 60 * 60 * 1000;

export function consumeApproval(
  store: Record<string, Approval>,
  id: string,
  userId: string,
  owner: string,
): boolean {
  const a = store?.[id];
  if (!a || a.used) return false;
  if (!isOwner(userId, owner)) return false;
  if (typeof a.created !== "number" || Date.now() - a.created > APPROVAL_TTL_MS) return false;
  a.used = true;
  return true;
}

export function parseApprovalText(content: string): { action: "approve" | "deny"; id: string } | null {
  const m = /^(APPROVE|DENY)\s+(\S+)$/i.exec(content.trim());
  if (!m) return null;
  return { action: m[1].toLowerCase() === "approve" ? "approve" : "deny", id: m[2] };
}

export function pickApprovalsChannelId(
  allowedIds: string[],
  nameOf: (id: string) => string | undefined,
  fallback: string,
): string {
  for (const id of allowedIds) {
    if (nameOf(id) === "approvals") return id;
  }
  return fallback;
}

export function approvalChallengeText(id: string, denied: string[]): string {
  return [
    `Approval ${id} needed for blocked action${denied.length === 1 ? "" : "s"}:`,
    ...denied.map((d) => `- ${d}`),
    "",
    "Approve re-runs this turn with project-scoped permissions (no full-PC bypass).",
    `Reply APPROVE ${id} or DENY ${id} (or use the buttons).`,
  ].join("\n");
}

export function approvalComponents(id: string): any[] {
  return [
    {
      type: 1,
      components: [
        { type: 2, style: 3, label: "Approve", customId: `approve:${id}` },
        { type: 2, style: 4, label: "Deny", customId: `deny:${id}` },
      ],
    },
  ];
}

// ---------- 9. session updates ----------

export interface RunSnapshot {
  harness: string;
  resetToken: number;
}

export function pickSessionUpdate(
  current: ChatState,
  snapshot: RunSnapshot,
  currentResetToken: number,
  sessionId: string | null,
): ChatState | null {
  if (!sessionId) return null;
  if (current.harness !== snapshot.harness) return null;
  if (currentResetToken !== snapshot.resetToken) return null;
  return { ...current, session_id: sessionId };
}

// ---------- 10. process helpers ----------

export async function collectProcess(
  proc: any,
  timeoutMs = 600_000,
  onStdoutLine?: (line: string) => void,
): Promise<{ code: number | null; stdout: string; stderr: string; timedOut: boolean }> {
  const decoder = new TextDecoder();
  let stdout = "";
  let pending = "";
  const emitLine = (line: string) => {
    if (!onStdoutLine) return;
    try {
      onStdoutLine(line.replace(/\r$/, ""));
    } catch {}
  };
  const stdoutP = (async () => {
    const reader = (proc.stdout as ReadableStream<Uint8Array>).getReader();
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        const chunk = typeof value === "string" ? value : decoder.decode(value, { stream: true });
        stdout += chunk;
        if (onStdoutLine) {
          pending += chunk;
          let idx: number;
          while ((idx = pending.indexOf("\n")) >= 0) {
            const line = pending.slice(0, idx);
            pending = pending.slice(idx + 1);
            emitLine(line);
          }
        }
      }
      const tail = decoder.decode();
      stdout += tail;
      if (onStdoutLine) {
        pending += tail;
        if (pending.length) emitLine(pending);
      }
    } catch {}
    return stdout;
  })();
  const stderrP = new Response(proc.stderr as ReadableStream).text();
  let timer: ReturnType<typeof setTimeout> | undefined;
  const timeout = new Promise<"timeout">((resolve) => {
    timer = setTimeout(() => {
      try { proc.kill(); } catch {}
      resolve("timeout");
    }, timeoutMs);
  });
  try {
    const code = await Promise.race<number | "timeout">([proc.exited, timeout]);
    if (timer) clearTimeout(timer);
    if (code === "timeout") {
      return { code: null, stdout: "", stderr: "", timedOut: true };
    }
    const [stdout, stderr] = await Promise.all([stdoutP, stderrP]);
    return { code, stdout, stderr, timedOut: false };
  } finally {
    if (timer) clearTimeout(timer);
  }
}

export function parseModels(stdout: string): string[] {
  const out: string[] = [];
  for (const raw of stdout.split(/\r?\n/)) {
    const line = raw.trim();
    if (line.includes("/") && !out.includes(line)) out.push(line);
  }
  return out;
}

export async function loadModels(cmd: string[] | undefined, timeoutMs = 30_000): Promise<string[]> {
  if (!Array.isArray(cmd) || !cmd.length) return [];
  try {
    const proc = Bun.spawn(cmd, { stdin: "ignore", stdout: "pipe", stderr: "pipe" });
    const res = await collectProcess(proc, timeoutMs);
    if (res.timedOut || res.code !== 0) return [];
    return parseModels(res.stdout);
  } catch {
    return [];
  }
}

// ---------- main ----------

function parseEnvFile(path: string): Record<string, string> {
  const out: Record<string, string> = {};
  try {
    for (const raw of readFileSync(path, "utf8").split("\n")) {
      const line = raw.trim();
      if (!line || line.startsWith("#")) continue;
      const eq = line.indexOf("=");
      if (eq < 0) continue;
      let v = line.slice(eq + 1).trim();
      if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) v = v.slice(1, -1);
      out[line.slice(0, eq).trim()] = v;
    }
  } catch {}
  return out;
}

function listCdChoices(typed: string): string[] {
  const dirs: string[] = [];
  const coding = join(homedir(), "coding");
  try {
    for (const e of readdirSync(coding, { withFileTypes: true })) {
      if (e.isDirectory()) dirs.push(`~/coding/${e.name}`);
    }
  } catch {}
  dirs.push("~/linux-config");
  const needle = typed.toLowerCase();
  dirs.sort();
  return dirs.filter((d) => d.toLowerCase().includes(needle)).slice(0, 25);
}

export function outboundPayload(
  text: string,
  opts: {
    replyTo?: string | null;
    allowedMentions?: { parse: []; repliedUser: false; users: string[] };
    files?: string[];
  } = {},
): any {
  const files = opts.files?.length ? { files: opts.files } : {};
  if (opts.replyTo) {
    return {
      content: text,
      reply: { messageReference: opts.replyTo, failIfNotExists: false },
      allowedMentions: opts.allowedMentions ?? { repliedUser: false },
      ...files,
    };
  }
  if (opts.allowedMentions) return { content: text, allowedMentions: opts.allowedMentions, ...files };
  if (files.files) return { content: text, ...files };
  return text;
}

export async function startBridge(opts: { client?: any } = {}) {
  const cfgDir = configDir();
  const stDir = stateDir();
  const env = parseEnvFile(join(cfgDir, ".env"));
  const token = env.DISCORD_BOT_TOKEN ?? process.env.DISCORD_BOT_TOKEN ?? "";
  if (!token) throw new Error(`missing DISCORD_BOT_TOKEN in ${join(cfgDir, ".env")}`);

  const access = loadJson<any>(join(cfgDir, "access.json"), {});
  const owner: string = requireOwner(access);
  if (hasGroupChatConflict(access)) {
    console.warn("policy grants both chat and group-chat; group-chat takes precedence");
  }
  const allowedChannels = new Set<string>(Array.isArray(access.channels) ? access.channels : []);
  const channelsPath = join(cfgDir, "channels.json");
  const sessionsPath = join(stDir, "sessions.json");
  const approvalsPath = join(stDir, "approvals.json");
  const remindersPath = join(stDir, "reminders.json");
  const channels: Record<string, any> = loadJson(channelsPath, {});
  const sessions: Record<string, any> = loadJson(sessionsPath, {});
  const approvals: Record<string, Approval> = loadJson(approvalsPath, {});
  const reminders: ReminderStore = loadReminders(remindersPath);
  const users = loadUsers(cfgDir);
  const harnesses = loadHarnesses();
  const h = harnesses;
  const opencodeModels = await loadModels(h.harnesses?.opencode?.modelsCmd);

  const filterPath = process.env.JARVIS_PRIVACY_FILTER ?? join(SCRIPT_DIR, "privacy-filter.py");
  const queue = new ChatQueue();
  let chat: ReturnType<typeof createChat> | null = null;
  const personaPath = jarvisPersonaPath();
  let persona = "";
  try { persona = readFileSync(personaPath, "utf8"); } catch {}
  if (!persona.trim()) {
    persona = "";
    console.error("chat disabled: persona file unreadable or empty");
  }
  let leoPersona = "";
  try { leoPersona = readFileSync(leoPersonaPath(), "utf8"); } catch {}
  if (!leoPersona.trim()) {
    leoPersona = "";
    console.warn("leo personality unavailable: private persona file missing or empty");
  }
  const leoAssets: LeoAssets = {};
  for (const kind of ["thinking", "speaking"] as const) {
    const path = join(leoAssetDir(), `${kind}.gif`);
    if (existsSync(path)) leoAssets[kind] = path;
  }
  let mePersona = "";
  try { mePersona = readFileSync(mePersonaPath(), "utf8"); } catch {}
  if (!mePersona.trim()) {
    mePersona = "";
    console.warn("me personality unavailable: private persona file missing or empty");
  }
  const sessionResets = new Map<string, number>();
  const bumpReset = (chatId: string) => sessionResets.set(chatId, (sessionResets.get(chatId) ?? 0) + 1);
  const pendingPath = join(stDir, "pending.json");
  let pendingJobs: PendingJob[] = loadJson<PendingJob[]>(pendingPath, []);
  if (!Array.isArray(pendingJobs)) pendingJobs = [];
  const persistPending = () => writeJson0600(pendingPath, pendingJobs);
  const dropPending = (id: string) => {
    pendingJobs = pendingJobs.filter((job) => job.id !== id);
    persistPending();
  };
  const aliasesPath = join(stDir, "message-sessions.json");
  let sessionAliases: Record<string, string> = loadJson<Record<string, string>>(aliasesPath, {});
  if (!sessionAliases || typeof sessionAliases !== "object" || Array.isArray(sessionAliases)) sessionAliases = {};
  const persistAliases = () => {
    const keys = Object.keys(sessionAliases);
    if (keys.length > 4000) {
      for (const k of keys.slice(0, keys.length - 4000)) delete sessionAliases[k];
    }
    writeJson0600(aliasesPath, sessionAliases);
  };
  const rememberAliases = (ids: Array<string | null | undefined>, sessionKey: string) => {
    let changed = false;
    for (const id of ids) {
      if (id && sessionAliases[id] !== sessionKey) {
        sessionAliases[id] = sessionKey;
        changed = true;
      }
    }
    if (changed) persistAliases();
  };

  async function safeOutbound(text: string): Promise<string[]> {
    const filtered = await filterOutbound(text, filterPath);
    if (filtered === null) return ["reply blocked by privacy filter"];
    return chunk(filtered);
  }

  async function sendOutbound(
    target: any,
    text: string,
    opts: {
      ephemeral?: boolean;
      interaction?: boolean;
      replyTo?: string | null;
      allowedMentions?: { parse: []; repliedUser: false; users: string[] };
      files?: string[];
    } = {},
  ): Promise<string[]> {
    const parts = await safeOutbound(text);
    if (opts.interaction) {
      const payload: any = { content: parts[0] ?? "", ephemeral: !!opts.ephemeral };
      if (target.replied || target.deferred) await target.followUp(payload);
      else await target.reply(payload);
      for (const p of parts.slice(1)) await target.followUp({ content: p, ephemeral: !!opts.ephemeral });
      return [];
    }
    const ids: string[] = [];
    for (const [i, p] of parts.entries()) {
      // Attach files to the first chunk only.
      const sent = await target.send(outboundPayload(p, i === 0 ? opts : { ...opts, files: [] }));
      if (sent?.id) ids.push(String(sent.id));
    }
    return ids;
  }

  const tweetFxClient = createFxTwitterClient();
  const tweetTranslator = createTranslator();
  const tweetUnfurler = createTweetUnfurler({
    isOwner: (userId) => isOwner(userId, owner),
    fetchTweet: (screenName, id) => tweetFxClient.getTweet(screenName, id),
    translate: tweetTranslator,
    safeOutbound,
    log: (event, data) => console.error(`tweet-unfurl ${event}`, JSON.stringify(data ?? {})),
    maxUploadBytes: (guildId) => {
      const guild = guildId ? (client as any).guilds?.cache?.get?.(guildId) : null;
      return discordUploadLimitBytes(guild?.premiumTier);
    },
  });

  function persistSessions() {
    writeJson0600(sessionsPath, sessions);
  }

  function persistChannels() {
    writeJson0600(channelsPath, channels);
  }

  function persistApprovals() {
    writeJson0600(approvalsPath, approvals);
  }

  function persistReminders() {
    writeJson0600(remindersPath, reminders);
  }

  function stateFor(chatId: string, parentId?: string | null, bindingChatId: string = chatId): ChatState {
    return resolveChat(sessions, channels, chatId, parentId, bindingChatId);
  }

  function saveState(chatId: string, state: ChatState) {
    sessions[chatId] = {
      harness: state.harness,
      model: state.model,
      effort: state.effort,
      workdir: state.workdir,
      session_id: state.session_id,
      personality: state.personality ?? "jarvis",
      personality_version: state.personality_version ?? null,
    };
    persistSessions();
  }

  const client = opts.client ?? new Client({
    intents: [
      GatewayIntentBits.Guilds,
      GatewayIntentBits.GuildMessages,
      GatewayIntentBits.MessageContent,
      GatewayIntentBits.DirectMessages,
      GatewayIntentBits.GuildMessageReactions,
    ],
    partials: [Partials.Channel, Partials.Message, Partials.Reaction],
  });

  const cap = new CapService({
    client,
    stateDir: stDir,
    legacyDir: process.env.JARVIS_CAP_LEGACY_DIR ?? null,
    log: (message, error) => console.error(message, error ?? ""),
  });

  async function executeTurn(
    chatId: string,
    sessionKey: string,
    channel: any,
    prompt: string,
    parentId: string | null | undefined,
    approved: boolean,
    replyTo: string | null = null,
  ) {
    const state = stateFor(sessionKey, parentId, chatId);
    const resetToken = () => sessionResets.get(sessionKey) ?? sessionResets.get(chatId) ?? 0;
    const snapshot: RunSnapshot = { harness: state.harness, resetToken: resetToken() };
    const sendSession = async (text: string) => {
      const ids = await sendOutbound(channel, text, { replyTo });
      rememberAliases(ids, sessionKey);
    };
    const typing = setInterval(() => {
      try { (channel as any).sendTyping?.(); } catch {}
    }, 8000);
    try {
      try { (channel as any).sendTyping?.(); } catch {}
      const cfg = h.harnesses?.[state.harness];
      if (!cfg) {
        await sendSession(`unknown harness: ${state.harness}`);
        return;
      }
      const wdErr = workdirError(state.workdir);
      if (wdErr) {
        await sendSession(wdErr);
        return;
      }
      const argv = buildArgv(
        cfg,
        { prompt: withUnderstandingPrefix(prompt), session_id: state.session_id, model: state.model, effort: state.effort, approved },
        h.aliases ?? {},
      );
      const spawnEnv: Record<string, any> = { ...process.env, ...buildEnv(cfg, { approved }) };
      const proc = Bun.spawn(argv, {
        cwd: state.workdir,
        env: spawnEnv,
        stdin: "ignore",
        stdout: "pipe",
        stderr: "pipe",
      });
      let earlySummary: string | null = null;
      let earlySummarySent: Promise<void> | null = null;
      const onStdoutLine =
        state.harness === "opencode"
          ? (line: string) => {
              if (earlySummary) return;
              const summary = understandingFromOutputLine(line);
              if (!summary) return;
              earlySummary = summary;
              earlySummarySent = sendSession(summary);
            }
          : undefined;
      const res = await collectProcess(proc, 600_000, onStdoutLine);
      if (earlySummarySent) await earlySummarySent;
      if (res.timedOut) {
        await sendSession("agent timed out after 600s");
        return;
      }
      if (res.code !== 0) {
        const detail = res.stderr.trim().slice(0, 500);
        await sendSession(`agent failed (exit ${res.code})${detail ? `: ${detail}` : ""}`);
        return;
      }
      const parsed = parseOutput(state.harness, res.stdout);
      const current = stateFor(sessionKey, parentId, chatId);
      const next = pickSessionUpdate(current, snapshot, resetToken(), parsed.session_id);
      if (next) saveState(sessionKey, next);
      const { summary, body } = splitUnderstanding(parsed.text);
      if (summary && !earlySummary) await sendSession(summary);
      if (body) await sendSession(body);
      else if (!summary && !parsed.denied.length) await sendSession("(empty reply)");
      const sessionId = next?.session_id ?? parsed.session_id;
      if (sessionId) {
        await sendSession(resumeCommand(state.harness, sessionId, state));
      }
      if (parsed.denied.length) {
        const id = createApproval(approvals, chatId, prompt);
        approvals[id].session_key = sessionKey;
        approvals[id].message_id = replyTo;
        persistApprovals();
        const target = await resolveApprovalsChannel(channel, chatId);
        const parts = await safeOutbound(approvalChallengeText(id, parsed.denied));
        const components = approvalComponents(id);
        for (let i = 0; i < parts.length; i++) {
          await target.send({
            content: parts[i],
            components: i === parts.length - 1 ? components : undefined,
          });
        }
      }
    } catch (err: any) {
      await sendSession(`bridge error: ${String(err?.message ?? err).slice(0, 500)}`);
    } finally {
      clearInterval(typing);
    }
  }

  async function resolveApprovalsChannel(origin: any, originId: string): Promise<any> {
    const names = new Map<string, string>();
    const byId = new Map<string, any>();
    for (const id of allowedChannels) {
      let ch: any = client.channels.cache.get(id);
      if (!ch) {
        try { ch = await client.channels.fetch(id); } catch { ch = null; }
      }
      if (ch) {
        byId.set(id, ch);
        names.set(id, ch.name ?? "");
      }
    }
    const chosen = pickApprovalsChannelId([...allowedChannels], (id) => names.get(id), originId);
    if (chosen === originId) return origin;
    return byId.get(chosen) ?? origin;
  }

  async function performApproval(
    chatId: string,
    channel: any,
    action: "approve" | "deny",
    id: string,
    userId: string,
  ): Promise<string> {
    const ok = consumeApproval(approvals, id, userId, owner);
    if (!ok) return `invalid or already used approval: ${id}`;
    const a = approvals[id];
    persistApprovals();
    if (action === "deny") return `denied ${id}`;
    let target = a.chat === chatId ? channel : client.channels.cache.get(a.chat);
    if (!target) {
      try { target = await client.channels.fetch(a.chat); } catch { target = null; }
    }
    if (!target) return `approved ${id}, but original chat ${a.chat} was not found`;
    const parentId = (target as any)?.isThread?.() ? (target as any).parentId ?? null : null;
    const sessionKey = a.session_key ?? a.chat;
    queue
      .enqueue(sessionKey, () => executeTurn(a.chat, sessionKey, target, a.prompt, parentId, true, a.message_id ?? null))
      .catch((err) => console.error("approval rerun error:", err));
    return `approved ${id}`;
  }

  async function runCommand(
    chatId: string,
    parentId: string | null | undefined,
    channel: any,
    name: string,
    args: string[],
    userId: string,
    options: Record<string, string> = {},
  ) {
    const canonical = commandAliases()[name] ?? name;
    if (canonical === "remind") {
      const state = stateFor(chatId, parentId);
      let parseArgs = args;
      let target = userId;
      if (Object.keys(options).length) {
        parseArgs = [options.description ?? "", options.when ?? ""];
        target = options.user || userId;
      } else {
        const mention = args[0] ? /^<@!?(\d+)>$/.exec(args[0]) : null;
        if (mention) {
          target = mention[1];
          parseArgs = args.slice(1);
        }
      }
      const parsed = parseReminderInput(parseArgs, new Date());
      if ("error" in parsed) return { state, reply: parsed.error };
      const pingUsers = options.both === "true" ? users.reminder_ping_users : undefined;
      createReminder(reminders, chatId, parsed.text, parsed.dueAt, Date.now(), target, pingUsers);
      persistReminders();
      return { state, reply: reminderConfirmation(parsed.text, parsed.dueAt, target, pingUsers) };
    }
    if (canonical === "usage") {
      const state = stateFor(chatId, parentId);
      const pace = await runUsageJson("ai-pace", "AI_PACE_BIN", ["--once", "--json"]);
      return { state, reply: formatUsageReport(pace) };
    }
    if (canonical === "weather") {
      const state = stateFor(chatId, parentId);
      const hours = options.hours ?? args[0];
      const report = await fetchWeather({ hours });
      return { state, reply: formatWeatherReport(report, hours) };
    }
    if (canonical === "approve" || canonical === "deny") {
      const id = args[0] ?? "";
      if (!id) return { state: stateFor(chatId, parentId), reply: `usage: ${canonical} <id>` };
      const reply = await performApproval(chatId, channel, canonical, id, userId);
      return { state: stateFor(chatId, parentId), reply };
    }
    const state = stateFor(chatId, parentId);
    const res = applyCommand(state, name, args, {
      harnesses: h,
      opencodeModels,
      personaAvailable: { me: Boolean(mePersona.trim()), leo: Boolean(leoPersona.trim()) },
      personalitiesDir: personalitiesDir(),
    });
    if (canonical === "bind") {
      channels[chatId] = {
        harness: res.state.harness,
        model: res.state.model,
        effort: res.state.effort,
        workdir: res.state.workdir,
        personality: res.state.personality ?? "jarvis",
        personality_version: res.state.personality_version ?? null,
        ...(channels[chatId]?.key ? { key: channels[chatId].key } : {}),
      };
      persistChannels();
    } else {
      if (canonical === "new" || res.state.harness !== state.harness) bumpReset(chatId);
      saveState(chatId, res.state);
    }
    return res;
  }

  client.on("messageCreate", async (msg) => {
    try {
      const isDM = !msg.guildId;
      const channel: any = msg.channel;
      const parentId: string | null = channel?.isThread?.() ? channel.parentId ?? null : null;
      const caps = capabilitiesFor(access, msg.guildId ?? null, msg.channelId, parentId);
      if (!isDM && (await cap.handleMessage(msg, caps))) return;
      if (msg.author.bot) return;
      if (!isDM && !allowedChannels.has(msg.channelId) && !(parentId && allowedChannels.has(parentId))) return;
      const mode = chatMode(caps);
      if (mode === "group" && (await chat?.handleGroup(msg, channel))) return;
      if (mode === "private" && (await chat?.handle(msg, channel))) return;
      if (!isOwner(msg.author.id, owner)) {
        if (!caps.has("tweet-unfurl")) return;
        if (await tweetUnfurler.handle(msg, channel, { guildId: msg.guildId ?? null })) {
          cap.noteReplyActivity(msg.channelId);
        }
        return;
      }
      if (caps.has("tweet-unfurl") && (await tweetUnfurler.handle(msg, channel, { guildId: msg.guildId ?? null }))) {
        cap.noteReplyActivity(msg.channelId);
        return;
      }
      const content = stripOptionalAddress(msg.content);
      if (!content) return;

      const approval = parseApprovalText(content);
      if (approval) {
        if (!caps.has("approvals")) return;
        const reply = await performApproval(msg.channelId, msg.channel, approval.action, approval.id, msg.author.id);
        await sendOutbound(msg.channel, reply);
        return;
      }

      if (content.startsWith("!")) {
        const parts = content.slice(1).trim().split(/\s+/);
        const name = parts.shift() ?? "";
        if (!name) return;
        if (!canRunCommand(caps, name)) return;
        const res = await runCommand(msg.channelId, parentId, msg.channel, name, parts, msg.author.id);
        await sendOutbound(msg.channel, res.reply);
        return;
      }

      if (!caps.has("agent")) return;
      const referencedKey = msg.reference?.messageId ? sessionAliases[msg.reference.messageId] : undefined;
      if (/^wsg\b/i.test(content)) {
        const sessionKey = referencedKey ?? msg.channelId;
        const st = stateFor(sessionKey, parentId, msg.channelId);
        const ids = await sendOutbound(
          msg.channel,
          checkinText({ ...st, session_id: st.session_id ?? null }, pendingJobs.length, queue.activeChats),
          { replyTo: msg.id ?? null },
        );
        rememberAliases(ids, sessionKey);
        return;
      }
      const sessionKey = resolveSessionKey(sessionAliases, msg);
      rememberAliases([msg.id], sessionKey);
      const job: PendingJob = {
        id: `${Date.now()}-${randomBytes(4).toString("hex")}`,
        chat_id: msg.channelId,
        parent_id: parentId,
        prompt: content,
        created: Date.now(),
        session_key: sessionKey,
        message_id: msg.id ?? null,
      };
      pendingJobs.push(job);
      persistPending();
      await queue.enqueue(sessionKey, async () => {
        try {
          return await executeTurn(
            msg.channelId,
            sessionKey,
            msg.channel,
            content,
            parentId,
            AUTO_APPROVE_TURNS,
            msg.id ?? null,
          );
        } finally {
          dropPending(job.id);
        }
      });
    } catch (err) {
      console.error("messageCreate error:", err);
    }
  });

  client.on("interactionCreate", async (interaction: any) => {
    try {
      const interactionChannel: any = interaction.channel;
      const interactionParentId = interactionChannel?.isThread?.()
        ? interactionChannel.parentId ?? null
        : null;
      const interactionCaps = capabilitiesFor(
        access,
        interaction.guildId ?? null,
        interaction.channelId,
        interactionParentId,
      );
      if (await cap.handleInteraction(interaction, interactionCaps)) return;
      if (interaction.isAutocomplete?.()) {
        if (!isOwner(interaction.user.id, owner)) {
          await interaction.respond([]).catch(() => {});
          return;
        }
        const name = commandAliases()[interaction.commandName] ?? interaction.commandName;
        const focused = interaction.options.getFocused?.() ?? "";
        const channel: any = interaction.channel;
        const parentId = channel?.isThread?.() ? channel.parentId ?? null : null;
        const caps = capabilitiesFor(access, interaction.guildId ?? null, interaction.channelId, parentId);
        if (!canRunCommand(caps, name)) {
          await interaction.respond([]);
          return;
        }
        if (name === "cd") {
          const choices = listCdChoices(String(focused)).map((d) => ({ name: d, value: d }));
          await interaction.respond(choices.slice(0, 25));
          return;
        }
        if (name === "model") {
          // Offer short aliases plus all Claude models; /model switches harness to match.
          const models = modelChoices(h, opencodeModels)
            .filter((m) => m.toLowerCase().includes(String(focused).toLowerCase()));
          await interaction.respond(models.slice(0, 25).map((m) => ({ name: m, value: m })));
          return;
        }
        if (name === "personality") {
          const selected = String(interaction.options.getString?.("name") ?? "");
          const choices = personalityVersionChoices(selected, String(focused));
          await interaction.respond(choices.slice(0, 25));
          return;
        }
        await interaction.respond([]);
        return;
      }

      if (interaction.isButton?.()) {
        const customId: string = interaction.customId ?? "";
        const m = /^(approve|deny):(.+)$/.exec(customId);
        if (!m) return;
        if (!isOwner(interaction.user.id, owner)) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const buttonChannel: any = interaction.channel;
        const buttonParentId = buttonChannel?.isThread?.() ? buttonChannel.parentId ?? null : null;
        const buttonCaps = capabilitiesFor(access, interaction.guildId ?? null, interaction.channelId, buttonParentId);
        if (!buttonCaps.has("approvals")) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const [, action, id] = m;
        const reply = await performApproval(
          interaction.channelId,
          interaction.channel,
          action as "approve" | "deny",
          id,
          interaction.user.id,
        );
        await interaction.reply({ content: reply, ephemeral: true });
        return;
      }

      if (interaction.isChatInputCommand?.()) {
        if (!isOwner(interaction.user.id, owner)) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const canonical = commandAliases()[interaction.commandName] ?? interaction.commandName;
        const channel: any = interaction.channel;
        const parentId = channel?.isThread?.() ? channel.parentId ?? null : null;
        const caps = capabilitiesFor(access, interaction.guildId ?? null, interaction.channelId, parentId);
        if (!canRunCommand(caps, canonical)) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const cmdDef = loadJson<any>(join(SCRIPT_DIR, "commands.json"), { commands: [] }).commands
          ?.find((c: any) => c.name === canonical);
        const args: string[] = [];
        const namedOptions: Record<string, string> = {};
        for (const opt of cmdDef?.options ?? []) {
          if (opt.type === "boolean") {
            if (interaction.options.getBoolean?.(opt.name)) namedOptions[opt.name] = "true";
            continue;
          }
          const v =
            opt.type === "user"
              ? interaction.options.getUser?.(opt.name)?.id ?? null
              : opt.type === "integer"
                ? interaction.options.getInteger?.(opt.name) ?? null
                : interaction.options.getString(opt.name);
          if (v != null) {
            const str = String(v);
            args.push(str);
            namedOptions[opt.name] = str;
          }
        }
        if (canonical === "usage" || canonical === "weather") {
          await interaction.deferReply();
        }
        const res = await runCommand(
          interaction.channelId,
          parentId,
          interaction.channel,
          interaction.commandName,
          args,
          interaction.user.id,
          namedOptions,
        );
        await sendOutbound(interaction, res.reply, {
          ephemeral:
            canonical === "status" ||
            canonical === "version" ||
            canonical === "approve" ||
            canonical === "deny",
          interaction: true,
        });
        return;
      }
    } catch (err) {
      console.error("interactionCreate error:", err);
      try {
        if (!interaction.replied && !interaction.deferred) {
          await interaction.reply({ content: "bridge error", ephemeral: true });
        }
      } catch {}
    }
  });

  client.on("raw", (packet: any) => {
    cap.handleRaw(packet).catch((err) => console.error("cap raw event error:", err));
  });

  let remindersBusy = false;
  async function deliverDueReminders() {
    if (remindersBusy) return;
    remindersBusy = true;
    try {
      for (const r of dueReminders(reminders, Date.now())) {
        try {
          let target: any = client.channels.cache.get(r.chat);
          if (!target) {
            try { target = await client.channels.fetch(r.chat); } catch { target = null; }
          }
          if (!target) throw new Error(`chat ${r.chat} not found`);
          const filtered = await filterOutbound(`⏰ Reminder: ${r.text}`, filterPath);
          if (filtered === null) {
            console.error(`reminder ${r.id} blocked by privacy filter`);
            delete reminders[r.id];
            persistReminders();
            continue;
          }
          const isDM = Boolean(target.isDMBased?.());
          const remindUsers = [...new Set([r.target || owner, ...(r.pingUsers ?? [])])];
          const mentionTarget = !(isDM && remindUsers.length === 1 && remindUsers[0] === owner);
          const prefix = remindUsers.map((u) => `<@${u}>`).join(" ");
          const parts = chunk(mentionTarget ? `${prefix} ${filtered}` : filtered);
          for (const part of parts) {
            await target.send({
              content: part,
              ...(mentionTarget ? { allowedMentions: { users: remindUsers } } : {}),
            });
          }
          delete reminders[r.id];
          persistReminders();
        } catch (err) {
          console.error(`reminder ${r.id} delivery failed:`, err);
        }
      }
    } finally {
      remindersBusy = false;
    }
  }

  await client.login(token);

  // Watchdog liveness: refresh ~/.local/state/jarvis/bridge-heartbeat.json.
  // A stale file means the event loop wedged; `jarvis watchdog` restarts us.
  const hbPath = join(stDir, "bridge-heartbeat.json");
  const writeHeartbeat = () => {
    try {
      writeBridgeHeartbeat(hbPath, client);
    } catch (err) {
      console.error("heartbeat write failed:", err);
    }
  };
  writeHeartbeat();
  const heartbeatTimer = setInterval(writeHeartbeat, HEARTBEAT_INTERVAL_MS);
  heartbeatTimer.unref?.();

  // twitter-cap: load only guilds that opted into the capability.
  try {
    const capGuilds: string[] = [];
    const capGuildPolicies = access?.policies?.guilds;
    for (const guildId of Object.keys(capGuildPolicies ?? {})) {
      if (policyCapabilities(capGuildPolicies[guildId]).has("twitter-cap")) capGuilds.push(guildId);
    }
    const capChannelPolicies = access?.policies?.channels;
    for (const channelId of Object.keys(capChannelPolicies ?? {})) {
      if (!policyCapabilities(capChannelPolicies[channelId]).has("twitter-cap")) continue;
      let channel: any = client.channels.cache.get(channelId);
      if (!channel) {
        try {
          channel = await client.channels.fetch(channelId);
        } catch {
          channel = null;
        }
      }
      const guildId = String(channel?.guildId ?? "");
      if (guildId && !capGuilds.includes(guildId)) capGuilds.push(guildId);
    }
    await cap.loadConfigured(capGuilds);
    cap.start();
  } catch (err) {
    console.error("cap startup failed:", err);
  }
  if (persona) {
    chat = createChat({
      botId: String(client.user?.id ?? client.application?.id ?? ""),
      owner,
      users,
      stateDir: stDir,
      persona,
      mePersona,
      leoPersona,
      leoAssets,
      personalityFor: (channelId, parentId) => stateFor(channelId, parentId).personality,
      personalityVersionFor: (channelId, parentId) => stateFor(channelId, parentId).personality_version ?? null,
      personaForVersion: (personality, version) => personalityContentAtVersion(personality, version),
      queue,
      run: async ({ argv, cwd, env, timeoutMs }) => {
        const proc = Bun.spawn(argv, {
          cwd,
          env,
          stdin: "ignore",
          stdout: "pipe",
          stderr: "pipe",
        });
        return collectProcess(proc, timeoutMs);
      },
      send: (channel, text, opts = {}) =>
        sendOutbound(channel, text, {
          replyTo: opts.replyTo ?? null,
          ...(opts.allowedMentions ? { allowedMentions: opts.allowedMentions } : {}),
          ...(opts.files ? { files: opts.files } : {}),
        }),
    });
  }
  console.log("jarvis bridge online");

  if (pendingJobs.length) {
    const replay = [...pendingJobs];
    pendingJobs = [];
    persistPending();
    console.log(`replaying ${replay.length} queued prompt(s)`);
    for (const job of replay) {
      try {
        const target: any = await client.channels.fetch(job.chat_id).catch(() => null);
        if (!target) continue;
        await sendOutbound(target, `↩ replay: ${condenseInstruction(job.prompt)}`);
        const sessionKey = job.session_key ?? job.chat_id;
        await queue.enqueue(sessionKey, () =>
          executeTurn(
            job.chat_id,
            sessionKey,
            target,
            job.prompt,
            job.parent_id,
            AUTO_APPROVE_TURNS,
            job.message_id ?? null,
          ),
        );
      } catch (err) {
        console.error("pending replay failed:", err);
      }
    }
  }

  const guildPolicies = access?.policies?.guilds;
  if (guildPolicies && typeof guildPolicies === "object") {
    const appId = client.application?.id ?? client.user?.id;
    const commandsDoc = loadJson<any>(join(SCRIPT_DIR, "commands.json"), { commands: [] });
    const rest = new REST({ version: "10" }).setToken(token);
    const channelGuildIds: Record<string, string> = {};
    const channelPolicies = access?.policies?.channels;
    if (channelPolicies && typeof channelPolicies === "object") {
      for (const channelId of Object.keys(channelPolicies)) {
        if (!/^\d+$/.test(channelId)) continue;
        let channel: any = client.channels?.cache?.get?.(channelId) ?? null;
        if (!channel) {
          try {
            channel = await client.channels.fetch(channelId);
          } catch {
            channel = null;
          }
        }
        if (channel?.guildId) channelGuildIds[channelId] = String(channel.guildId);
      }
    }
    if (appId) {
      for (const guildId of Object.keys(guildPolicies)) {
        if (!/^\d+$/.test(guildId)) continue;
        try {
          const caps = guildCommandCapabilities(access, guildId, channelGuildIds);
          const allowed = commandsForCapabilities(commandsDoc.commands ?? [], caps);
          const adminOnly = ALL_CAPABILITIES.filter((cap) => cap !== "group-chat").every((cap) => caps.has(cap));
          const body = (await import("./setup-server")).buildCommands(allowed, { adminOnly });
          await rest.put(`/applications/${appId}/guilds/${guildId}/commands`, { body });
          console.log(`synced ${body.length} commands to guild ${guildId}`);
        } catch (err) {
          console.error(`command sync failed for guild ${guildId}:`, err);
        }
      }
    }
  }

  void deliverDueReminders();
  const reminderTimer = setInterval(() => {
    deliverDueReminders().catch((err) => console.error("reminder tick error:", err));
  }, 15_000);
  reminderTimer.unref?.();
}

if (import.meta.main) {
  startBridge().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
