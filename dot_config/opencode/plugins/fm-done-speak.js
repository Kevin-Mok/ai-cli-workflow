// OpenCode plugin: desktop notification + spoken summary when a prompt finishes.
// Listens for session.idle, reads the last assistant message, then notify-send
// plus Piper TTS reusing the codex-notification-speech Ryan voice and mpv.
// Never throws into the session; every failure is logged and swallowed.
import { spawn } from "node:child_process"
import { existsSync } from "node:fs"
import { tmpdir } from "node:os"
import { join } from "node:path"

const SPEECH_DIR = join(process.env.HOME || "", ".local/share/codex-notification-speech")
const PIPER_PYTHON = join(SPEECH_DIR, "venv/bin/python")
const VOICE = join(SPEECH_DIR, "voices/en_US-ryan-high.onnx")
const MAX_CHARS = 220

function run(command, args, options = {}) {
  return new Promise((resolve) => {
    try {
      const child = spawn(command, args, { stdio: ["ignore", "ignore", "ignore"], ...options })
      child.on("error", () => resolve(false))
      child.on("close", () => resolve(true))
    } catch {
      resolve(false)
    }
  })
}

function summarize(text) {
  const flat = text
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/`([^`]*)`/g, "$1")
    .replace(/[*_#>|]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
  if (flat.length <= MAX_CHARS) return flat
  const cut = flat.slice(0, MAX_CHARS)
  const boundary = Math.max(cut.lastIndexOf("."), cut.lastIndexOf("!"), cut.lastIndexOf("?"))
  return boundary > 60 ? cut.slice(0, boundary + 1) : cut.slice(0, cut.lastIndexOf(" ") + 1)
}

async function speak(summary) {
  if (!existsSync(PIPER_PYTHON) || !existsSync(VOICE)) return
  const wav = join(tmpdir(), `opencode-done-${Date.now()}.wav`)
  const synth = await run(PIPER_PYTHON, [
    "-m", "piper",
    "--model", VOICE,
    "--config", `${VOICE}.json`,
    "--length-scale", "1.0",
    "--output_file", wav,
  ])
  if (!synth) return
  await run("mpv", [
    "--no-config", "--no-video", "--no-terminal", "--audio-display=no",
    "--volume=60", "--", wav,
  ])
}

export default {
  id: "fm-done-speak",
  async setup(ctx) {
    if (!ctx.event?.subscribe) return
    const controller = new AbortController()
    void (async () => {
      for await (const event of ctx.event.subscribe({
        types: ["session.idle"],
        signal: controller.signal,
      })) {
        try {
          const sessionID = event?.sessionID ?? event?.properties?.sessionID
          if (!sessionID) continue
          const messages = await ctx.session.context({ sessionID })
          const last = [...messages].reverse().find((m) => m?.info?.role === "assistant")
          const text = (last?.parts ?? [])
            .filter((p) => p?.type === "text" && typeof p.text === "string")
            .map((p) => p.text)
            .join(" ")
          const summary = summarize(text || "")
          if (!summary) continue
          await run("notify-send", ["-a", "OpenCode", "OpenCode: prompt done", summary])
          await speak(summary)
        } catch (error) {
          console.error("fm-done-speak:", error?.message || error)
        }
      }
    })()
    return () => controller.abort()
  },
}
