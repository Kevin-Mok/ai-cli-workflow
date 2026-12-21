// Import legacy twitter-cap-bot guild data into Jarvis state without tokens.
import { homedir } from "node:os";
import { join } from "node:path";
import { defaultCapStateRoot, migrateLegacyDir, type MigrationEntry } from "./cap-store";

export function capStateRoot(stateDir?: string): string {
  return defaultCapStateRoot(
    stateDir ?? process.env.JARVIS_STATE_DIR ?? join(homedir(), ".local", "state", "jarvis"),
  );
}

function usage(): string {
  return [
    "Usage: bun cap-migrate.ts --from <legacy twitter-cap-bot dir> [options]",
    "",
    "Options:",
    "  --from <dir>       Legacy bot directory (or its guild_data directory).",
    "  --to <dir>         Destination twitter-cap state root.",
    "                     Defaults to $JARVIS_STATE_DIR/twitter-cap.",
    "  --force            Replace destination guilds that already exist.",
    "  --json             Print machine-readable results.",
    "  -h, --help         Show this help.",
    "",
    "Legacy files are read only. Bot tokens are never copied.",
  ].join("\n");
}

export function parseArgs(argv: string[]): {
  from: string;
  to: string;
  force: boolean;
  json: boolean;
  help: boolean;
} {
  const args = { from: "", to: capStateRoot(), force: false, json: false, help: false };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i]!;
    if (arg === "--from" || arg === "--to") {
      const value = argv[++i];
      if (!value || value.startsWith("--")) throw new Error(`${arg} needs a directory`);
      if (arg === "--from") args.from = value;
      else args.to = value;
    } else if (arg.startsWith("--from=")) {
      args.from = arg.slice("--from=".length);
    } else if (arg.startsWith("--to=")) {
      args.to = arg.slice("--to=".length);
    } else if (arg === "--force") {
      args.force = true;
    } else if (arg === "--json") {
      args.json = true;
    } else if (arg === "-h" || arg === "--help") {
      args.help = true;
    } else {
      throw new Error(`Unknown argument: ${arg}`);
    }
  }
  if (!args.help && !args.from) throw new Error("--from is required");
  return args;
}

export function migrationSummary(entries: MigrationEntry[]): string[] {
  return entries.map((entry) => {
    if (entry.status === "migrated") return `migrated ${entry.guildId}`;
    if (entry.status === "skipped") return `skipped ${entry.guildId} (already exists; use --force)`;
    return `invalid ${entry.guildId}: ${entry.error ?? "unknown error"}`;
  });
}

export function runMigration(argv: string[] = process.argv.slice(2)): {
  entries: MigrationEntry[];
  failed: boolean;
} {
  const args = parseArgs(argv);
  if (args.help) {
    console.log(usage());
    return { entries: [], failed: false };
  }
  const entries = migrateLegacyDir({
    from: args.from,
    to: args.to,
    force: args.force,
    log: args.json ? undefined : (message) => console.log(message),
  });
  const failed = entries.some((entry) => entry.status === "invalid");
  if (args.json) {
    console.log(JSON.stringify({ to: args.to, entries }, null, 2));
  } else {
    for (const line of migrationSummary(entries)) console.log(line);
    const migrated = entries.filter((entry) => entry.status === "migrated").length;
    console.log(`${migrated} guild(s) migrated to ${args.to}`);
  }
  return { entries, failed };
}

if (import.meta.main) {
  try {
    const { failed } = runMigration();
    process.exit(failed ? 1 : 0);
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(2);
  }
}
