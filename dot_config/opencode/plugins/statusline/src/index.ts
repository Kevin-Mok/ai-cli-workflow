// Server part of the statusline plugin. All rendering lives in ./tui.
// The TUI stays credential-free: this side owns the provider keys, fetches each
// provider's quota and serves it over RPC (see ./rpc).
import { Plugin } from "@opencode/plugin"
import { parseGoUsage, parseQuota, quotaSource, QuotaError, type QuotaSource } from "./quota"
import { StatuslineRpc, type UsageSnapshot } from "./rpc"

const ZAI_QUOTA_URL = "https://api.z.ai/api/monitor/usage/quota/limit"
const ZAI_INTEGRATION_ID = "zai-coding-plan"
const GO_USAGE_URL = "https://opencode.ai/zen/go/v1/usage"
// Cloudflare in front of the usage endpoint rejects requests without an OpenCode-like agent.
const GO_USER_AGENT = "opencode/2.5.1"
/** Minimum age before event-triggered background refreshes fetch again. */
const REFRESH_MIN_AGE_MS = 30_000
/** Guaranteed refresh floor covering usage that never fires local events. */
const DRIFT_INTERVAL_MS = 5 * 60_000
const FETCH_TIMEOUT_MS = 10_000

class NoCredentialsError extends Error {}

const explain = (error: unknown): string => (error instanceof Error ? error.message : String(error))

// Resolves the key of the active connection of an integration. OpenCode Go stores
// its bearer token in `access`, the Z.ai integration in `key`; the value is never logged.
async function resolveIntegrationKey(ctx: Plugin.Context, integrationID: string): Promise<string | undefined> {
  try {
    const connection = await ctx.integration.connection.active(integrationID)
    if (connection) {
      const credential = (await ctx.integration.connection.resolve(connection)) as
        | { type?: unknown; key?: unknown; access?: unknown }
        | undefined
      const secret = [credential?.key, credential?.access].find((value) => typeof value === "string" && value)
      if (secret) return secret
      if (credential) console.warn(`[statusline] ${integrationID} credential type "${credential.type}" has no usable key`)
    }
  } catch {
    // Integration unavailable: fall through to the environment.
  }
  return undefined
}

type Fetcher = {
  integrationID: string
  key: (ctx: Plugin.Context) => Promise<string | undefined>
  run: (key: string) => Promise<Response>
  parse: typeof parseQuota
}

const FETCHERS: Record<QuotaSource, Fetcher> = {
  zai: {
    integrationID: ZAI_INTEGRATION_ID,
    // Env names follow OpenCode's integration methods (ZHIPU_API_KEY); ZAI_API_KEY kept for compatibility.
    key: async (ctx) => (await resolveIntegrationKey(ctx, ZAI_INTEGRATION_ID)) ?? process.env.ZHIPU_API_KEY ?? process.env.ZAI_API_KEY,
    run: (key) =>
      fetch(ZAI_QUOTA_URL, {
        headers: { Authorization: key, "Accept-Language": "en-US,en" },
        signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
      }),
    parse: parseQuota,
  },
  go: {
    integrationID: "opencode",
    key: (ctx) => resolveIntegrationKey(ctx, "opencode"),
    run: (key) =>
      fetch(GO_USAGE_URL, {
        headers: { Authorization: `Bearer ${key}`, "User-Agent": GO_USER_AGENT, Accept: "application/json" },
        signal: AbortSignal.timeout(FETCH_TIMEOUT_MS),
      }),
    parse: parseGoUsage,
  },
}

export default Plugin.define({
  id: "statusline.server",
  async setup(ctx) {
    const cache = new Map<string, { snapshot: UsageSnapshot; at: number }>()
    const inflight = new Map<string, Promise<UsageSnapshot>>()

    // Deduplicates concurrent fetches per provider so a burst of get() calls hits each API once.
    const refresh = async (source: QuotaSource, providerID: string): Promise<UsageSnapshot> => {
      const running = inflight.get(providerID)
      if (!running) {
        const fetcher = FETCHERS[source]
        inflight.set(
          providerID,
          (async () => {
            const key = await fetcher.key(ctx)
            if (!key) throw new NoCredentialsError(`No ${fetcher.integrationID} credential configured.`)
            const response = await fetcher.run(key)
            if (!response.ok) throw new QuotaError(`Quota request failed with HTTP ${response.status}.`)
            const snapshot = fetcher.parse(await response.json(), Date.now(), providerID)
            cache.set(providerID, { snapshot, at: Date.now() })
            await registration.events.emit("refreshed", snapshot)
            return snapshot
          })(),
        )
      }
      try {
        return await inflight.get(providerID)!
      } finally {
        inflight.delete(providerID)
      }
    }

    const registration = await ctx.rpc.register(StatuslineRpc, {
      get: async (input, context) => {
        const raw = (input ?? {}) as { providerID?: unknown; maxAgeMs?: unknown }
        const providerID = typeof raw.providerID === "string" ? raw.providerID : ""
        const maxAgeMs =
          typeof raw.maxAgeMs === "number" && Number.isFinite(raw.maxAgeMs) && raw.maxAgeMs >= 0 ? raw.maxAgeMs : 60_000
        const source = quotaSource(providerID)
        // Providers without a quota API (free or unknown) simply show no segment.
        if (!source) return context.error("no_credentials", `No quota source for ${providerID || "unknown provider"}.`, { message: "No quota source." })
        try {
          const entry = cache.get(providerID)
          if (entry && Date.now() - entry.at <= maxAgeMs) return entry.snapshot
          return await refresh(source, providerID)
        } catch (error) {
          const message = explain(error)
          if (error instanceof NoCredentialsError) return context.error("no_credentials", message, { message })
          return context.error("unavailable", message, { message })
        }
      },
    })

    const refreshIfStale = (source: QuotaSource, providerID: string) => {
      const entry = cache.get(providerID)
      if (!entry || Date.now() - entry.at > REFRESH_MIN_AGE_MS) void refresh(source, providerID).catch(() => {})
    }
    const refreshKnown = () => {
      for (const providerID of cache.keys()) {
        const source = quotaSource(providerID)
        if (source) refreshIfStale(source, providerID)
      }
    }

    // Usage moves while sessions run, so refresh whenever they report or go idle.
    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({ signal: controller.signal })) {
          if (event.type === "session.usage.updated" || event.type === "session.idle") refreshKnown()
        }
      } catch {
        // Subscription ended during shutdown.
      }
    })()

    const driftTimer = setInterval(refreshKnown, DRIFT_INTERVAL_MS)

    // Prime each quota source; a provider without credentials simply shows no segment.
    for (const [source, providerID] of [["zai", "zai-coding-plan"], ["go", "opencode-go"]] as const) {
      void refresh(source, providerID).catch((error) => {
        if (!(error instanceof NoCredentialsError)) console.error(`[statusline] initial quota fetch failed: ${explain(error)}`)
      })
    }

    return () => {
      clearInterval(driftTimer)
      controller.abort()
    }
  },
})
