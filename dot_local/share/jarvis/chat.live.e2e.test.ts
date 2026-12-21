import { afterEach, describe, expect, test } from "bun:test";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { collectProcess } from "./bridge";
import {
  createChat,
  loadConversation,
  loadMemory,
  type ChatRunRequest,
  type ChatRunResult,
  type UserMemory,
} from "./chat";

const LIVE = process.env.JARVIS_LIVE === "1";
const describeLive = LIVE ? describe : describe.skip;
const LIVE_USER = "900000000000000001";
const LIVE_BOT = "900000000000000099";

const dirs: string[] = [];
afterEach(() => {
  while (dirs.length) rmSync(dirs.pop()!, { recursive: true, force: true });
});

function tempStateDir(): string {
  const dir = mkdtempSync(join(tmpdir(), "jarvis-chat-live-"));
  dirs.push(dir);
  return dir;
}

describeLive("live mention chat e2e (ds-1214)", () => {
  test(
    "real model greets, stores a fact, says goodbye, and recalls it in a new session",
    async () => {
      const stateDir = tempStateDir();
      const persona = process.env.JARVIS_PERSONA_FILE
        ? readFileSync(process.env.JARVIS_PERSONA_FILE, "utf8")
        : "Reply concisely as a private chat assistant.";
      const requests: ChatRunRequest[] = [];
      const sent: Array<{ text: string; replyTo: string | null }> = [];
      const chat = createChat({
        botId: LIVE_BOT,
        owner: "owner-1",
        users: { users: { [LIVE_USER]: { name: "Sam" } }, reminder_ping_users: [] },
        stateDir,
        persona,
        queue: { enqueue: (_key: string, job: () => Promise<void> | void) => Promise.resolve().then(job) } as any,
        run: async (req: ChatRunRequest): Promise<ChatRunResult> => {
          requests.push(req);
          const proc = Bun.spawn(req.argv, {
            cwd: req.cwd,
            env: req.env,
            stdin: "ignore",
            stdout: "pipe",
            stderr: "pipe",
          });
          return collectProcess(proc, req.timeoutMs);
        },
        send: async (_channel, text, opts) => {
          sent.push({ text, replyTo: opts?.replyTo ?? null });
        },
      });
      const channel = { id: "chan-live", name: "chat-smoke", sendTyping() {} };
      const send = async (id: string, content: string, ping = true) => {
        const before = sent.length;
        const requestStart = requests.length;
        await chat.handle(
          {
            id,
            guildId: "guild-live",
            channelId: "chan-live",
            content: ping ? `<@${LIVE_BOT}>${content ? ` ${content}` : ""}` : content,
            author: { id: LIVE_USER, username: "sam", bot: false },
          },
          channel,
        );
        expect(sent.length).toBe(before + 1);
        const replyReq = requests.slice(requestStart).find((req) => req.cwd.endsWith("chat-home"));
        expect(replyReq).toBeTruthy();
        return { text: sent.at(-1)!.text, replyTo: sent.at(-1)!.replyTo, replyReq: replyReq! };
      };

      const step1 = await send("live-1", "hi");
      expect(step1.replyTo).toBe("live-1");
      expect(step1.text.toLowerCase()).toContain("sam");
      expect(step1.replyReq.argv).not.toContain("-s");
      const firstConversation = loadConversation(stateDir, LIVE_USER, "chan-live");
      expect(firstConversation.status).toBe("active");
      expect(firstConversation.session_id).toBeTruthy();
      const firstSession = firstConversation.session_id;

      let step2 = await send("live-2", "remember my favorite snack is purple moon cheese", false);
      expect(step2.replyTo).toBe("live-2");
      expect(step2.text.length).toBeGreaterThan(0);
      expect(step2.replyReq.argv.slice(-2)).toEqual(["-s", firstSession!]);
      const hasFact = () =>
        loadMemory(stateDir, LIVE_USER).facts.some((fact) => /purple moon cheese/i.test(fact));
      if (!hasFact()) {
        step2 = await send("live-2b", "remember my favorite snack is purple moon cheese", false);
        expect(step2.text.length).toBeGreaterThan(0);
      }
      let memory: UserMemory = loadMemory(stateDir, LIVE_USER);
      expect(hasFact()).toBe(true);
      expect(memory.facts.some((fact) => /purple moon cheese/i.test(fact))).toBe(true);
      const secondConversation = loadConversation(stateDir, LIVE_USER, "chan-live");
      expect(secondConversation.session_id).toBe(firstSession);

      const step3 = await send("live-3", "bye");
      expect(step3.replyTo).toBe("live-3");
      expect(step3.text.length).toBeGreaterThan(0);
      expect(step3.replyReq.argv.slice(-2)).toEqual(["-s", firstSession!]);
      const endedConversation = loadConversation(stateDir, LIVE_USER, "chan-live");
      expect(endedConversation.status).toBe("ended");
      memory = loadMemory(stateDir, LIVE_USER);
      expect(memory.summary.length).toBeGreaterThan(0);
      expect(Array.isArray(memory.open_loops)).toBe(true);

      const step4 = await send("live-4", "what did I tell you?");
      expect(step4.replyTo).toBe("live-4");
      expect(step4.text.toLowerCase()).toContain("purple moon cheese");
      expect(step4.replyReq.argv).not.toContain("-s");
      const finalConversation = loadConversation(stateDir, LIVE_USER, "chan-live");
      expect(finalConversation.status).toBe("active");
      expect(finalConversation.session_id).not.toBe(firstSession);
      expect(finalConversation.turns).toBe(1);
      expect(finalConversation.recent.map((entry) => entry.role)).toEqual(["user", "assistant"]);

      for (const replyReq of requests.filter((req) => req.cwd.endsWith("chat-home"))) {
        expect(replyReq.argv).toContain("--archived");
        expect(replyReq.argv).not.toContain("--auto");
        expect(replyReq.argv).toContain("opencode-go/deepseek-v4.1-flash#low");
        expect(replyReq.env.XDG_CONFIG_HOME).toBe(join(stateDir, "chat-config"));
      }
    },
    600_000,
  );
});
