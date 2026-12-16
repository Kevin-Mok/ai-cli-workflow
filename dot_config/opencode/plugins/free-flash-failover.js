// OpenCode plugin: when free DeepSeek Flash hits its pool limit inside a
// top-level session, switch that session to paid OpenCode Go Flash, send a
// continue prompt, then run `ai-pace --route-opencode` so new sessions and
// subagents use Go until the free pool reopens. Never throws into the session.
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { join } from "node:path"

const HOME = process.env.HOME || ""
const LOCAL_OPENCODE = join(HOME, ".opencode/bin/opencode")
const OPENCODE = existsSync(LOCAL_OPENCODE) ? LOCAL_OPENCODE : "opencode"
const AI_PACE = join(HOME, ".local/bin/ai-pace")
const FREE_ID = "deepseek-v4.1-flash-free"
const GO_MODEL = { providerID: "opencode-go", id: "deepseek-v4.1-flash", variant: "low" }
const COOLDOWN_MS = 10 * 60 * 1000
const CONTINUE_TEXT =
  "Free DeepSeek Flash usage limit reached, so this session now uses paid OpenCode Go " +
  "DeepSeek Flash. Continue the previous task exactly where it stopped."

function isFreeLimitError(err) {
  if (!err || typeof err !== "object") return false
  const message = String(err.message ?? "").toLowerCase()
  const body = String(err.response?.body ?? "").toLowerCase()
  return message.includes("free usage limit") || body.includes("freelimit") || body.includes("freeusagelimit")
}

function pickFreeLimitFailure(items) {
  const idles = (Array.isArray(items) ? items : []).filter((m) => m?.type === "idle")
  if (!idles.length) return null
  const newest = idles.reduce((a, b) => ((b?.time?.created ?? 0) > (a?.time?.created ?? 0) ? b : a))
  return newest.outcome === "failed" && isFreeLimitError(newest.error) ? newest : null
}

function run(command, args, timeoutMs = 60000) {
  return new Promise((resolve) => {
    let stdout = ""
    let stderr = ""
    try {
      const child = spawn(command, args, { stdio: ["ignore", "pipe", "pipe"] })
      const timer = setTimeout(() => child.kill("SIGTERM"), timeoutMs)
      child.stdout.on("data", (chunk) => { stdout += chunk })
      child.stderr.on("data", (chunk) => { stderr += chunk })
      child.on("error", (error) => {
        clearTimeout(timer)
        resolve({ ok: false, stdout, stderr: error?.message || stderr })
      })
      child.on("close", (code) => {
        clearTimeout(timer)
        resolve({ ok: code === 0, stdout, stderr })
      })
    } catch (error) {
      resolve({ ok: false, stdout, stderr: error?.message || "" })
    }
  })
}

// Returns parsed JSON ({} for an empty body) on success, null on failure.
async function api(method, path, body, log) {
  const args = ["api", method, path]
  if (body !== undefined) args.push("-d", JSON.stringify(body))
  const res = await run(OPENCODE, args)
  if (!res.ok) {
    const detail = String(res.stderr || "").trim().split("\n").slice(-1)[0]
    if (log) log(`${method} ${path} failed${detail ? `: ${detail}` : ""}`)
    return null
  }
  try {
    return JSON.parse(res.stdout || "{}") ?? {}
  } catch {
    if (log) log(`${method} ${path} returned invalid JSON`)
    return null
  }
}

const handled = new Set()
const lastContinue = new Map()

async function failover(sessionID, log) {
  const raw = await api("GET", `/api/session/${sessionID}`, undefined, log)
  if (!raw) {
    log(`session lookup failed for ${sessionID}`)
    return
  }
  const session = raw?.data ?? raw
  if (!session || session.parentID) return // subagent child: parent continues and re-dispatches
  const modelID = session.model?.id ?? session.model?.modelID
  if (modelID && modelID !== FREE_ID) return // already off free Flash
  const list = await api("GET", `/api/session/${sessionID}/message`, undefined, log)
  if (!list) {
    log(`message lookup failed for ${sessionID}`)
    return
  }
  const failure = pickFreeLimitFailure(list?.data ?? list)
  if (!failure || handled.has(failure.id)) return
  handled.add(failure.id)
  if (Date.now() - (lastContinue.get(sessionID) ?? 0) < COOLDOWN_MS) return
  if (!(await api("POST", `/api/session/${sessionID}/model`, { model: GO_MODEL }, log))) {
    handled.delete(failure.id)
    log("switch to paid Go Flash failed")
    return
  }
  lastContinue.set(sessionID, Date.now())
  if (!(await api("POST", `/api/session/${sessionID}/prompt`, { text: CONTINUE_TEXT }, log))) {
    log("continue prompt failed")
  }
  // Last: route may hot-reload the service, which rebuilds this plugin.
  if (existsSync(AI_PACE)) await run(AI_PACE, ["--route-opencode"], 90000)
}

export default {
  id: "free-flash-failover",
  _test: { isFreeLimitError, pickFreeLimitFailure },
  async setup(ctx) {
    const log = (message) => console.error("free-flash-failover:", message)
    if (!ctx.event?.subscribe) {
      log("event subscription unavailable; failover disabled")
      return
    }
    const controller = new AbortController()
    const types = ["session.execution.failed", "session.idle"]
    log(`subscribed to ${types.join(", ")}`)
    void (async () => {
      for await (const event of ctx.event.subscribe({
        types,
        signal: controller.signal,
      })) {
        const sessionID = event?.data?.sessionID ?? event?.sessionID ?? event?.properties?.sessionID
        if (!sessionID) continue
        failover(sessionID, log).catch((error) => log(error?.message || error))
      }
    })().catch((error) => log(error?.message || error))
    return () => controller.abort()
  },
}
