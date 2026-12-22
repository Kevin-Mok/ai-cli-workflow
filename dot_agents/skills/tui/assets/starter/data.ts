export type Item = { id: string; name: string; status: "ok" | "failed"; detail: string }
export type Load = () => Promise<Item[]>

// Replace with the real source. The UI, --json and --plain all read this one function.
export const load: Load = async () => [
  { id: "1", name: "api", status: "ok", detail: "Listening on :8080" },
  { id: "2", name: "worker", status: "failed", detail: "Exit code 137" },
  { id: "3", name: "web", status: "ok", detail: "Listening on :3000" },
]
