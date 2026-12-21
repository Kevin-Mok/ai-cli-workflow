import { promises as fs } from "node:fs";
import os from "node:os";
import path from "node:path";

export type Api = {
  get(path: string): Promise<any>;
  post(path: string, body?: any): Promise<any>;
  patch(path: string, body?: any): Promise<any>;
  put(path: string, body?: any): Promise<any>;
};

export type SetupCtx = {
  appId: string;
  botUserId: string;
  configDir: string;
  stateDir: string;
  dryRun: boolean;
  legacyAccessPath?: string;
};

export type LayoutChannel = {
  key: string;
  name: string;
  type: "text" | "forum";
  topic: string;
  workdir?: string;
  tags?: string[];
  readOnly: boolean;
  webhook: boolean;
  binding?: { harness: string; model: string; effort: string; workdir: string };
};

export type LayoutCategory = {
  name: string;
  readOnly?: boolean;
  webhook?: boolean;
  channels: LayoutChannel[];
};

export type Layout = { categories: LayoutCategory[] };

export type CommandDef = {
  name: string;
  aliases?: string[];
  description: string;
  default_member_permissions?: string;
  options?: Array<{
    name: string;
    type: string;
    required?: boolean;
    description: string;
    choices?: string[] | Array<{ name: string; value: string }>;
    autocomplete?: boolean;
    min_value?: number;
    channel_types?: number[];
  }>;
};

export type SummaryRow = { key: string; id: string; action: "created" | "kept"; webhook: boolean };

const CHANNEL_TYPES: Record<string, number> = { text: 0, forum: 15 };
const WEBHOOK_NAME = "Jarvis Signals";
const READ_ONLY_DENY = String(0x800); // SEND_MESSAGES

function envDir(name: "JARVIS_CONFIG_DIR" | "JARVIS_STATE_DIR", fallback: string): string {
  return process.env[name] || path.join(os.homedir(), fallback);
}

async function readJson<T>(file: string): Promise<T | undefined> {
  try {
    return JSON.parse(await fs.readFile(file, "utf8")) as T;
  } catch {
    return undefined;
  }
}

async function writeFile0600(file: string, content: string): Promise<void> {
  await fs.mkdir(path.dirname(file), { recursive: true });
  const tmp = `${file}.tmp-${process.pid}-${Date.now()}`;
  await fs.writeFile(tmp, content, { mode: 0o600 });
  await fs.chmod(tmp, 0o600);
  await fs.rename(tmp, file);
}

function webhookEnvName(key: string): string {
  return `JARVIS_WEBHOOK_${key.toUpperCase().replace(/-/g, "_")}`;
}

const OPTION_TYPES: Record<string, number> = {
  string: 3,
  integer: 4,
  boolean: 5,
  user: 6,
  channel: 7,
};

function mapOption(opt: NonNullable<CommandDef["options"]>[number]): Record<string, any> {
  const mapped: Record<string, any> = {
    name: opt.name,
    description: opt.description,
    type: OPTION_TYPES[opt.type] ?? 3,
    required: Boolean(opt.required),
  };
  if (opt.choices) {
    mapped.choices = opt.choices.map((c) =>
      typeof c === "string" ? { name: c, value: c } : c,
    );
  }
  if (opt.autocomplete) mapped.autocomplete = true;
  if (opt.min_value != null) mapped.min_value = opt.min_value;
  if (opt.channel_types) mapped.channel_types = opt.channel_types;
  return mapped;
}

export function buildCommands(
  commands: CommandDef[],
  options: { adminOnly?: boolean } = {},
): Record<string, any>[] {
  const adminOnly = options.adminOnly ?? true;
  const out: Record<string, any>[] = [];
  for (const cmd of commands) {
    for (const name of [cmd.name, ...(cmd.aliases ?? [])]) {
      const body: Record<string, any> = {
        name,
        description: cmd.description,
        type: 1, // CHAT_INPUT
        ...(cmd.default_member_permissions
          ? { default_member_permissions: cmd.default_member_permissions }
          : adminOnly
            ? { default_member_permissions: "8" }
            : {}),
      };
      if (cmd.options?.length) body.options = cmd.options.map(mapOption);
      out.push(body);
    }
  }
  return out;
}

export async function applyLayout(
  api: Api,
  guildId: string,
  layout: Layout,
  commands: CommandDef[],
  ctx: SetupCtx,
): Promise<SummaryRow[]> {
  // 1. Mentions-only default notifications.
  if (!ctx.dryRun) {
    await api.patch(`/guilds/${guildId}`, { default_message_notifications: 1 });
  }

  const existingChannels: any[] = [...((await api.get(`/guilds/${guildId}/channels`)) ?? [])];
  const summary: SummaryRow[] = [];
  const categoryIds = new Map<string, string>();
  const channelIds = new Map<string, string>();
  const webhookUrls = new Map<string, string>();

  // 2. Categories and channels.
  for (const category of layout.categories) {
    const existingCat = existingChannels.find((c) => c.type === 4 && c.name === category.name);
    let catId: string;
    if (existingCat) {
      catId = existingCat.id;
      categoryIds.set(category.name, catId);
    } else if (ctx.dryRun) {
      catId = "";
      categoryIds.set(category.name, "");
    } else {
      const created = await api.post(`/guilds/${guildId}/channels`, {
        name: category.name,
        type: 4,
      });
      catId = created.id;
      categoryIds.set(category.name, catId);
      existingChannels.push({ ...created, name: category.name, type: 4 });
    }

    for (const ch of category.channels) {
      const type = CHANNEL_TYPES[ch.type];
      const matches = existingChannels.filter((c) => c.type === type && c.name === ch.name);
      const existing =
        matches.find((c) => c.parent_id === catId) ??
        matches.find((c) => !c.parent_id) ??
        matches[0];

      let channelId: string;
      let action: "created" | "kept";
      if (existing) {
        channelId = existing.id;
        action = "kept";
      } else {
        action = "created";
        if (ctx.dryRun) {
          channelId = "";
        } else {
          const payload: Record<string, any> = {
            name: ch.name,
            type,
            ...(catId ? { parent_id: catId } : {}),
            ...(ch.topic ? { topic: ch.topic } : {}),
          };
          if (ch.type === "forum" && ch.tags) {
            payload.available_tags = ch.tags.map((name) => ({ name }));
          }
          if (ch.readOnly) {
            payload.permission_overwrites = [
              { id: guildId, type: 0, allow: "0", deny: READ_ONLY_DENY },
              { id: ctx.botUserId, type: 1, allow: READ_ONLY_DENY, deny: "0" },
            ];
          }
          const created = await api.post(`/guilds/${guildId}/channels`, payload);
          channelId = created.id;
          existingChannels.push({ ...created, name: ch.name, type, parent_id: catId });
        }
      }
      channelIds.set(ch.key, channelId);

      // 3. Webhooks.
      if (ch.webhook) {
        let url: string | null = null;
        if (channelId) {
          const hooks: any[] = (await api.get(`/channels/${channelId}/webhooks`)) ?? [];
          const owned = hooks.find(
            (w) =>
              w.name === WEBHOOK_NAME &&
              w.token &&
              (w.user?.id === ctx.botUserId || (ctx.appId && w.application_id === ctx.appId)),
          );
          if (owned) {
            url = `https://discord.com/api/webhooks/${owned.id}/${owned.token}`;
          } else if (!ctx.dryRun) {
            const created = await api.post(`/channels/${channelId}/webhooks`, {
              name: WEBHOOK_NAME,
            });
            url = `https://discord.com/api/webhooks/${created.id}/${created.token}`;
          }
        }
        if (url) webhookUrls.set(ch.key, url);
      }

      summary.push({ key: ch.key, id: channelId, action, webhook: Boolean(ch.webhook) });
    }
  }

  // 3b. Discord sidebar order: categories first-to-last, channels within each.
  if (!ctx.dryRun) {
    const positions: Array<{ id: string; position: number }> = [];
    const moves: Array<{ id: string; parent_id: string | null }> = [];
    const managedCatIds = new Set(
      layout.categories.map((category) => categoryIds.get(category.name)).filter(Boolean),
    );
    const unmanagedCats = existingChannels.filter(
      (c) => c.type === 4 && !managedCatIds.has(c.id),
    );
    layout.categories.forEach((category, categoryIndex) => {
      const catId = categoryIds.get(category.name);
      const isLastCategory = categoryIndex === layout.categories.length - 1;
      const categoryPosition = isLastCategory
        ? categoryIndex + unmanagedCats.length
        : categoryIndex;
      if (catId) positions.push({ id: catId, position: categoryPosition });
      category.channels.forEach((ch, channelIndex) => {
        const channelId = channelIds.get(ch.key);
        if (!channelId) return;
        positions.push({ id: channelId, position: channelIndex });
        const current = existingChannels.find((c) => c.id === channelId);
        if (current && (current.parent_id ?? null) !== (catId || null)) {
          moves.push({ id: channelId, parent_id: catId || null });
        }
      });
    });
    // Keep unmanaged categories (e.g. Discord defaults) just before the last category.
    unmanagedCats.forEach((c, i) => {
      positions.push({ id: c.id, position: layout.categories.length - 1 + i });
    });
    // Discord's bulk position endpoint rejects parent changes, so move first.
    for (const move of moves) {
      await api.patch(`/channels/${move.id}`, { parent_id: move.parent_id });
    }
    const needsReorder = positions.some((desired) => {
      const current = existingChannels.find((c) => c.id === desired.id);
      return !current || current.position !== desired.position;
    });
    if (positions.length && (needsReorder || moves.length)) {
      await api.patch(`/guilds/${guildId}/channels`, positions);
    }
  }

  // 4. Guild slash commands: one bulk overwrite.
  if (!ctx.dryRun) {
    await api.put(
      `/applications/${ctx.appId}/guilds/${guildId}/commands`,
      buildCommands(commands),
    );
  }

  if (ctx.dryRun) return summary;

  // 5. Files.
  const channelsPath = path.join(ctx.configDir, "channels.json");
  const existingBindings = (await readJson<Record<string, any>>(channelsPath)) ?? {};
  for (const category of layout.categories) {
    if (category.name !== "TALK") continue;
    for (const ch of category.channels) {
      const id = channelIds.get(ch.key);
      if (!id || !ch.binding) continue;
      existingBindings[id] = { key: ch.key, ...ch.binding };
    }
  }
  await writeFile0600(channelsPath, JSON.stringify(existingBindings, null, 2) + "\n");

  const webhookLines: string[] = [];
  for (const category of layout.categories) {
    for (const ch of category.channels) {
      const url = webhookUrls.get(ch.key);
      if (ch.webhook && url) webhookLines.push(`${webhookEnvName(ch.key)}=${url}`);
    }
  }
  await writeFile0600(
    path.join(ctx.configDir, "webhooks.env"),
    webhookLines.join("\n") + (webhookLines.length ? "\n" : ""),
  );

  const accessPath = path.join(ctx.configDir, "access.json");
  const existingAccess = (await readJson<{ owner?: string; channels?: string[] }>(accessPath)) ?? {};
  let owner = existingAccess.owner;
  if (!owner) {
    const legacyPath =
      ctx.legacyAccessPath ??
      path.join(os.homedir(), ".claude", "channels", "discord", "access.json");
    const legacy = await readJson<{ allowFrom?: string[] }>(legacyPath);
    owner = legacy?.allowFrom?.[0];
  }
  try {
    const st = await fs.stat(accessPath);
    if (st.isFile()) {
      const backup = `${accessPath}.bak-${new Date().toISOString().replace(/[:.]/g, "-")}`;
      await fs.copyFile(accessPath, backup);
      await fs.chmod(backup, 0o600);
    }
  } catch {
    // No previous access.json to back up.
  }
  const accessChannels = [...(existingAccess.channels ?? [])];
  for (const category of layout.categories) {
    if (!["TALK", "CONTROL", "LATER"].includes(category.name)) continue;
    for (const ch of category.channels) {
      const id = channelIds.get(ch.key);
      if (id && !accessChannels.includes(id)) accessChannels.push(id);
    }
  }
  const access: Record<string, any> = { ...existingAccess, channels: accessChannels };
  if (owner) access.owner = owner;
  await writeFile0600(accessPath, JSON.stringify(access, null, 2) + "\n");

  await writeFile0600(path.join(ctx.stateDir, "guild-id"), guildId);
  return summary;
}

async function readToken(configDir: string): Promise<string> {
  const raw = await fs.readFile(path.join(configDir, ".env"), "utf8");
  for (const line of raw.split("\n")) {
    const m = line.match(/^\s*DISCORD_BOT_TOKEN\s*=\s*(.*?)\s*$/);
    if (m) {
      return m[1].replace(/^(['"])(.*)\1$/, "$2");
    }
  }
  throw new Error(`DISCORD_BOT_TOKEN not found in ${path.join(configDir, ".env")}`);
}

function printTable(rows: SummaryRow[]): void {
  const headers = ["key", "id", "action", "webhook"];
  const widths = headers.map((h, i) =>
    Math.max(h.length, ...rows.map((r) => String(Object.values(r)[i]).length)),
  );
  const fmt = (vals: string[]) => vals.map((v, i) => v.padEnd(widths[i])).join("  ");
  console.log(fmt(headers));
  console.log(widths.map((w) => "-".repeat(w)).join("  "));
  for (const r of rows) console.log(fmt(headers.map((h) => String((r as any)[h]))));
}

export function pickNewGuild(
  baselineIds: string[],
  current: { id: string; name: string }[],
): { id: string } | null | "ambiguous" {
  const baseline = new Set(baselineIds);
  const added = current.filter((g) => !baseline.has(g.id));
  if (added.length === 0) return null;
  if (added.length === 1) return { id: added[0].id };
  return "ambiguous";
}

async function main(): Promise<void> {
  const args = process.argv.slice(2);
  let guildId: string | undefined;
  let dryRun = false;
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--guild") guildId = args[++i];
    else if (args[i] === "--dry-run") dryRun = true;
  }

  const configDir = envDir("JARVIS_CONFIG_DIR", ".config/jarvis");
  const stateDir = envDir("JARVIS_STATE_DIR", ".local/state/jarvis");
  const token = await readToken(configDir);
  const { REST } = await import("discord.js");
  const rest = new REST({ version: "10" }).setToken(token);
  const api: Api = {
    get: (p) => rest.get(p) as Promise<any>,
    post: (p, body) => rest.post(p, { body }) as Promise<any>,
    patch: (p, body) => rest.patch(p, { body }) as Promise<any>,
    put: (p, body) => rest.put(p, { body }) as Promise<any>,
  };

  const app: any = await api.get("/oauth2/applications/@me");
  const me: any = await api.get("/users/@me");
  const ctx: SetupCtx = {
    appId: String(app.id),
    botUserId: String(me.id),
    configDir,
    stateDir,
    dryRun,
  };

  if (!guildId) {
    console.log(
      `https://discord.com/oauth2/authorize?client_id=${ctx.appId}&scope=bot%20applications.commands&permissions=8`,
    );
    const baselineGuilds: { id: string; name: string }[] =
      (await api.get("/users/@me/guilds")) ?? [];
    const baselineIds = baselineGuilds.map((g) => String(g.id));
    const listed = baselineGuilds.length
      ? baselineGuilds.map((g) => `${g.name}:${g.id}`).join(", ")
      : "(none)";
    console.log(`bot is already in: ${listed} (pass --guild <id> to reuse one)`);
    const deadline = Date.now() + 10 * 60 * 1000;
    for (;;) {
      const guilds: { id: string; name: string }[] = (await api.get("/users/@me/guilds")) ?? [];
      const pick = pickNewGuild(baselineIds, guilds);
      if (pick && pick !== "ambiguous") {
        guildId = pick.id;
        break;
      }
      if (Date.now() >= deadline) {
        if (pick === "ambiguous") {
          const baseline = new Set(baselineIds);
          const added = guilds.filter((g) => !baseline.has(g.id));
          throw new Error(
            `Ambiguous guild choice (${added.map((g) => `${g.name}:${g.id}`).join(", ")}); pass --guild <id>.`,
          );
        }
        throw new Error("No new guild found within 10 minutes.");
      }
      await new Promise((r) => setTimeout(r, 5000));
    }
  }

  const layout = (await readJson<Layout>(path.join(import.meta.dir, "server-layout.json")))!;
  const commandsDoc = (await readJson<{ commands: CommandDef[] }>(
    path.join(import.meta.dir, "commands.json"),
  ))!;
  if (!layout || !commandsDoc) throw new Error("Missing server-layout.json or commands.json");

  const summary = await applyLayout(api, guildId, layout, commandsDoc.commands, ctx);
  printTable(summary);
}

if (import.meta.main) {
  main().catch((err) => {
    console.error(err instanceof Error ? err.message : err);
    process.exit(1);
  });
}
