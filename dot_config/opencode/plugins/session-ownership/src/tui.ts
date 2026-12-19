// Let the newest OpenCode terminal take ownership of a routed session and
// close the previous live terminal showing that session. This also covers
// closing a session tab when the fallback tab is active in another terminal.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createMemo } from "solid-js"
import { spawn } from "node:child_process"
import { randomUUID } from "node:crypto"
import { homedir } from "node:os"
import { join } from "node:path"
import {
  createOwnershipTracker,
  kittyTarget,
  ownerTerminationAction,
  type OwnerRecord,
} from "./ownership"

export default Plugin.define({
  id: "session-ownership.cli",
  async setup(context) {
    const log = (message: string) => console.error("session-ownership:", message)
    const stateHome =
      process.env.XDG_STATE_HOME || join(process.env.HOME || homedir(), ".local", "state")
    const dir = join(stateHome, "opencode", "session-owners")
    const token = randomUUID()
    const kitty = kittyTarget(process.env)

    const signalOwner = (pid: number) => {
      try {
        process.kill(pid, "SIGTERM")
      } catch (error) {
        log(`failed to terminate previous owner ${pid}: ${String(error)}`)
      }
    }

    const closePreviousOwner = (previous: OwnerRecord) => {
      const action = ownerTerminationAction(previous, { dir, pid: process.pid, token, kitty })
      if (action.kind === "none") return
      log(`taking over session from live owner pid ${previous.pid}; closing previous terminal`)
      if (action.kind === "kitty") {
        try {
          const child = spawn(action.command, action.args, { detached: true, stdio: "ignore" })
          child.on("error", (error) => {
            log(`kitty close of previous owner failed: ${String(error)}`)
            signalOwner(previous.pid)
          })
          child.on("exit", (code) => {
            if (code !== 0) signalOwner(previous.pid)
          })
          child.unref()
          return
        } catch (error) {
          log(`kitty close of previous owner threw: ${String(error)}`)
        }
      }
      signalOwner(previous.pid)
    }

    const route = createMemo(() => {
      try {
        return context.ui.router.current()
      } catch {
        return undefined
      }
    })

    const sessionID = createMemo(() => {
      const current = route()
      return current?.type === "session" ? current.sessionID : undefined
    })

    const tracker = createOwnershipTracker({
      dir,
      pid: process.pid,
      token,
      kitty,
      onTakeover: closePreviousOwner,
    })

    createEffect(() => {
      tracker.visit(sessionID())
    })

    return () => {
      tracker.dispose()
    }
  },
})
