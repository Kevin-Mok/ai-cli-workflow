import { load } from "./data.ts"

const HELP = `Usage: bun cli.ts [--json | --plain | --help]
  (no flag)  open the TUI; prints --plain when stdin or stdout is not a terminal
  --json     print the data as JSON
  --plain    print the data as tab-separated text`

const args = process.argv.slice(2)
const unknown = args.find((arg) => !["--json", "--plain", "--help"].includes(arg))
if (unknown) {
  console.error(`Unknown option ${unknown}\n${HELP}`)
  process.exitCode = 2
} else if (args.includes("--help")) console.log(HELP)
else if (args.includes("--json")) console.log(JSON.stringify(await load(), null, 2))
else if (args.includes("--plain") || !process.stdout.isTTY || !process.stdin.isTTY)
  for (const item of await load()) console.log([item.name, item.status, item.detail].join("\t"))
else {
  // One dynamic import: the commands above never load the native renderer, and
  // importing core and react in parallel crashes at startup on some Bun versions.
  const { runTui } = await import("./tui.tsx")
  await runTui(load)
}
