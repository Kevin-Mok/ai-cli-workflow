// Kill persistent terminals belonging to a session when its TUI tab closes.
// Observes the reactive tabs list so keybind, context-menu, and mouse closes
// all trigger cleanup without overriding individual close commands.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect } from "solid-js"
import { removeSessionTerminals, removedSessionIDs } from "./cleanup"

export default Plugin.define({
  id: "session-terminal-cleanup.cli",
  async setup(context) {
    const log = (message: string) => console.error("session-terminal-cleanup:", message)
    let known = new Set<string>()
    let seeded = false

    createEffect(() => {
      if (!context.ui.tabs.enabled()) {
        known = new Set()
        seeded = false
        return
      }

      const current = new Set(context.ui.tabs.list().map((tab) => tab.sessionID))
      if (!seeded) {
        seeded = true
        known = current
        return
      }

      for (const sessionID of removedSessionIDs(known, current)) {
        void removeSessionTerminals(context.client, sessionID, log).catch((error) =>
          log(`cleanup crashed for ${sessionID}: ${String(error)}`)
        )
      }
      known = current
    })
  },
})
