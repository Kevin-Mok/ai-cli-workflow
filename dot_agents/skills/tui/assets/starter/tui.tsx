import { createCliRenderer } from "@opentui/core"
import { createRoot } from "@opentui/react"
import { App } from "./app.tsx"
import type { Load } from "./data.ts"

export async function runTui(load: Load) {
  const renderer = await createCliRenderer() // Ctrl+C and signals already restore the terminal
  createRoot(renderer).render(<App load={load} onQuit={() => renderer.destroy()} />)
  await renderer.closed
}
