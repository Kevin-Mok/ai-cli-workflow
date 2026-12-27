// OpenCode plugin: cap how many sessions may run a primary model request at
// the same time, globally across every location. Slots are filesystem lock
// files so separate location plugin instances share one budget. A session that
// waits too long fails open and logs it, so the cap can never wedge a prompt.
// Reasons: docs/postmortem/2026-12-27-blood-parallel-session-desktop-freeze.md
import { appendFileSync, mkdirSync, readFileSync, statSync, truncateSync, unlinkSync, writeFileSync } from "node:fs"
import { join } from "node:path"

const DEFAULT_MAX = 3
const MAX_SLOTS = 16
const DEFAULT_WAIT_MS = 10 * 60 * 1000
const LEASE_MS = 30 * 60 * 1000
const POLL_MS = 75

function stateRoot(env = process.env) {
  return join(env.HOME || "", ".local", "state", "opencode", "concurrency")
}

function slotPath(root, index) {
  return join(root, `slot-${index}.lock`)
}

// OpenCode predates event.kind in some builds: a missing kind is a primary call.
function isPrimary(event) {
  return event?.kind === undefined || event.kind === "primary"
}

// Small bounded history: who got which slot and when. Kept under 64 KiB.
function recordEvent(root, line) {
  const path = join(root, "events.log")
  try {
    appendFileSync(path, `${new Date().toISOString()} ${line}\n`)
    const size = statSync(path).size
    if (size > 65536) {
      const tail = readFileSync(path, "utf8").slice(-32768)
      writeFileSync(path, tail.slice(tail.indexOf("\n") + 1))
    }
  } catch {}
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

function parseIntSetting(value) {
  const parsed = Number.parseInt(String(value ?? ""), 10)
  if (!Number.isFinite(parsed) || parsed < 1) return null
  return Math.min(parsed, MAX_SLOTS)
}

function parseMax(option, env = process.env) {
  return parseIntSetting(env.OPENCODE_MAX_CONCURRENT) ?? parseIntSetting(option) ?? DEFAULT_MAX
}

function pidAlive(pid) {
  if (!Number.isInteger(pid) || pid <= 0) return false
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    return error?.code === "EPERM"
  }
}

function readSlot(path) {
  try {
    return JSON.parse(readFileSync(path, "utf8"))
  } catch {
    return null
  }
}

function isStale(path, now, leaseMs = LEASE_MS, alive = pidAlive) {
  let stat
  try {
    stat = statSync(path)
  } catch {
    return true
  }
  const holder = readSlot(path)
  if (holder && !alive(holder.pid)) return true
  return now - stat.mtimeMs > leaseMs
}

function writeSlot(path, sessionID, now) {
  try {
    writeFileSync(path, JSON.stringify({ pid: process.pid, sessionID, time: now }), { flag: "wx" })
    return true
  } catch {
    return false
  }
}

function tryAcquire(root, index, sessionID, now = Date.now()) {
  try {
    mkdirSync(root, { recursive: true })
  } catch (error) {
    throw error
  }
  const path = slotPath(root, index)
  if (writeSlot(path, sessionID, now)) return true
  if (!isStale(path, now)) return false
  try {
    unlinkSync(path)
  } catch {
    return false
  }
  return writeSlot(path, sessionID, now)
}

// Returns { index, waitedMs, failedOpen } or null when nothing was acquired.
async function acquireSlot(input) {
  const { root, max, sessionID } = input
  const waitMs = input.waitMs ?? DEFAULT_WAIT_MS
  const started = Date.now()
  for (;;) {
    for (let index = 0; index < max; index += 1) {
      if (tryAcquire(root, index, sessionID)) {
        return { index, waitedMs: Date.now() - started, failedOpen: false }
      }
    }
    const waited = Date.now() - started
    if (waited >= waitMs) return { index: null, waitedMs: waited, failedOpen: true }
    await sleep(POLL_MS)
  }
}

function releaseSlot(root, index) {
  if (!Number.isInteger(index) || index < 0) return false
  try {
    unlinkSync(slotPath(root, index))
    return true
  } catch {
    return false
  }
}

export default {
  id: "session-concurrency-limit",
  _test: { acquireSlot, isPrimary, isStale, parseMax, releaseSlot, slotPath, stateRoot },
  async setup(ctx) {
    const log = (message) => console.error("session-concurrency-limit:", message)
    if (!ctx.session?.hook) {
      log("session hooks unavailable; concurrency limit disabled")
      return
    }

    const root = stateRoot()
    const max = parseMax(ctx.options?.maxConcurrent)
    const active = new Map()

    // Load record: proves the plugin is live and which budget it uses.
    try {
      mkdirSync(root, { recursive: true })
      writeFileSync(join(root, "last-load.json"), JSON.stringify({ pid: process.pid, max, time: Date.now() }))
    } catch (error) {
      log(`load record failed: ${error?.message || error}`)
    }

    const release = (sessionID, reason) => {
      const index = active.get(sessionID)
      if (index === undefined) return
      active.delete(sessionID)
      if (releaseSlot(root, index)) {
        recordEvent(root, `release ${index} ${sessionID} ${reason}`)
        log(`released slot ${index} for ${sessionID} (${reason})`)
      }
    }

    const acquire = async (sessionID) => {
      if (active.has(sessionID)) return
      const result = await acquireSlot({ root, max, sessionID })
      if (result.index === null) {
        recordEvent(root, `fail-open ${sessionID} after ${result.waitedMs}ms`)
        log(`no slot after ${Math.round(result.waitedMs / 1000)}s for ${sessionID}; proceeding anyway`)
        return
      }
      active.set(sessionID, result.index)
      recordEvent(root, `acquire ${result.index} ${sessionID} ${result.waitedMs}ms`)
      if (result.waitedMs > POLL_MS * 2) log(`waited ${Math.round(result.waitedMs / 1000)}s for slot ${result.index} (${sessionID})`)
    }

    try {
      await ctx.session.hook("context", async (event) => {
        if (!isPrimary(event)) return
        await acquire(event.sessionID)
      })
      await ctx.session.hook("http.response", (event) => {
        if (!isPrimary(event)) return
        release(event.sessionID, "response")
      })
      await ctx.session.hook("retry", (event) => release(event.sessionID, "retry"))
    } catch (error) {
      log(`hook registration failed: ${error?.message || error}`)
      return
    }

    let controller
    if (ctx.event?.subscribe) {
      controller = new AbortController()
      void (async () => {
        for await (const event of ctx.event.subscribe({
          types: ["session.idle", "session.execution.failed"],
          signal: controller.signal,
        })) {
          const sessionID = event?.data?.sessionID ?? event?.sessionID ?? event?.properties?.sessionID
          if (sessionID) release(sessionID, event.type)
        }
      })().catch((error) => log(`event subscription ended: ${error?.message || error}`))
    }

    log(`limit ${max} concurrent primary model calls (slots in ${root})`)
    return () => {
      controller?.abort()
      for (const sessionID of [...active.keys()]) release(sessionID, "shutdown")
    }
  },
}
