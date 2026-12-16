// Pure quota parsing for the statusline plugin. No OpenCode imports, so the
// Node test imports this module directly.

export type WindowUsage = { percentage: number; resetAt?: number }

export type UsageSnapshot = {
  /** Provider the quota belongs to, so a stale snapshot never shows for another model. */
  providerID: string
  fetchedAt: number
  fiveHour?: WindowUsage
  weekly?: WindowUsage
}

export class QuotaError extends Error {}

type Limit = { unit?: unknown; number?: unknown; percentage?: unknown; nextResetTime?: unknown }

// Z.ai marks windows by unit/number: unit 3 + 5 is the 5-hour window, unit 6 + 1 weekly.
function isFiveHour(limit: Limit): boolean {
  return limit.unit === 3 && limit.number === 5
}

function isWeekly(limit: Limit): boolean {
  return limit.unit === 6 && limit.number === 1
}

function window(limit: Limit): WindowUsage | undefined {
  if (typeof limit.percentage !== "number" || !Number.isFinite(limit.percentage)) return undefined
  const resetAt = typeof limit.nextResetTime === "number" ? limit.nextResetTime : undefined
  return resetAt === undefined ? { percentage: Math.round(limit.percentage) } : { percentage: Math.round(limit.percentage), resetAt }
}

export function parseQuota(body: unknown, fetchedAt: number, providerID: string): UsageSnapshot {
  const raw = (typeof body === "object" && body !== null ? body : {}) as { code?: unknown; success?: unknown; data?: { limits?: unknown } }
  if (raw.success !== true || (raw.code !== undefined && raw.code !== 200)) {
    throw new QuotaError("Quota request was not successful.")
  }
  const limits: Limit[] = Array.isArray(raw.data?.limits) ? (raw.data.limits as Limit[]) : []
  const fiveHourLimit = limits.find(isFiveHour)
  const weeklyLimit = limits.find(isWeekly)
  const fiveHour = fiveHourLimit && window(fiveHourLimit)
  const weekly = weeklyLimit && window(weeklyLimit)
  if (!fiveHour && !weekly) throw new QuotaError("Quota response contained no recognizable limits.")
  return { providerID, fetchedAt, ...(fiveHour && { fiveHour }), ...(weekly && { weekly }) }
}

export type QuotaSource = "zai" | "go"

// Which quota API serves a provider; null hides the segments (unknown or free).
export function quotaSource(providerID: string): QuotaSource | null {
  switch (providerID) {
    case "zai-coding-plan":
      return "zai"
    case "opencode-go":
      return "go"
    default:
      return null
  }
}

type GoWindow = { status?: unknown; percent?: unknown; resetsAt?: unknown }

function goWindow(raw: GoWindow | undefined): WindowUsage | undefined {
  if (typeof raw?.percent !== "number" || !Number.isFinite(raw.percent)) return undefined
  const resetAt = typeof raw.resetsAt === "string" ? Date.parse(raw.resetsAt) : NaN
  return Number.isFinite(resetAt) ? { percentage: Math.round(raw.percent), resetAt } : { percentage: Math.round(raw.percent) }
}

// OpenCode Go usage: `rolling` is the 5-hour window; `monthly` is not shown.
export function parseGoUsage(body: unknown, fetchedAt: number, providerID: string): UsageSnapshot {
  const raw = (typeof body === "object" && body !== null ? body : {}) as { usage?: { rolling?: GoWindow; weekly?: GoWindow } }
  const fiveHour = goWindow(raw.usage?.rolling)
  const weekly = goWindow(raw.usage?.weekly)
  if (!fiveHour && !weekly) throw new QuotaError("Usage response contained no recognizable windows.")
  return { providerID, fetchedAt, ...(fiveHour && { fiveHour }), ...(weekly && { weekly }) }
}

export function fiveHourLabel(snapshot: UsageSnapshot): string {
  const parts: string[] = []
  if (snapshot.fiveHour) parts.push(`5h ${snapshot.fiveHour.percentage}%`)
  if (snapshot.weekly) parts.push(`wk ${snapshot.weekly.percentage}%`)
  return parts.join(" │ ")
}
