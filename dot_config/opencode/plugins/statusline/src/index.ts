// Server part of the statusline plugin. All rendering lives in ./tui.
// The TUI stays credential-free: this side owns the Z.ai key, fetches the
// Coding Plan quota and serves it over RPC (see ./rpc).
import { Plugin } from "@opencode/plugin"
import { parseQuota, QuotaError } from "./quota"
import { StatuslineRpc, type UsageSnapshot } from "./rpc"

const QUOTA_URL = "https://api.z.ai/api/monitor/usage/quota/limit"
const INTEGRATION_ID = "zai-coding-plan"
/** Minimum age before event-triggered background refreshes fetch again. */
const REFRESH_MIN_AGE_MS = 30_000
/** Guaranteed refresh floor covering usage that never fires local events. */
const DRIFT_INTERVAL_MS = 5 * 60_000
const FETCH_TIMEOUT_MS = 10_000

class NoCredentialsError extends Error {}

const explain = (error: unknown): string => (error instanceof Error ? error.message : String(error))

// Env names follow OpenCode's integration methods (ZHIPU_API_KEY); ZAI_API_KEY kept for compatibility.
async function resolveKey(ctx: Plugin.Context): Promise<string | undefined> {
  try {
    const connection = await ctx.integration.connection.active(INTEGRATION_ID)
    if (connection) {
      const credential = await ctx.integration.connection.resolve(connection)
      if (credential && credential.type === "key" && typeof credential.key === "string" && credential.key) {
        return credential.key
      }
    }
  } catch {
    // Integration unavailable: fall through to the environment.
  }
  return process.env.ZHIPU_API_KEY || process.env.ZAI_API_KEY || undefined
}

export default Plugin.define({
  id: "statusline.server",
  async setup(ctx) {
    let cache: { snapshot: UsageSnapshot; at: number } | undefined
    let inflight: Promise<UsageSnapshot> | undefined

    // Deduplicates concurrent fetches so a burst of get() calls hits the API once.
    const refresh = async (): Promise<UsageSnapshot> => {
      if (!inflight) {
        inflight = (async () => {
          const key = await resolveKey(ctx)
          if (!key) throw new NoCredentialsError(`No ${INTEGRATION_ID} credential configured.`)
          const response = await fetch(QUOTA_URL, {
            headers: { Authorization: key, "Accept-Language": "en-US,en" },
            signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
          })
          if (!response.ok) throw new QuotaError(`Quota request failed with HTTP ${response.status}.`)
          const snapshot = parseQuota(await response.json(), Date.now())
          cache = { snapshot, at: Date.now() }
          await registration.events.emit("refreshed", snapshot)
          return snapshot
        })()
      }
      try {
        return await inflight
      } finally {
        inflight = undefined
      }
    }

    const registration = await ctx.rpc.register(StatuslineRpc, {
      get: async (input, context) => {
        const raw = (input ?? {}) as { maxAgeMs?: unknown }
        const maxAgeMs =
          typeof raw.maxAgeMs === "number" && Number.isFinite(raw.maxAgeMs) && raw.maxAgeMs >= 0 ? raw.maxAgeMs : 60_000
        try {
          if (cache && Date.now() - cache.at <= maxAgeMs) return cache.snapshot
          return await refresh()
        } catch (error) {
          const message = explain(error)
          if (error instanceof NoCredentialsError) return context.error("no_credentials", message, { message })
          return context.error("unavailable", message, { message })
        }
      },
    })

    const refreshIfStale = () => {
      if (!cache || Date.now() - cache.at > REFRESH_MIN_AGE_MS) void refresh().catch(() => {})
    }

    // Usage moves while sessions run, so refresh whenever they report or go idle.
    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          if (event.type === "session.usage.updated" || event.type === "session.idle") refreshIfStale()
        }
      } catch {
        // Subscription ended during shutdown.
      }
    })()

    const driftTimer = setInterval(refreshIfStale, DRIFT_INTERVAL_MS)

    // Prime the badge; a user without Z.ai configured simply sees no quota segment.
    void refresh().catch((error) => console.error(`[statusline] initial quota fetch failed: ${explain(error)}`))

    return () => {
      clearInterval(driftTimer)
      controller.abort()
    }
  },
})
