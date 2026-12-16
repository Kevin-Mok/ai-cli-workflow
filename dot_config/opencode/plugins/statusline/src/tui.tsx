// Codex-style statusline for the OpenCode footers.
// Session footer: model/variant, dir, branch, token totals, context used,
// context remaining, context window size. Home footer: model/dir/branch.
// Both footers: the selected provider's usage (5h / weekly), served by the
// server part over RPC so no credential ever reaches the TUI.
// Every accessor is guarded: a missing field hides a segment, never the footer.
import { Plugin } from "@opencode/plugin/tui"
import type { JSX } from "solid-js"
import { createEffect, createMemo, createSignal, For } from "solid-js"
import { StatuslineRpc, type UsageSnapshot } from "./rpc"

/** Percentage at which a usage window turns red. */
const QUOTA_WARN_PERCENT = 80

type Seg = { label: string; value: string; color: string }

type TokenCounts = {
  input: number
  output: number
  reasoning: number
  cache: { read: number; write: number }
}

const nf = new Intl.NumberFormat("en-US")

function safe<T>(fn: () => T): T | undefined {
  try {
    return fn()
  } catch {
    return undefined
  }
}

function compact(n: number): string {
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1).replace(/\.0$/, "") + "M"
  if (n >= 1_000) return (n / 1_000).toFixed(1).replace(/\.0$/, "") + "k"
  return String(n)
}

export default Plugin.define({
  id: "statusline.cli",
  async setup(context) {
    const theme = context.theme
    const colors = {
      quota: theme.text.muted,
      model: theme.semantic?.success ?? theme.text.primary,
      dir: theme.text.base,
      branch: theme.semantic?.info ?? theme.text.base,
      tokens: theme.text.muted,
      used: theme.text.muted,
      window: theme.text.muted,
    }

    // Location-only segments: safe on any route.
    const baseSegments = createMemo<Seg[], Seg[]>(() => {
      const segs: Seg[] = []
      const selected = safe(() => context.ui.model.current())
      if (selected) {
        const variant = safe(() => selected.variant)
        const name = "name" in selected ? String(selected.name) : `${selected.providerID}/${selected.modelID}`
        segs.push({ label: "", value: variant ? `${name} (${variant})` : name, color: colors.model })
      }
      const location = safe(() => context.location)
      const dir = location && safe(() => context.ui.format.path(location.directory))
      if (dir) segs.push({ label: "", value: dir, color: colors.dir })
      const branch = location && safe(() => context.data.location.vcs.info(location)?.branch.current)
      if (branch) segs.push({ label: "", value: branch, color: colors.branch })
      return segs
    })

    const modelLimit = createMemo(() => {
      const selected = safe(() => context.ui.model.current())
      const location = safe(() => context.location)
      if (!selected || !location) return undefined
      const list = safe(() => context.data.location.model.list(location)) ?? []
      const model = list.find(
        (m) =>
          m.providerID === selected.providerID &&
          (m.id === selected.modelID || ("id" in selected && m.id === String(selected.id)))
      )
      const limit = model?.limit?.context
      return typeof limit === "number" ? limit : undefined
    })

    // Session-derived segments for one session ID.
    const sessionSegments = createMemo<Seg[], Seg[]>(() => {
      const router = safe(() => context.ui.router.current())
      if (router?.type !== "session" || !router.sessionID) return []
      const sessionID = router.sessionID
      const segs: Seg[] = []

      // list() is the reactive read; sync() only refreshes (returns a Promise).
      const raw = safe(() => context.data.session.message.list(sessionID))
      // Messages carry type ("user" | "assistant" | ...), not role.
      const messages: Array<{ type: string; tokens?: TokenCounts }> = Array.isArray(raw) ? raw : []
      const counted = messages.filter((m) => m.type === "assistant" && m.tokens)
      if (counted.length === 0) return segs

      // Session totals: sum every assistant message.
      const total = { input: 0, output: 0 }
      for (const m of counted) {
        total.input += m.tokens!.input + m.tokens!.cache.read + m.tokens!.cache.write
        total.output += m.tokens!.output + m.tokens!.reasoning
      }
      segs.push({
        label: "",
        value: `in ${nf.format(total.input)} out ${nf.format(total.output)}`,
        color: colors.tokens,
      })

      // Context used: last assistant message, matching the built-in context line.
      const tokens = counted[counted.length - 1].tokens!
      const used = tokens.input + tokens.output + tokens.reasoning + tokens.cache.read + tokens.cache.write
      segs.push({ label: "ctx", value: compact(used), color: colors.used })
      const limit = modelLimit()
      if (limit) {
        const percent = Math.min(100, Math.round((used / limit) * 100))
        segs.push({
          label: "left",
          value: `${100 - percent}%`,
          color: percent >= 80 ? (theme.semantic?.error ?? colors.used) : colors.used,
        })
        segs.push({ label: "of", value: compact(limit), color: colors.window })
      }
      return segs
    })

    // Provider quota, refetched whenever the selected model's provider changes
    // so switching models swaps the segments. Errors just hide them. A failed
    // pull keeps the last good snapshot and retries with backoff, because the
    // first call can race the server plugin reloading (for example right after
    // `chezmoi apply`) and `refreshed` only arrives once a fetch succeeded.
    // A provider with no quota source is not retried; its retry loop is dropped.
    const providerID = createMemo(() => safe(() => context.ui.model.current()?.providerID))
    const quota = context.client.rpc(StatuslineRpc)
    const [snapshot, setSnapshot] = createSignal<UsageSnapshot | undefined>(undefined)
    const PULL_RETRY_MIN_MS = 5_000
    const PULL_RETRY_MAX_MS = 60_000
    let retryDelay = PULL_RETRY_MIN_MS
    const pull = async (id: string, maxAgeMs: number): Promise<void> => {
      // A late answer for a provider the user already left is dropped.
      const stale = () => providerID() !== id
      try {
        const next = (await quota.get({ providerID: id, maxAgeMs })) as unknown as UsageSnapshot
        if (stale() || next.providerID !== id) return
        retryDelay = PULL_RETRY_MIN_MS
        setSnapshot(next)
      } catch (error) {
        if (stale() || String(JSON.stringify(error ?? "")).includes("no_credentials")) return
        console.error("[statusline] quota pull failed, retrying:", error)
        await new Promise((resolve) => setTimeout(resolve, retryDelay))
        retryDelay = Math.min(retryDelay * 2, PULL_RETRY_MAX_MS)
        void pull(id, maxAgeMs)
      }
    }
    createEffect(() => {
      const id = providerID()
      setSnapshot(undefined)
      if (id) void pull(id, 60_000)
    })
    // The server pushes after each refresh; only the selected provider's counts.
    const unsubscribe = quota.events.on("refreshed", (event) => {
      const next = event.data as unknown as UsageSnapshot
      if (next.providerID === providerID()) setSnapshot(next)
    })

    const quotaSegments = createMemo<Seg[], Seg[]>(() => {
      const current = snapshot()
      if (!current || current.providerID !== providerID()) return []
      const segs: Seg[] = []
      const color = (pct: number) => (pct >= QUOTA_WARN_PERCENT ? (theme.semantic?.error ?? colors.quota) : colors.quota)
      if (current.fiveHour) segs.push({ label: "5h", value: `${current.fiveHour.percentage}%`, color: color(current.fiveHour.percentage) })
      if (current.weekly) segs.push({ label: "wk", value: `${current.weekly.percentage}%`, color: color(current.weekly.percentage) })
      return segs
    })

    const Line = (props: { sessionID?: string }): JSX.Element => {
      const segs = createMemo<Seg[], Seg[]>(() => {
        const extra = props.sessionID ? sessionSegments() : []
        return [...baseSegments(), ...extra, ...quotaSegments()]
      })
      return (
        <box width="100%" flexShrink={0}>
          <text fg={theme.text.muted}>
            <For each={segs()}>{(s, i) => (i() > 0 ? ` │ ` : "") + (s.label ? `${s.label} ` : "") + s.value}</For>
          </text>
        </box>
      )
    }

    const slots = [
      context.ui.slot({
        append: "prompt.footer.status",
        render: (input) => <Line sessionID={input?.sessionID} />,
      }),
      context.ui.slot({
        append: "home.footer.status",
        render: () => <Line />,
      }),
    ]

    return () => {
      unsubscribe()
      for (const slot of slots) {
        const remove = (slot as { remove?: () => void }).remove
        if (typeof remove === "function") remove.call(slot)
      }
    }
  },
})
