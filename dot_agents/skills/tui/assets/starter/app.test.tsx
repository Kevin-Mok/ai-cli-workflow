import { afterEach, expect, test } from "bun:test"
import { testRender } from "@opentui/react/test-utils"
import { act } from "react"
import { App } from "./app.tsx"
import type { Item, Load } from "./data.ts"

const items: Item[] = [
  { id: "1", name: "api", status: "ok", detail: "up" },
  { id: "2", name: "worker", status: "failed", detail: "exit 137" },
]
let setup: Awaited<ReturnType<typeof testRender>> | undefined
afterEach(() => setup?.renderer.destroy()) // not inside act(): destroy() calls act() itself

async function open(load: Load = async () => items, size = { width: 100, height: 20 }) {
  let quits = 0
  await act(async () => {
    setup = await testRender(<App load={load} onQuit={() => quits++} />, size)
  })
  const app = setup!
  const frame = async () => {
    await act(async () => app.renderOnce())
    return app.captureCharFrame()
  }
  const press = async (...keys: string[]) => {
    for (const key of keys) {
      await act(async () => {
        key === "escape" ? app.mockInput.pressEscape() : app.mockInput.pressKey(key)
        await Bun.sleep(60) // a lone Esc is held briefly in case it starts a sequence
      })
      await frame()
    }
    return frame()
  }
  await frame()
  return { app, frame, press, quits: () => quits }
}

test("lists items and shows the detail of the selected one", async () => {
  const { frame, press } = await open()
  expect(await frame()).toContain("[fail] worker")
  expect(await frame()).not.toContain("exit 137")
  expect(await press("j")).toContain("exit 137")
})

test("filter takes letters that are shortcuts elsewhere, esc clears it", async () => {
  const { press, quits } = await open()
  expect(await press("/", "q")).toContain('Nothing matches "q"')
  expect(quits()).toBe(0)
  expect(await press("escape")).toContain("Services 2/2")
  await press("q")
  expect(quits()).toBe(1)
})

test("reload keeps the selected item when the order changes", async () => {
  let rows = items
  const { press } = await open(async () => rows)
  await press("j")
  rows = [...items].reverse()
  expect(await press("r")).toContain("exit 137")
})

test("a failed load says what to do", async () => {
  const { frame } = await open(async () => { throw new Error("offline") })
  expect(await frame()).toContain("Load failed: offline. Press r to retry.")
})

test("resize drops the detail pane, then asks for more room", async () => {
  const { app, frame } = await open()
  await act(async () => app.resize(60, 20))
  expect(await frame()).toContain("worker")
  expect(await frame()).not.toContain("┌")
  await act(async () => app.resize(30, 8))
  expect(await frame()).toContain("Need 40x10")
})
