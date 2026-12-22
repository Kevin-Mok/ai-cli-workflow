import type { SelectOption } from "@opentui/core"
import { useKeyboard, useTerminalDimensions } from "@opentui/react"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"
import type { Item, Load } from "./data.ts"
import { makeTheme } from "./theme.ts"

type Mode = "list" | "filter" | "help"
const HELP = ["up/down j/k  move", "/            filter", "r            reload", "esc          back, clear filter", "q            quit"]

export function App({ load, onQuit }: { load: Load; onQuit: () => void }) {
  const theme = useMemo(() => makeTheme(), [])
  const { width, height } = useTerminalDimensions()
  const [items, setItems] = useState<Item[]>([])
  const [state, setState] = useState<"loading" | "ready" | "error">("loading")
  const [error, setError] = useState("")
  const [mode, setMode] = useState<Mode>("list")
  const [query, setQuery] = useState("")
  const [selectedId, setSelectedId] = useState<string>()
  const request = useRef(0)

  const reload = useCallback(async () => {
    const id = ++request.current
    setState("loading")
    try {
      const next = await load()
      if (id !== request.current) return // a newer reload won
      setItems(next)
      setState("ready")
    } catch (cause) {
      if (id !== request.current) return
      setError(cause instanceof Error ? cause.message : String(cause))
      setState("error")
    }
  }, [load])

  useEffect(() => {
    void reload()
    return () => void request.current++
  }, [reload])

  const visible = items.filter((item) => item.name.toLowerCase().includes(query.toLowerCase()))
  // Selection follows the id, so a reload or filter does not move it to another row.
  const index = Math.max(0, visible.findIndex((item) => item.id === selectedId))
  const current = visible[index]

  useKeyboard((key) => {
    if (key.name === "escape") {
      if (mode !== "help") setQuery("")
      setMode("list")
      return
    }
    if (mode === "filter") return // letters belong to the input
    if (key.name === "q") onQuit()
    else if (key.sequence === "?") setMode(mode === "help" ? "list" : "help")
    else if (mode === "help") return
    else if (key.name === "r") void reload()
    else if (key.sequence === "/") {
      key.preventDefault() // otherwise the input receives the slash
      setMode("filter")
    }
  })

  if (width < 40 || height < 10) return <text fg={theme.fg}>Need 40x10, have {`${width}x${height}`}. q quit</text>

  const wide = width >= 80
  const options: SelectOption[] = visible.map((item) => ({
    name: `${item.status === "ok" ? "[ok]  " : "[fail]"} ${item.name}`,
    description: item.detail,
  }))
  const footer = { list: "j/k move  / filter  r reload  ? help  q quit", filter: "enter apply  esc clear", help: "esc close  q quit" }[mode]
  const message =
    state === "error" ? `Load failed: ${error}. Press r to retry.`
    : items.length === 0 ? (state === "loading" ? "Loading..." : "No services yet.")
    : visible.length === 0 ? `Nothing matches "${query}". Press esc to clear.`
    : ""

  return (
    <box style={{ width: "100%", height: "100%", flexDirection: "column" }}>
      <text fg={theme.accent}>{`Services ${visible.length}/${items.length}${state === "loading" ? "  loading..." : ""}`}</text>
      {mode === "filter" || query ? (
        <box style={{ height: 1, flexDirection: "row" }}>
          <text fg={theme.dim}>/ </text>
          <input
            style={{ flexGrow: 1 }}
            value={query}
            focused={mode === "filter"}
            textColor={theme.fg}
            cursorColor={theme.fg}
            onInput={setQuery}
            onSubmit={() => setMode("list")}
          />
        </box>
      ) : null}
      {mode === "help" ? (
        <box title="Help" borderColor={theme.accent} style={{ border: true, flexGrow: 1, flexDirection: "column" }}>
          {HELP.map((line) => <text key={line} fg={theme.fg}>{line}</text>)}
        </box>
      ) : message ? (
        <text style={{ flexGrow: 1 }} fg={state === "error" ? theme.error : theme.dim}>{message}</text>
      ) : (
        <box style={{ flexGrow: 1, flexDirection: "row" }}>
          <select
            style={{ width: wide ? "40%" : "100%", height: "100%" }}
            focused={mode === "list"}
            options={options}
            selectedIndex={index}
            showDescription={!wide}
            onChange={(next) => setSelectedId(visible[next]?.id)}
            textColor={theme.fg}
            focusedTextColor={theme.fg}
            selectedTextColor={theme.accent}
            descriptionColor={theme.dim}
            selectedDescriptionColor={theme.dim}
            backgroundColor={theme.clear}
            focusedBackgroundColor={theme.clear}
            selectedBackgroundColor={theme.clear}
          />
          {wide && current ? (
            <box title={current.name} borderColor={theme.dim} style={{ border: true, flexGrow: 1, flexDirection: "column" }}>
              <text fg={current.status === "ok" ? theme.ok : theme.error}>{current.status}</text>
              <text fg={theme.fg}>{current.detail}</text>
            </box>
          ) : null}
        </box>
      )}
      <text fg={theme.dim}>{footer}</text>
    </box>
  )
}
