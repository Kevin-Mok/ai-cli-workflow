// Track which live OpenCode TUI process owns each routed session so the same
// session is never displayed in two terminals at once.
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

export type OwnerRecord = {
  version: 1
  sessionID: string
  pid: number
  token: string
}

export type ClaimState = "claimed" | "duplicate" | "error"

export type OwnerIdentity = {
  dir: string
  pid: number
  token: string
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
  onDuplicate?: (sessionID: string) => void
}

export type OwnershipTracker = {
  visit(sessionID: string | undefined): void
  dispose(): void
}

export type KittyCloseArgsDeps = {
  socketExists?: (socketPath: string) => boolean
}

export type DuplicateTerminalAction =
  | { kind: "kitty"; command: string; args: string[] }
  | { kind: "signal"; pid: "self"; signal: "SIGTERM" }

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
    return parsed as OwnerRecord
  } catch {
    return undefined
  }
}

function removeIfPresent(path: string): void {
  try {
    unlinkSync(path)
  } catch (error) {
    if ((error as NodeJS.ErrnoException)?.code !== "ENOENT") throw error
  }
}

export function claimSession(options: ClaimOptions): ClaimState {
  const { dir, sessionID, pid, token } = options
  const isAlive = options.isAlive ?? isProcessAlive
  const path = ownerFilePath(dir, sessionID)
  const record: OwnerRecord = { version: 1, sessionID, pid, token }

  try {
    mkdirSync(dir, { recursive: true, mode: 0o700 })
  } catch {
    return "error"
  }

  for (let attempt = 0; attempt < 5; attempt += 1) {
    const existing = readOwner(path)
    if (existing) {
      // Same process after a plugin reload: take over our own claim.
      if (existing.pid === pid) {
        if (existing.token === token) return "claimed"
      } else if (isAlive(existing.pid)) {
        return "duplicate"
      }
      // Dead owner or corrupt/mismatched record: reclaim below.
      try {
        removeIfPresent(path)
      } catch {
        return "error"
      }
    } else if (existsSync(path)) {
      try {
        removeIfPresent(path)
      } catch {
        return "error"
      }
    }

    const temp = join(dir, `.${randomUUID()}.tmp`)
    try {
      writeFileSync(temp, JSON.stringify(record), { mode: 0o600 })
      linkSync(temp, path)
      removeIfPresent(temp)
      return "claimed"
    } catch (error) {
      try {
        removeIfPresent(temp)
      } catch {
        // Best effort temp cleanup.
      }
      if ((error as NodeJS.ErrnoException)?.code === "EEXIST") continue
      return "error"
    }
  }
  return "error"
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
  let closing = false

  const releaseOwned = () => {
    if (!owned) return
    releaseSession({ dir: options.dir, sessionID: owned, token: options.token })
    owned = undefined
  }

  return {
    visit(sessionID) {
      if (closing) return
      if (!sessionID) {
        releaseOwned()
        return
      }
      if (sessionID === owned) return

      releaseOwned()
      const state = claimSession({ ...options, sessionID })
      if (state === "claimed") {
        owned = sessionID
      } else if (state === "duplicate") {
        closing = true
        options.onDuplicate?.(sessionID)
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

export function duplicateTerminalAction(
  env: Record<string, string | undefined>,
  deps: KittyCloseArgsDeps = {}
): DuplicateTerminalAction {
  const args = kittyCloseArgs(env, deps)
  if (args) return { kind: "kitty", command: "kitty", args }
  return { kind: "signal", pid: "self", signal: "SIGTERM" }
}
