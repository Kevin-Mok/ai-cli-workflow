// Mirrors OpenCode's built-in Kitty/terminal title and adds its
// block-soft-slide work spinner while the active session is busy.
import { Plugin } from "@opencode/plugin/tui"
import { createEffect, createMemo } from "solid-js"
import {
  SPINNER_INTERVAL_MS,
  baseTitle,
  busyTitle,
  isSessionBusy,
  sanitizeTitle,
  spinnerGlyph,
} from "./title"

export default Plugin.define({
  id: "title-spinner.cli",
  async setup(context) {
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

    const title = createMemo(() => {
      const id = sessionID()
      if (!id) return undefined
      try {
        return context.data.session.get(id)?.title
      } catch {
        return undefined
      }
    })

    const busy = createMemo(() => {
      const id = sessionID()
      if (!id) return false
      try {
        const status = context.data.session.status(id)
        const pending = context.data.session.pending.list(id)
        return isSessionBusy(status, pending)
      } catch {
        return false
      }
    })

    const base = createMemo(() => baseTitle(route(), title()))

    let timer: ReturnType<typeof setInterval> | undefined
    let frame = 0
    let currentBase = base()

    const write = (value: string) => {
      const clean = sanitizeTitle(value)
      try {
        // Always write: the built-in title effect can overwrite the spinner
        // with the base title when the session title changes while busy.
        context.renderer.setTerminalTitle(clean)
      } catch {
        // Renderer unavailable during shutdown.
      }
    }

    const stop = () => {
      if (timer !== undefined) {
        clearInterval(timer)
        timer = undefined
      }
      frame = 0
    }

    const tick = () => {
      write(busyTitle(currentBase, spinnerGlyph(frame)))
      frame += 1
    }

    createEffect(() => {
      currentBase = base()
      if (sessionID() && busy()) {
        if (timer === undefined) {
          frame = 0
          timer = setInterval(tick, SPINNER_INTERVAL_MS)
        }
        tick()
        return
      }
      stop()
      write(currentBase)
    })

    return () => {
      stop()
    }
  },
})
