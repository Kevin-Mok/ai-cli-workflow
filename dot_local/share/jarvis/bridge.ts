import { Client, GatewayIntentBits, Partials } from "discord.js";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

// ---------- paths / config ----------

export const SCRIPT_DIR = import.meta.dir;

export function configDir(): string {
  return process.env.JARVIS_CONFIG_DIR ?? join(homedir(), ".config", "jarvis");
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

// ---------- 1. buildArgv ----------

export function buildArgv(
  harnessCfg: any,
  opts: { prompt: string; session_id?: string | null; model?: string; effort?: string },
  aliases: Record<string, string> = loadHarnesses().aliases ?? {},
): string[] {
  const model = resolveAlias(opts.model ?? harnessCfg?.defaults?.model ?? "", aliases);
  const effort = opts.effort ?? harnessCfg?.defaults?.effort ?? "";
  const vars: Record<string, string> = {
    prompt: opts.prompt,
    session: opts.session_id ?? "",
    model,
    effort,
  };
  const sub = (s: string) => s.replace(/\{(prompt|session|model|effort)\}/g, (_, k) => vars[k] ?? "");
  const argv = (harnessCfg?.argv ?? []).map(sub);
  if (opts.session_id) {
    for (const part of harnessCfg?.session_argv ?? []) argv.push(sub(part));
  }
  return argv;
}

export function resolveAlias(model: string, aliases: Record<string, string> = loadHarnesses().aliases ?? {}): string {
  return aliases[model] ?? model;
}

// ---------- 2. parseOutput ----------

export function parseOutput(harnessName: string, stdout: string): { text: string; session_id: string | null } {
  if (harnessName === "claude") {
    try {
      const obj = JSON.parse(stdout.trim());
      return {
        text: typeof obj?.result === "string" ? obj.result : "",
        session_id: typeof obj?.session_id === "string" ? obj.session_id : null,
      };
    } catch {
      return { text: "", session_id: null };
    }
  }
  // opencode (and any JSON-lines harness): tolerate unknown shapes, ignore non-JSON.
  let session_id: string | null = null;
  const texts: string[] = [];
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
  }
  return { text: texts.join(""), session_id };
}

// ---------- 3. resolveChat ----------

export interface ChatState {
  harness: string;
  model: string;
  effort: string;
  workdir: string;
  session_id: string | null;
}

export function resolveChat(
  sessions: Record<string, any>,
  channels: Record<string, any>,
  chatId: string,
  parentId?: string | null,
): ChatState {
  const h = loadHarnesses();
  const def = h.default ?? { harness: "opencode", model: "opencode-go/deepseek-v4.1-flash", effort: "low" };
  const binding = channels?.[chatId] ?? (parentId ? channels?.[parentId] : undefined) ?? {};
  const sess = sessions?.[chatId] ?? {};
  const merged = { ...def, ...binding, ...sess };
  const harnessDefaults = h.harnesses?.[merged.harness]?.defaults ?? {};
  return {
    harness: merged.harness ?? def.harness,
    model: merged.model ?? harnessDefaults.model ?? def.model,
    effort: merged.effort ?? harnessDefaults.effort ?? def.effort,
    workdir: merged.workdir ?? defaultWorkdir(),
    session_id: sess.session_id ?? null,
  };
}

// ---------- 4. applyCommand ----------

export interface CommandOpts {
  harnesses?: any;
  aliases?: Record<string, string>;
  opencodeModels?: string[];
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
        : { model: hc.defaults?.model ?? "sonnet", effort: hc.defaults?.effort ?? "medium" };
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
      const allowed = allowedModels(next.harness, h, opts.opencodeModels);
      if (!allowed.includes(resolved)) {
        return errorReply(state, `unknown model "${raw}" for ${next.harness}. Available: ${allowed.join(", ")}`);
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
      return { state: next, reply: `reset to default: ${def.harness} ${def.model} ${def.effort}` };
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
    case "status": {
      const lines = [
        `harness: ${state.harness}`,
        `model: ${state.model}`,
        `effort: ${state.effort}`,
        `workdir: ${state.workdir}`,
        `session: ${state.session_id ?? "(none)"}`,
      ];
      return { state, reply: lines.join("\n") };
    }
    case "bind": {
      return { state, reply: `bound channel to ${state.harness} ${state.model} ${state.effort} in ${state.workdir}` };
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
}

export function createApproval(store: Record<string, Approval>, chat: string, prompt: string): string {
  let id = "";
  do {
    id = randomBytes(3).toString("hex");
  } while (store[id]);
  store[id] = { chat, prompt, created: Date.now(), used: false };
  return id;
}

export function consumeApproval(
  store: Record<string, Approval>,
  id: string,
  userId: string,
  owner: string,
): boolean {
  const a = store?.[id];
  if (!a || a.used) return false;
  if (!userId || userId !== owner) return false;
  a.used = true;
  return true;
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

function expandHome(p: string): string {
  if (p === "~") return homedir();
  if (p.startsWith("~/")) return join(homedir(), p.slice(2));
  return p;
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

async function main() {
  const cfgDir = configDir();
  const stDir = stateDir();
  const env = parseEnvFile(join(cfgDir, ".env"));
  const token = env.DISCORD_BOT_TOKEN ?? process.env.DISCORD_BOT_TOKEN ?? "";
  if (!token) throw new Error(`missing DISCORD_BOT_TOKEN in ${join(cfgDir, ".env")}`);

  const access = loadJson<any>(join(cfgDir, "access.json"), {});
  const owner: string = access.owner ?? "";
  const allowedChannels = new Set<string>(Array.isArray(access.channels) ? access.channels : []);
  const channelsPath = join(cfgDir, "channels.json");
  const sessionsPath = join(stDir, "sessions.json");
  const approvalsPath = join(stDir, "approvals.json");
  const channels: Record<string, any> = loadJson(channelsPath, {});
  const sessions: Record<string, any> = loadJson(sessionsPath, {});
  const approvals: Record<string, Approval> = loadJson(approvalsPath, {});
  const harnesses = loadHarnesses();
  const h = harnesses;

  const filterPath = process.env.JARVIS_PRIVACY_FILTER ?? join(SCRIPT_DIR, "privacy-filter.py");
  const queue = new ChatQueue();

  async function safeOutbound(text: string): Promise<string[]> {
    const filtered = await filterOutbound(text, filterPath);
    if (filtered === null) return ["reply blocked by privacy filter"];
    return chunk(filtered);
  }

  async function sendOutbound(target: any, text: string, opts: { ephemeral?: boolean; interaction?: boolean } = {}) {
    const parts = await safeOutbound(text);
    if (opts.interaction) {
      const payload: any = { content: parts[0] ?? "", ephemeral: !!opts.ephemeral };
      if (target.replied || target.deferred) await target.followUp(payload);
      else await target.reply(payload);
      for (const p of parts.slice(1)) await target.followUp({ content: p, ephemeral: !!opts.ephemeral });
      return;
    }
    for (const p of parts) await target.send(p);
  }

  function persistSessions() {
    writeJson0600(sessionsPath, sessions);
  }

  function persistChannels() {
    writeJson0600(channelsPath, channels);
  }

  function persistApprovals() {
    writeJson0600(approvalsPath, approvals);
  }

  function stateFor(chatId: string, parentId?: string | null): ChatState {
    return resolveChat(sessions, channels, chatId, parentId);
  }

  function saveState(chatId: string, state: ChatState) {
    sessions[chatId] = {
      harness: state.harness,
      model: state.model,
      effort: state.effort,
      workdir: state.workdir,
      session_id: state.session_id,
    };
    persistSessions();
  }

  async function runCommand(chatId: string, parentId: string | null | undefined, name: string, args: string[], userId: string) {
    const canonical = commandAliases()[name] ?? name;
    if (canonical === "approve" || canonical === "deny") {
      const id = args[0] ?? "";
      if (canonical === "approve") {
        const ok = consumeApproval(approvals, id, userId, owner);
        persistApprovals();
        return { state: stateFor(chatId, parentId), reply: ok ? `approved ${id}` : `invalid or already used approval: ${id}` };
      }
      const a = approvals[id];
      if (a && !a.used && userId === owner) {
        a.used = true;
        persistApprovals();
        return { state: stateFor(chatId, parentId), reply: `denied ${id}` };
      }
      return { state: stateFor(chatId, parentId), reply: `invalid or already used approval: ${id}` };
    }
    const state = stateFor(chatId, parentId);
    const res = applyCommand(state, name, args, { harnesses: h });
    if (canonical === "bind") {
      channels[chatId] = {
        harness: res.state.harness,
        model: res.state.model,
        effort: res.state.effort,
        workdir: res.state.workdir,
        ...(channels[chatId]?.key ? { key: channels[chatId].key } : {}),
      };
      persistChannels();
    } else {
      saveState(chatId, res.state);
    }
    return res;
  }

  const client = new Client({
    intents: [
      GatewayIntentBits.Guilds,
      GatewayIntentBits.GuildMessages,
      GatewayIntentBits.MessageContent,
      GatewayIntentBits.DirectMessages,
    ],
    partials: [Partials.Channel],
  });

  client.on("messageCreate", async (msg) => {
    try {
      if (msg.author.bot) return;
      if (owner && msg.author.id !== owner) return;
      const isDM = !msg.guildId;
      const channel: any = msg.channel;
      const parentId: string | null = channel?.isThread?.() ? channel.parentId ?? null : null;
      if (!isDM && !allowedChannels.has(msg.channelId) && !(parentId && allowedChannels.has(parentId))) return;
      const content = msg.content.trim();
      if (!content) return;

      if (content.startsWith("!")) {
        const parts = content.slice(1).trim().split(/\s+/);
        const name = parts.shift() ?? "";
        if (!name) return;
        const res = await queue.enqueue(msg.channelId, () => runCommand(msg.channelId, parentId, name, parts, msg.author.id));
        await sendOutbound(msg.channel, res.reply);
        return;
      }

      await queue.enqueue(msg.channelId, async () => {
        const state = stateFor(msg.channelId, parentId);
        const typing = setInterval(() => {
          try { (msg.channel as any).sendTyping?.(); } catch {}
        }, 8000);
        try {
          try { (msg.channel as any).sendTyping?.(); } catch {}
          const cfg = h.harnesses?.[state.harness];
          if (!cfg) {
            await sendOutbound(msg.channel, `unknown harness: ${state.harness}`);
            return;
          }
          const argv = buildArgv(cfg, { prompt: content, session_id: state.session_id, model: state.model, effort: state.effort }, h.aliases ?? {});
          const workdir = state.workdir && existsSync(state.workdir) ? state.workdir : defaultWorkdir();
          mkdirSync(workdir, { recursive: true });
          const proc = Bun.spawn(argv, { cwd: workdir, stdin: "ignore", stdout: "pipe", stderr: "pipe" });
          let timedOut = false;
          const timer = setTimeout(() => {
            timedOut = true;
            try { proc.kill(); } catch {}
          }, 600_000);
          const code = await proc.exited;
          clearTimeout(timer);
          const stdout = await new Response(proc.stdout as ReadableStream).text();
          if (timedOut) {
            await sendOutbound(msg.channel, "agent timed out after 600s");
            return;
          }
          if (code !== 0) {
            const stderr = await new Response(proc.stderr as ReadableStream).text();
            const detail = stderr.trim().slice(0, 500);
            await sendOutbound(msg.channel, `agent failed (exit ${code})${detail ? `: ${detail}` : ""}`);
            return;
          }
          const parsed = parseOutput(state.harness, stdout);
          if (parsed.session_id) {
            sessions[msg.channelId] = { ...state, session_id: parsed.session_id };
            persistSessions();
          }
          await sendOutbound(msg.channel, parsed.text || "(empty reply)");
        } catch (err: any) {
          await sendOutbound(msg.channel, `bridge error: ${String(err?.message ?? err).slice(0, 500)}`);
        } finally {
          clearInterval(typing);
        }
      });
    } catch (err) {
      console.error("messageCreate error:", err);
    }
  });

  client.on("interactionCreate", async (interaction: any) => {
    try {
      if (interaction.isAutocomplete?.()) {
        if (owner && interaction.user.id !== owner) {
          await interaction.respond([]).catch(() => {});
          return;
        }
        const name = commandAliases()[interaction.commandName] ?? interaction.commandName;
        const focused = interaction.options.getFocused?.() ?? "";
        const channel: any = interaction.channel;
        const parentId = channel?.isThread?.() ? channel.parentId ?? null : null;
        if (name === "cd") {
          const choices = listCdChoices(String(focused)).map((d) => ({ name: d, value: d }));
          await interaction.respond(choices.slice(0, 25));
          return;
        }
        if (name === "model") {
          const state = stateFor(interaction.channelId, parentId);
          const models = allowedModels(state.harness, h).filter((m) => m.toLowerCase().includes(String(focused).toLowerCase()));
          await interaction.respond(models.slice(0, 25).map((m) => ({ name: m, value: m })));
          return;
        }
        await interaction.respond([]);
        return;
      }

      if (interaction.isButton?.()) {
        const customId: string = interaction.customId ?? "";
        const m = /^(approve|deny):(.+)$/.exec(customId);
        if (!m) return;
        if (owner && interaction.user.id !== owner) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const [, action, id] = m;
        const ok = action === "approve"
          ? consumeApproval(approvals, id, interaction.user.id, owner)
          : (() => {
              const a = approvals[id];
              if (!a || a.used || interaction.user.id !== owner) return false;
              a.used = true;
              return true;
            })();
        if (ok) persistApprovals();
        await interaction.reply({
          content: ok ? `${action === "approve" ? "approved" : "denied"} ${id}` : `invalid or already used approval: ${id}`,
          ephemeral: true,
        });
        return;
      }

      if (interaction.isChatInputCommand?.()) {
        if (owner && interaction.user.id !== owner) {
          await interaction.reply({ content: "Not authorized.", ephemeral: true });
          return;
        }
        const cmdDef = loadJson<any>(join(SCRIPT_DIR, "commands.json"), { commands: [] }).commands
          ?.find((c: any) => c.name === (commandAliases()[interaction.commandName] ?? interaction.commandName));
        const optName = cmdDef?.options?.[0]?.name;
        const args: string[] = [];
        if (optName) {
          const v = interaction.options.getString(optName);
          if (v != null) args.push(v);
        }
        const channel: any = interaction.channel;
        const parentId = channel?.isThread?.() ? channel.parentId ?? null : null;
        const res = await queue.enqueue(interaction.channelId, () =>
          runCommand(interaction.channelId, parentId, interaction.commandName, args, interaction.user.id),
        );
        await sendOutbound(interaction, res.reply, {
          ephemeral: (commandAliases()[interaction.commandName] ?? interaction.commandName) === "status",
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

  await client.login(token);
  console.log("jarvis bridge online");
}

if (import.meta.main) {
  main().catch((err) => {
    console.error(err);
    process.exit(1);
  });
}
