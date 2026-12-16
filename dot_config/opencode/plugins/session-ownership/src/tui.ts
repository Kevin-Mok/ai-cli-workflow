// Close a duplicate OpenCode terminal when its routed session is already owned
// by another live TUI process. This also covers closing a session tab when the
// fallback tab is active in another terminal.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createMemo } from "solid-js"
import { spawn } from "node:child_process"
import { randomUUID } from "node:crypto"
import { homedir } from "node:os"
import { join } from "node:path"
import { createOwnershipTracker, duplicateTerminalAction } from "./ownership"

export default Plugin.define({
  id: "session-ownership.cli",
  async setup(context) {
    const log = (message: string) => console.error("session-ownership:", message)
    const stateHome =
      process.env.XDG_STATE_HOME || join(process.env.HOME || homedir(), ".local", "state")
    const dir = join(stateHome, "opencode", "session-owners")
    const token = randomUUID()
    let closing = false

    const signalSelf = () => {
      try {
        process.kill(process.pid, "SIGTERM")
      } catch (error) {
        log(`failed to terminate duplicate terminal: ${String(error)}`)
        process.exit(0)
      }
    }

    const closeDuplicateTerminal = (sessionID: string) => {
      if (closing) return
      closing = true
      log(`session ${sessionID} is already active in another terminal; closing`)
      const action = duplicateTerminalAction(process.env)
      if (action.kind === "kitty") {
        try {
          const child = spawn(action.command, action.args, { detached: true, stdio: "ignore" })
          child.on("error", (error) => {
            log(`kitty close failed: ${String(error)}`)
            signalSelf()
          })
          child.on("exit", (code) => {
            if (code !== 0) signalSelf()
          })
          child.unref()
          return
        } catch (error) {
          log(`kitty close threw: ${String(error)}`)
        }
      }
      signalSelf()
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
      onDuplicate: closeDuplicateTerminal,
    })

    createEffect(() => {
      tracker.visit(sessionID())
    })

    return () => {
      tracker.dispose()
    }
  },
})
