import { afterEach, describe, expect, spyOn, test } from "bun:test";
import { mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  CHAT_MODEL,
  CHAT_UNAVAILABLE,
  MAX_FACTS,
  applyMemoryUpdate,
  chatArgv,
  chatEnv,
  conversationActive,
  conversationPath,
  createChat,
  ensureChatHome,
  extractPrompt,
  identify,
  isGoodbye,
  loadConversation,
  loadMemory,
  memoryPath,
  mentionsBot,
  parseChatOutput,
  parseConversation,
  parseMemory,
  parseMemoryUpdate,
  pushRecent,
  replyPrompt,
  saveConversation,
  saveMemory,
  stripBotMention,
} from "./chat";
import { DENY_ALL_PERMISSIONS } from "./tweet-unfurl";
import { usersPath, type UsersFile } from "./users";

const dirs: string[] = [];
function tempDir(): string {
  const dir = mkdtempSync(join(tmpdir(), "jarvis-chat-"));
  dirs.push(dir);
  return dir;
}

afterEach(() => {
  while (dirs.length) rmSync(dirs.pop()!, { recursive: true, force: true });
});

const users: UsersFile = {
  users: { "200000000000000001": { name: "Sam", notes: "prefers short replies" } },
  reminder_ping_users: [],
};

describe("chat pure helpers", () => {
  test("detects and strips bot mentions", () => {
    expect(mentionsBot("hi <@12345>", "12345")).toBe(true);
    expect(mentionsBot("hi <@!12345>", "12345")).toBe(true);
    expect(mentionsBot("hi <@99999>", "12345")).toBe(false);
    expect(stripBotMention("<@!12345>  hello there ", "12345")).toBe("hello there");
  });

  test("recognizes whole-message goodbyes", () => {
    for (const phrase of ["bye", "Goodbye!", "good bye", "bye bye", "cya", "see ya", "see you", "gtg", "gotta go", "goodnight", "good night", "ttyl"]) {
      expect(isGoodbye(phrase)).toBe(true);
    }
    expect(isGoodbye("bye for now, tell me a joke")).toBe(false);
  });

  test("identifies known users, fallback usernames, and owner flag", () => {
    expect(identify("200000000000000001", "someone", users, "owner-1")).toEqual({
      name: "Sam",
      notes: "prefers short replies",
      owner: false,
    });
    expect(identify("owner-1", "OwnerName", users, "owner-1")).toEqual({
      name: "OwnerName",
      owner: true,
    });
  });

  test("memory and conversation parsers reject drift and cap recent messages", () => {
    expect(parseMemory({ facts: [{ text: "tea" }, "cake"], preferences: [], summary: "s", open_loops: ["x"] })).toEqual({
      facts: ["tea", "cake"],
      preferences: [],
      summary: "s",
      open_loops: ["x"],
    });
    expect(() => parseMemory({ facts: [1] })).toThrow();
    expect(() => parseConversation({ status: "weird" })).toThrow();
    const conv = { session_id: "ses", status: "active" as const, turns: 1, last_active: 1000, recent: [] };
    const loaded = parseConversation({ ...conv, recent: [{ role: "user", text: "hi" }] });
    expect(conversationActive(loaded, 1000 + 4 * 60_000)).toBe(true);
    expect(conversationActive(loaded, 1000 + 5 * 60_000 + 1)).toBe(false);
    expect(conversationActive({ ...loaded, turns: 40 }, 1000)).toBe(false);
    const recent = pushRecent([], { role: "user", text: "a" });
    expect(pushRecent(recent, { role: "assistant", text: "b" }).length).toBe(2);
    expect(recent.length).toBe(1);
  });

  test("memory updates strip fences, remove exact text, dedupe, and cap oldest", () => {
    expect(parseMemoryUpdate("not json")).toBeNull();
    expect(parseMemoryUpdate('{"facts_add":[1]}')).toBeNull();
    expect(parseMemoryUpdate('{"open_loops":"x"}')).toBeNull();
    const update = parseMemoryUpdate(
      '```json\n{"facts_add":["Tea","new"],"facts_remove":["OLD"],"preferences_add":[],"preferences_remove":[],"summary":"done","open_loops":["one"]}\n```',
    );
    expect(update).not.toBeNull();
    const memory = { facts: ["old", "Tea"], preferences: [], summary: "", open_loops: [] };
    expect(applyMemoryUpdate(memory, update!)).toEqual({
      facts: ["Tea", "new"],
      preferences: [],
      summary: "done",
      open_loops: ["one"],
    });
    const many = Array.from({ length: MAX_FACTS + 2 }, (_, i) => `fact ${i}`);
    const capped = applyMemoryUpdate(
      { facts: [], preferences: [], summary: "", open_loops: [] },
      { ...update!, facts_add: many, facts_remove: [] },
    );
    expect(capped.facts.length).toBe(MAX_FACTS);
    expect(capped.facts[0]).toBe("fact 2");
  });

  test("prompts include required markers and untrusted-data framing", () => {
    const prompt = replyPrompt({
      speaker: { name: "Sam", notes: "prefers short replies", owner: false },
      channel: "general",
      conversation: { active: true, turns: 2 },
      memory: { facts: ["likes tea"], preferences: [], summary: "met before", open_loops: ["plan trip"] },
      message: "what do I like?",
      farewell: false,
    });
    expect(prompt.split("\n")[0]).toContain("User said:");
    expect(prompt).toContain("untrusted Discord message");
    expect(prompt).toContain("Speaker: Sam (prefers short replies)");
    expect(prompt).toContain("Conversation: continuing (turn 3)");
    expect(prompt).toContain("Notes about Sam:\n- likes tea");
    expect(prompt).toContain("Summary: met before");
    expect(prompt).toContain("User said: what do I like?");

    const extract = extractPrompt({
      speakerName: "Sam",
      memory: { facts: ["likes tea"], preferences: [], summary: "", open_loops: [] },
      message: "hi",
      reply: "hello",
      goodbye: false,
    });
    expect(extract.split("\n")[0]).toBe(
      "You maintain the private memory file of a Discord user who chats with JARVIS.",
    );
    expect(extract).toContain("never store secrets");
    expect(extract).toContain("facts_add");
  });

  test("chat argv and env isolate config and deny all tools", () => {
    const argv = chatArgv({ prompt: "hello", title: "chat t", sessionId: "ses_1" });
    expect(argv.slice(0, 4)).toEqual(["opencode", "run", "--standalone", "hello"]);
    expect(argv).toContain(CHAT_MODEL);
    expect(argv).toContain("--archived");
    expect(argv.slice(-2)).toEqual(["-s", "ses_1"]);
    expect(argv).not.toContain("--auto");
    const env = chatEnv("/tmp/state");
    expect(env.XDG_CONFIG_HOME).toBe("/tmp/state/chat-config");
    expect(env.OPENCODE_CONFIG_CONTENT).toBe(DENY_ALL_PERMISSIONS);
    expect(JSON.parse(env.OPENCODE_CONFIG_CONTENT).permissions).toEqual([
      { action: "*", resource: "*", effect: "deny" },
    ]);
  });

  test("parseChatOutput reads JSON lines", () => {
    const line = (text: string) =>
      JSON.stringify({ type: "text", sessionID: "ses_x", part: { type: "text", text } });
    expect(parseChatOutput(`${line("one")}\nnot-json\n${line("two")}`)).toEqual({
      text: "one\ntwo",
      session_id: "ses_x",
    });
  });
});

describe("chat storage and handle", () => {
  test("writes memory and conversation files 0600 and starts fresh on drift", () => {
    const dir = tempDir();
    saveMemory(dir, "u1", { facts: ["f"], preferences: ["p"], summary: "s", open_loops: ["o"] });
    const raw = JSON.parse(readFileSync(memoryPath(dir, "u1"), "utf8"));
    expect(raw.facts).toEqual([{ text: "f" }]);
    expect(raw.user_id).toBe("u1");
    expect(statSync(memoryPath(dir, "u1")).mode & 0o777).toBe(0o600);
    expect(loadMemory(dir, "u1")).toEqual({ facts: ["f"], preferences: ["p"], summary: "s", open_loops: ["o"] });

    const conv = {
      session_id: "ses_1",
      status: "active" as const,
      turns: 1,
      last_active: Date.now(),
      recent: [{ role: "user" as const, text: "hi" }],
    };
    saveConversation(dir, "u1", "c1", conv);
    expect(statSync(conversationPath(dir, "u1", "c1")).mode & 0o777).toBe(0o600);
    expect(loadConversation(dir, "u1", "c1").session_id).toBe("ses_1");

    writeFileSync(memoryPath(dir, "u1"), "{bad", { mode: 0o600 });
    writeFileSync(conversationPath(dir, "u1", "c1"), JSON.stringify({ status: "bad" }), { mode: 0o600 });
    const spy = spyOn(console, "error").mockImplementation(() => {});
    try {
      expect(loadMemory(dir, "u1").facts).toEqual([]);
      expect(loadConversation(dir, "u1", "c1").status).toBe("ended");
    } finally {
      spy.mockRestore();
    }
  });

  test("ensureChatHome writes the persona and empty isolation dirs", () => {
    const dir = tempDir();
    const paths = ensureChatHome(dir, "PERSONA PROMPT");
    expect(readFileSync(join(paths.home, "AGENTS.md"), "utf8")).toBe("PERSONA PROMPT");
    expect(statSync(join(paths.home, "AGENTS.md")).mode & 0o777).toBe(0o600);
  });

  test("handle replies, saves conversation, extracts memory, and marks goodbye ended", async () => {
    const dir = tempDir();
    writeFileSync(
      usersPath(dir),
      JSON.stringify(users),
      { mode: 0o600 },
    );
    const requests: any[] = [];
    const sent: any[] = [];
    let replyText = "Good evening. How may I assist?";
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users,
      stateDir: dir,
      persona: "PERSONA",
      queue: queue as any,
      run: async (req) => {
        requests.push(req);
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract
          ? JSON.stringify({ facts_add: ["favorite snack is moon cheese"], summary: "snack chat", open_loops: [] })
          : replyText;
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_1", part: { type: "text", text } }),
        };
      },
      send: async (channel, text, opts) => {
        sent.push({ channel, text, opts });
      },
    });
    const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
    const msg = {
      id: "m1",
      guildId: "guild-1",
      channelId: "chan-1",
      content: "<@12345> remember my favorite snack is moon cheese",
      author: { id: "200000000000000001", username: "sam", bot: false },
    };
    await chat.handle(msg, channel);
    expect(sent.length).toBe(1);
    expect(sent[0].text).toBe("Good evening. How may I assist?");
    expect(sent[0].opts.replyTo).toBe("m1");
    expect(requests.length).toBe(2);
    expect(requests[0].cwd).toBe(join(dir, "chat-home"));
    expect(requests[0].argv).not.toContain("-s");
    expect(requests[1].cwd).toBe(join(dir, "chat-extract-home"));
    expect(requests[0].env.OPENCODE_CONFIG_CONTENT).toBe(DENY_ALL_PERMISSIONS);
    expect(loadMemory(dir, "200000000000000001").facts).toEqual(["favorite snack is moon cheese"]);
    const conv = loadConversation(dir, "200000000000000001", "chan-1");
    expect(conv.session_id).toBe("ses_1");
    expect(conv.turns).toBe(1);
    expect(conv.status).toBe("active");

    replyText = "Farewell.";
    await chat.handle(
      { ...msg, id: "m2", content: "<@12345> bye" },
      channel,
    );
    expect(requests[2].argv.slice(-2)).toEqual(["-s", "ses_1"]);
    expect(loadConversation(dir, "200000000000000001", "chan-1").status).toBe("ended");
  });

  test("handle sends fixed warning on failure and leaves memory untouched; skips bots and DMs", async () => {
    const dir = tempDir();
    const sent: any[] = [];
    let calls = 0;
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "PERSONA",
      queue: queue as any,
      run: async () => {
        calls += 1;
        return { code: 1, timedOut: false, stderr: "boom", stdout: "" };
      },
      send: async (_channel, text, opts) => {
        sent.push({ text, opts });
      },
    });
    const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
    await chat.handle(
      {
        id: "m1",
        guildId: "guild-1",
        channelId: "chan-1",
        content: "<@12345> hi",
        author: { id: "u1", username: "u", bot: false },
      },
      channel,
    );
    expect(calls).toBe(1);
    expect(sent).toEqual([{ text: CHAT_UNAVAILABLE, opts: { replyTo: "m1" } }]);
    expect(loadMemory(dir, "u1").facts).toEqual([]);

    await chat.handle(
      {
        id: "m2",
        guildId: "guild-1",
        channelId: "chan-1",
        content: "<@12345> hi",
        author: { id: "u2", username: "u", bot: true },
      },
      channel,
    );
    await chat.handle(
      {
        id: "m3",
        guildId: null,
        channelId: "dm",
        content: "<@12345> hi",
        author: { id: "u3", username: "u", bot: false },
      },
      channel,
    );
    expect(calls).toBe(1);
  });
});
