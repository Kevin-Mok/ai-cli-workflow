// Pure title and spinner helpers shared with tests. No OpenCode imports.

export const SPINNER_INTERVAL_MS = 100
// OpenCode's block-soft-slide uses U+1FBE6/U+1FBE7, which Hack Nerd Font Mono
// lacks; the fallback glyph renders as a tiny box in Kitty titles and the i3
// titlebar. Rotating square quadrants (U+25F0..U+25F3) render in Hack as a
// white dot circling a square, clockwise, at full size.
export const SPINNER_FRAMES: readonly string[] = [
  "\u25f0",
  "\u25f3",
  "\u25f2",
  "\u25f1",
]

const DEFAULT_TITLE = "OpenCode"
const SESSION_PREFIX = "OC | "
const DEFAULT_SESSION_TITLE = /^(New session|Child session) - \d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/

export type RouteLike =
  | { type: "home" }
  | { type: "session"; sessionID: string }
  | { type: "plugin"; name?: string }
  | { type: string; sessionID?: string; name?: string }

export function sanitizeTitle(title: string): string {
  return title.replace(/[\u0000-\u001f\u007f-\u009f]+/g, " ")
}

export function spinnerGlyph(index: number): string {
  return SPINNER_FRAMES[Math.abs(Math.floor(index)) % SPINNER_FRAMES.length]
}

export function baseTitle(route: RouteLike | undefined, sessionTitle: string | undefined): string {
  if (!route) return DEFAULT_TITLE
  if (route.type === "home") return DEFAULT_TITLE
  if (route.type === "plugin") return `${SESSION_PREFIX}${route.name ?? ""}`
  if (route.type === "session") {
    if (!sessionTitle || DEFAULT_SESSION_TITLE.test(sessionTitle)) return DEFAULT_TITLE
    const short = sessionTitle.length > 40 ? `${sessionTitle.slice(0, 37)}\u2026` : sessionTitle
    return `${SESSION_PREFIX}${short}`
  }
  return DEFAULT_TITLE
}

export function busyTitle(base: string, glyph: string): string {
  if (base.startsWith(SESSION_PREFIX)) {
    return `${SESSION_PREFIX}${glyph} ${base.slice(SESSION_PREFIX.length)}`
  }
  return `${glyph} ${base}`
}

export function isSessionBusy(
  status: string | undefined,
  pending: readonly { type?: string }[] | undefined,
): boolean {
  if (status === "running") return true
  return Boolean(pending?.some((item) => item.type !== "synthetic"))
}
