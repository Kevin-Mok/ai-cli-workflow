// Track which live OpenCode TUI process owns each routed session so only one
// terminal displays a session at a time. The newest terminal to navigate to a
// session takes ownership and closes the previous owner.
import {
  existsSync,
  linkSync,
  mkdirSync,
  readFileSync,
  unlinkSync,
  writeFileSync,
} from "node:fs"
import { join } from "node:path"
import { randomUUID } from "node:crypto"

export type KittyTarget = {
  listenOn: string
  windowID: string
}

export type OwnerRecord = {
  version: 1
  sessionID: string
  pid: number
  token: string
  kitty?: KittyTarget
}

export type ClaimState = "claimed" | "stolen" | "error"

export type ClaimResult = {
  state: ClaimState
  previous?: OwnerRecord
}

export type OwnerIdentity = {
  dir: string
  pid: number
  token: string
  kitty?: KittyTarget
  isAlive?: (pid: number) => boolean
}

export type ClaimOptions = OwnerIdentity & {
  sessionID: string
}

export type ReleaseOptions = {
  dir: string
  sessionID: string
  token: string
}

export type TrackerOptions = OwnerIdentity & {
  onTakeover?: (previous: OwnerRecord) => void
}

export type OwnershipTracker = {
  visit(sessionID: string | undefined): void
  dispose(): void
}

export type KittyCloseArgsDeps = {
  socketExists?: (socketPath: string) => boolean
}

export type OwnerTerminationAction =
  | { kind: "kitty"; command: "kitty"; args: string[] }
  | { kind: "signal"; pid: number; signal: "SIGTERM" }
  | { kind: "none" }

export function ownerFilePath(dir: string, sessionID: string): string {
  return join(dir, `${Buffer.from(sessionID, "utf8").toString("base64url")}.json`)
}

export function isProcessAlive(pid: number): boolean {
  if (!Number.isInteger(pid) || pid <= 0) return false
  try {
    process.kill(pid, 0)
    return true
  } catch (error) {
    return (error as NodeJS.ErrnoException)?.code === "EPERM"
  }
}

function readOwner(path: string): OwnerRecord | undefined {
  try {
    const parsed = JSON.parse(readFileSync(path, "utf8")) as Partial<OwnerRecord>
    if (
      parsed?.version !== 1 ||
      typeof parsed.sessionID !== "string" ||
      typeof parsed.pid !== "number" ||
      typeof parsed.token !== "string"
    ) {
      return undefined
    }
    const owner: OwnerRecord = {
      version: 1,
      sessionID: parsed.sessionID,
      pid: parsed.pid,
      token: parsed.token,
    }
    const kitty = parseKitty(parsed.kitty)
    if (kitty) owner.kitty = kitty
    return owner
  } catch {
    return undefined
  }
}

function parseKitty(value: unknown): KittyTarget | undefined {
  if (!value || typeof value !== "object") return undefined
  const candidate = value as Partial<KittyTarget>
  if (
    typeof candidate.listenOn !== "string" ||
    !candidate.listenOn.startsWith("unix:") ||
    typeof candidate.windowID !== "string" ||
    !candidate.windowID
  ) {
    return undefined
  }
  return { listenOn: candidate.listenOn, windowID: candidate.windowID }
}

export function kittyTarget(env: Record<string, string | undefined>): KittyTarget | undefined {
  return parseKitty({ listenOn: env.KITTY_LISTEN_ON, windowID: env.KITTY_WINDOW_ID })
}

function removeIfPresent(path: string): void {
  try {
    unlinkSync(path)
  } catch (error) {
    if ((error as NodeJS.ErrnoException)?.code !== "ENOENT") throw error
  }
}

export function claimSession(options: ClaimOptions): ClaimResult {
  const { dir, sessionID, pid, token } = options
  const isAlive = options.isAlive ?? isProcessAlive
  const path = ownerFilePath(dir, sessionID)
  const kitty = parseKitty(options.kitty)
  const record: OwnerRecord = { version: 1, sessionID, pid, token }
  if (kitty) record.kitty = kitty

  try {
    mkdirSync(dir, { recursive: true, mode: 0o700 })
  } catch {
    return { state: "error" }
  }

  let previous: OwnerRecord | undefined
  let stealing = false
  for (let attempt = 0; attempt < 10; attempt += 1) {
    const existing = readOwner(path)
    if (existing) {
      // Same process after a plugin reload: take over our own claim.
      if (existing.pid === pid) {
        if (existing.token === token) return { state: "claimed" }
      } else if (!isAlive(existing.pid)) {
        // Dead owner: reclaim below.
      } else {
        // Live owner: newest terminal wins and the previous owner is closed.
        if (stealing) return { state: "error" }
        stealing = true
        previous = existing
      }
      try {
        removeIfPresent(path)
      } catch {
        return { state: "error" }
      }
    } else if (existsSync(path)) {
      try {
        removeIfPresent(path)
      } catch {
        return { state: "error" }
      }
    }

    const temp = join(dir, `.${randomUUID()}.tmp`)
    try {
      writeFileSync(temp, JSON.stringify(record), { mode: 0o600 })
      linkSync(temp, path)
      removeIfPresent(temp)
      return previous ? { state: "stolen", previous } : { state: "claimed" }
    } catch (error) {
      try {
        removeIfPresent(temp)
      } catch {
        // Best effort temp cleanup.
      }
      if ((error as NodeJS.ErrnoException)?.code === "EEXIST") {
        if (stealing) return { state: "error" }
        continue
      }
      return { state: "error" }
    }
  }
  return { state: "error" }
}

export function releaseSession(options: ReleaseOptions): boolean {
  const { dir, sessionID, token } = options
  const path = ownerFilePath(dir, sessionID)
  const existing = readOwner(path)
  if (!existing || existing.token !== token) return false
  try {
    removeIfPresent(path)
    return !existsSync(path)
  } catch {
    return false
  }
}

export function createOwnershipTracker(options: TrackerOptions): OwnershipTracker {
  let owned: string | undefined

  const releaseOwned = () => {
    if (!owned) return
    releaseSession({ dir: options.dir, sessionID: owned, token: options.token })
    owned = undefined
  }

  return {
    visit(sessionID) {
      if (!sessionID) {
        releaseOwned()
        return
      }
      if (sessionID === owned) return

      releaseOwned()
      const result = claimSession({ ...options, sessionID })
      if (result.state === "claimed" || result.state === "stolen") {
        owned = sessionID
        if (result.state === "stolen" && result.previous) {
          options.onTakeover?.(result.previous)
        }
      }
    },
    dispose() {
      releaseOwned()
    },
  }
}

export function kittyCloseArgs(
  env: Record<string, string | undefined>,
  deps: KittyCloseArgsDeps = {}
): string[] | undefined {
  const listenOn = env.KITTY_LISTEN_ON
  const windowID = env.KITTY_WINDOW_ID
  if (!listenOn || !listenOn.startsWith("unix:") || !windowID) return undefined
  const socket = listenOn.slice("unix:".length)
  if (!socket) return undefined
  const socketExists = deps.socketExists ?? existsSync
  if (!socketExists(socket)) return undefined
  return ["@", "--to", listenOn, "close-window", "--match", `id:${windowID}`]
}

export function ownerTerminationAction(
  previous: OwnerRecord,
  current: OwnerIdentity,
  deps: KittyCloseArgsDeps = {}
): OwnerTerminationAction {
  if (previous.pid === current.pid) return { kind: "none" }
  if (previous.kitty) {
    const args = kittyCloseArgs(
      {
        KITTY_LISTEN_ON: previous.kitty.listenOn,
        KITTY_WINDOW_ID: previous.kitty.windowID,
      },
      deps
    )
    const sameWindow =
      current.kitty?.listenOn === previous.kitty.listenOn &&
      current.kitty?.windowID === previous.kitty.windowID
    if (args && !sameWindow) return { kind: "kitty", command: "kitty", args }
  }
  return { kind: "signal", pid: previous.pid, signal: "SIGTERM" }
}
