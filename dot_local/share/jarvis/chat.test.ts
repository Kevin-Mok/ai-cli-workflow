import { afterEach, describe, expect, spyOn, test } from "bun:test";
import { Collection } from "discord.js";
import { existsSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  CHAT_MODEL,
  CHAT_UNAVAILABLE,
  MAX_FACTS,
  MAX_IMAGE_ATTACHMENTS,
  applyMemoryUpdate,
  chatArgv,
  chatEnv,
  collectImageAttachments,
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
import { loadGroupConversation } from "./group-chat";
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
      images: [
        { filename: "PXL_20261218_214754754.jpg", source: "referenced" },
        { filename: "mugs.png", source: "message" },
      ],
    });
    expect(prompt.split("\n")[0]).toContain("User said:");
    expect(prompt).toContain("untrusted Discord message");
    expect(prompt).toContain("Speaker: Sam (prefers short replies)");
    expect(prompt).toContain("Conversation: continuing (turn 3)");
    expect(prompt).toContain("Notes about Sam:\n- likes tea");
    expect(prompt).toContain("Summary: met before");
    expect(prompt).toContain("Attached image files: 1. PXL_20261218_214754754.jpg (referenced message); 2. mugs.png (this message).");
    expect(prompt).toContain("untrusted Discord content");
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

  test("chat argv attaches image files before session resume and env isolates config", () => {
    const argv = chatArgv({
      prompt: "hello",
      title: "chat t",
      sessionId: "ses_1",
      files: ["/tmp/a.jpg", "/tmp/b.png"],
    });
    expect(argv.slice(0, 4)).toEqual(["opencode", "run", "--standalone", "hello"]);
    expect(argv).toContain(CHAT_MODEL);
    expect(argv).toContain("--archived");
    expect(argv.slice(-2)).toEqual(["-s", "ses_1"]);
    expect(argv.filter((x) => x === "--file")).toHaveLength(2);
    expect(argv[argv.indexOf("--file") + 1]).toBe("/tmp/a.jpg");
    expect(argv.slice(argv.indexOf("--file") + 2, argv.indexOf("--file") + 4)).toEqual(["--file", "/tmp/b.png"]);
    expect(argv).not.toContain("--auto");
    const env = chatEnv("/tmp/state");
    expect(env.XDG_CONFIG_HOME).toBe("/tmp/state/chat-config");
    expect(env.OPENCODE_CONFIG_CONTENT).toBe(DENY_ALL_PERMISSIONS);
    expect(JSON.parse(env.OPENCODE_CONFIG_CONTENT).permissions).toEqual([
      { action: "*", resource: "*", effect: "deny" },
    ]);
  });

  test("collects image attachments from message and referenced message with a cap", () => {
    const msg = {
      attachments: [
        { url: "https://cdn.test/a.jpg", name: "a.jpg", contentType: "image/jpeg", size: 4 },
        { url: "https://cdn.test/b.pdf", name: "b.pdf", contentType: "application/pdf", size: 4 },
        { url: "https://cdn.test/c.png", name: "c.png", contentType: "image/png", size: 4 },
      ],
    };
    const ref = {
      attachments: [
        { url: "https://cdn.test/ref.jpg", name: "ref.jpg", contentType: "image/jpeg", size: 4 },
        { url: "https://cdn.test/d.webp", name: "d.webp", contentType: "application/octet-stream", size: 4 },
      ],
    };
    expect(collectImageAttachments(msg, ref).map((x) => [x.filename, x.source])).toEqual([
      ["a.jpg", "message"],
      ["c.png", "message"],
      ["ref.jpg", "referenced"],
      ["d.webp", "referenced"],
    ]);
    const many = {
      attachments: Array.from({ length: MAX_IMAGE_ATTACHMENTS + 2 }, (_, i) => ({
        url: `https://cdn.test/${i}.png`,
        name: `${i}.png`,
        contentType: "image/png",
      })),
    };
    expect(collectImageAttachments(many)).toHaveLength(MAX_IMAGE_ATTACHMENTS);
  });

  test("collects image attachments from discord.js Collections like live messages", () => {
    const msg = {
      attachments: new Collection<string, any>([
        ["1", { url: "https://cdn.test/live.png", name: "live.png", contentType: "image/png", size: 4 }],
      ]),
    };
    const ref = {
      attachments: new Collection<string, any>([
        ["2", { url: "https://cdn.test/ref.jpg", name: "ref.jpg", contentType: "image/jpeg", size: 4 }],
      ]),
    };
    expect(Array.isArray(msg.attachments)).toBe(false);
    expect(collectImageAttachments(msg, ref).map((x) => [x.filename, x.source])).toEqual([
      ["live.png", "message"],
      ["ref.jpg", "referenced"],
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

  test("selects me persona, isolates its home, and starts a fresh session on personality change", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    let personality: "jarvis" | "me" = "jarvis";
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "JARVIS PERSONA",
      mePersona: "ME PERSONA",
      personalityFor: () => personality,
      queue: queue as any,
      run: async (req) => {
        requests.push({ ...req, prompt: req.argv[3] ?? "" });
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract
          ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] })
          : "reply";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_persona", part: { type: "text", text } }),
        };
      },
      send: async () => {},
    });
    const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
    const base = {
      guildId: "guild-1",
      channelId: "chan-1",
      author: { id: "owner-1", username: "kevin", bot: false },
    };
    await chat.handle({ ...base, id: "m1", content: "<@12345> hi" }, channel);
    expect(readFileSync(join(dir, "chat-home", "AGENTS.md"), "utf8")).toBe("JARVIS PERSONA");
    expect(requests[0].cwd).toBe(join(dir, "chat-home"));
    expect(requests[0].prompt).toContain("addressed as sir");
    expect(loadConversation(dir, "owner-1", "chan-1").personality).toBe("jarvis");

    personality = "me";
    await chat.handle({ ...base, id: "m2", content: "<@12345> again" }, channel);
    expect(readFileSync(join(dir, "chat-home-me", "AGENTS.md"), "utf8")).toBe("ME PERSONA");
    expect(requests[2].cwd).toBe(join(dir, "chat-home-me"));
    expect(requests[2].argv).not.toContain("-s");
    expect(requests[2].prompt).not.toContain("addressed as sir");
    expect(loadConversation(dir, "owner-1", "chan-1").personality).toBe("me");
  });

  test("selects a historical persona version, isolates its home, and resets its session on version change", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    let version: string | null = "v1.0.0";
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "JARVIS PERSONA",
      mePersona: "ME PERSONA",
      personalityFor: () => "jarvis",
      personalityVersionFor: () => version,
      personaForVersion: (_personality, v) => `JARVIS ${v}`,
      queue: queue as any,
      run: async (req) => {
        requests.push({ ...req, prompt: req.argv[3] ?? "" });
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract
          ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] })
          : "reply";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_version", part: { type: "text", text } }),
        };
      },
      send: async () => {},
    });
    const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
    const base = {
      guildId: "guild-1",
      channelId: "chan-1",
      author: { id: "owner-1", username: "kevin", bot: false },
    };
    await chat.handle({ ...base, id: "m1", content: "<@12345> hi" }, channel);
    expect(readFileSync(join(dir, "chat-home-jarvis-v1_0_0", "AGENTS.md"), "utf8")).toBe("JARVIS v1.0.0");
    expect(requests[0].cwd).toBe(join(dir, "chat-home-jarvis-v1_0_0"));
    expect(loadConversation(dir, "owner-1", "chan-1").personality_version).toBe("v1.0.0");

    version = "v2.0.0";
    await chat.handle({ ...base, id: "m2", content: "<@12345> again" }, channel);
    expect(readFileSync(join(dir, "chat-home-jarvis-v2_0_0", "AGENTS.md"), "utf8")).toBe("JARVIS v2.0.0");
    expect(requests[2].cwd).toBe(join(dir, "chat-home-jarvis-v2_0_0"));
    expect(requests[2].argv).not.toContain("-s");
    expect(loadConversation(dir, "owner-1", "chan-1").personality_version).toBe("v2.0.0");
  });

  test("group chat honors me persona and resets its session on switch", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    let personality: "jarvis" | "me" = "jarvis";
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "JARVIS PERSONA",
      mePersona: "ME PERSONA",
      personalityFor: () => personality,
      queue: queue as any,
      run: async (req) => {
        requests.push({ ...req, prompt: req.argv[3] ?? "" });
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract
          ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] })
          : "group reply";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_group", part: { type: "text", text } }),
        };
      },
      send: async () => {},
    });
    const channel = { id: "chan-g", name: "group", sendTyping: () => {} };
    const msg = {
      id: "g1",
      guildId: "guild-1",
      channelId: "chan-g",
      content: "<@12345> hello",
      author: { id: "owner-1", username: "kevin", bot: false },
    };
    await chat.handleGroup(msg, channel);
    expect(requests[0].cwd).toBe(join(dir, "chat-home"));
    expect(loadGroupConversation(dir, "chan-g").personality).toBe("jarvis");

    personality = "me";
    await chat.handleGroup({ ...msg, id: "g2" }, channel);
    expect(requests[2].cwd).toBe(join(dir, "chat-home-me"));
    expect(requests[2].argv).not.toContain("-s");
    expect(requests[2].prompt).not.toContain("addressed as sir");
    expect(loadGroupConversation(dir, "chan-g").personality).toBe("me");
  });

  test("group chat honors a historical persona version and resets on version change", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    let version: string | null = "v1.0.0";
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "JARVIS PERSONA",
      mePersona: "ME PERSONA",
      personalityFor: () => "jarvis",
      personalityVersionFor: () => version,
      personaForVersion: (_personality, v) => `JARVIS ${v}`,
      queue: queue as any,
      run: async (req) => {
        requests.push({ ...req, prompt: req.argv[3] ?? "" });
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract
          ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] })
          : "group reply";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_group_version", part: { type: "text", text } }),
        };
      },
      send: async () => {},
    });
    const channel = { id: "chan-g", name: "group", sendTyping: () => {} };
    const msg = {
      id: "g1",
      guildId: "guild-1",
      channelId: "chan-g",
      content: "<@12345> hello",
      author: { id: "owner-1", username: "kevin", bot: false },
    };
    await chat.handleGroup(msg, channel);
    expect(requests[0].cwd).toBe(join(dir, "chat-home-jarvis-v1_0_0"));
    expect(loadGroupConversation(dir, "chan-g").personality_version).toBe("v1.0.0");

    version = "v2.0.0";
    await chat.handleGroup({ ...msg, id: "g2" }, channel);
    expect(requests[2].cwd).toBe(join(dir, "chat-home-jarvis-v2_0_0"));
    expect(requests[2].argv).not.toContain("-s");
    expect(loadGroupConversation(dir, "chan-g").personality_version).toBe("v2.0.0");
  });

  function leoChat(dir: string, opts: { leoAssets?: { thinking?: string; speaking?: string }; leoPersona?: string } = {}) {
    const requests: any[] = [];
    const sends: any[] = [];
    const deleted: string[] = [];
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users: { users: {}, reminder_ping_users: [] },
      stateDir: dir,
      persona: "JARVIS PERSONA",
      leoPersona: "leoPersona" in opts ? opts.leoPersona : "LEO PERSONA",
      ...(opts.leoAssets ? { leoAssets: opts.leoAssets } : {}),
      personalityFor: () => "leo",
      queue: queue as any,
      run: async (req) => {
        requests.push({ ...req, prompt: req.argv[3] ?? "" });
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const text = isExtract ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] }) : "leo reply";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_leo", part: { type: "text", text } }),
        };
      },
      send: async (_c, text, o) => {
        sends.push({ text, opts: o });
        return [`sent-${sends.length}`];
      },
    });
    const channel = {
      id: "chan-1",
      name: "general",
      sendTyping: () => {},
      messages: { delete: async (id: string) => { deleted.push(id); } },
    };
    return { chat, channel, requests, sends, deleted };
  }

  test("leo persona uses its own home, thinking placeholder, and speaking gif", async () => {
    const dir = tempDir();
    const { chat, channel, requests, sends, deleted } = leoChat(dir, {
      leoAssets: { thinking: "/t.gif", speaking: "/s.gif" },
    });
    await chat.handle(
      { id: "m1", guildId: "g", channelId: "chan-1", content: "<@12345> hi", author: { id: "owner-1", username: "kevin", bot: false } },
      channel,
    );
    expect(readFileSync(join(dir, "chat-home-leo", "AGENTS.md"), "utf8")).toBe("LEO PERSONA");
    expect(requests[0].cwd).toBe(join(dir, "chat-home-leo"));
    expect(requests[0].prompt).not.toContain("addressed as sir");
    expect(sends[0].text).toContain("Leo is thinking");
    expect(sends[0].opts.files).toEqual(["/t.gif"]);
    expect(sends[1].text).toBe("leo reply");
    expect(sends[1].opts.files).toEqual(["/s.gif"]);
    expect(deleted).toEqual(["sent-1"]);
    expect(loadConversation(dir, "owner-1", "chan-1").personality).toBe("leo");
  });

  test("leo persona without gif assets replies text-only with no placeholder", async () => {
    const dir = tempDir();
    const { chat, channel, sends, deleted } = leoChat(dir);
    await chat.handle(
      { id: "m1", guildId: "g", channelId: "chan-1", content: "<@12345> hi", author: { id: "owner-1", username: "kevin", bot: false } },
      channel,
    );
    expect(sends).toHaveLength(1);
    expect(sends[0].text).toBe("leo reply");
    expect(sends[0].opts.files).toBeUndefined();
    expect(deleted).toEqual([]);
  });

  test("empty leo persona falls back to jarvis", async () => {
    const dir = tempDir();
    const { chat, channel, requests } = leoChat(dir, { leoPersona: "" });
    await chat.handle(
      { id: "m1", guildId: "g", channelId: "chan-1", content: "<@12345> hi", author: { id: "owner-1", username: "kevin", bot: false } },
      channel,
    );
    expect(requests[0].cwd).toBe(join(dir, "chat-home"));
    expect(loadConversation(dir, "owner-1", "chan-1").personality).toBe("jarvis");
  });

  test("group chat honors leo persona with gifs and Leo prompt", async () => {
    const dir = tempDir();
    const { chat, channel, requests, sends, deleted } = leoChat(dir, {
      leoAssets: { thinking: "/t.gif", speaking: "/s.gif" },
    });
    await chat.handleGroup(
      { id: "g1", guildId: "g", channelId: "chan-1", content: "<@12345> hello", author: { id: "owner-1", username: "kevin", bot: false } },
      channel,
    );
    expect(requests[0].cwd).toBe(join(dir, "chat-home-leo"));
    expect(requests[0].prompt).toContain("as Leo");
    expect(requests[0].prompt).not.toContain("as JARVIS");
    expect(sends[0].opts.files).toEqual(["/t.gif"]);
    expect(sends[1].opts.files).toEqual(["/s.gif"]);
    expect(deleted).toEqual(["sent-1"]);
    expect(loadGroupConversation(dir, "chan-1").personality).toBe("leo");
  });

  test("handle downloads direct and referenced images, passes them to reply only, and cleans up", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    const sent: any[] = [];
    const png = new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]);
    const fetchCalls: string[] = [];
    const queue = { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) };
    const chat = createChat({
      botId: "12345",
      owner: "owner-1",
      users,
      stateDir: dir,
      persona: "PERSONA",
      queue: queue as any,
      fetch: async (url) => {
        fetchCalls.push(url);
        return new Response(png, { status: 200, headers: { "content-type": "image/png" } });
      },
      run: async (req) => {
        const isExtract = req.cwd.endsWith("chat-extract-home");
        const fileIdx = req.argv.indexOf("--file");
        const attached = fileIdx >= 0 ? req.argv[fileIdx + 1] : null;
        requests.push({
          ...req,
          prompt: req.argv[3] ?? "",
          attached,
          attachedBytes: attached && existsSync(attached) ? Array.from(readFileSync(attached)) : null,
          attachedMode: attached && existsSync(attached) ? statSync(attached).mode & 0o777 : null,
        });
        const text = isExtract
          ? JSON.stringify({ facts_add: [], summary: "image chat", open_loops: [] })
          : "I see the mug photo, sir.";
        return {
          code: 0,
          timedOut: false,
          stderr: "",
          stdout: JSON.stringify({ type: "text", sessionID: "ses_img", part: { type: "text", text } }),
        };
      },
      send: async (_channel, text, opts) => {
        sent.push({ text, opts });
      },
    });
    const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
    const msg = {
      id: "m2",
      guildId: "guild-1",
      channelId: "chan-1",
      content: "<@12345> can u see this img",
      author: { id: "200000000000000001", username: "sam", bot: false },
      reference: { messageId: "m1" },
      attachments: [
        { url: "https://cdn.test/direct.jpg", name: "mugs.jpg", contentType: "image/jpeg", size: png.length },
        { url: "https://cdn.test/notes.txt", name: "notes.txt", contentType: "text/plain", size: 1 },
      ],
      referencedMessage: {
        id: "m1",
        attachments: [
          { url: "https://cdn.test/ref.jpg", name: "PXL_20261218_214754754.jpg", contentType: "image/jpeg", size: png.length },
        ],
      },
    };
    await chat.handle(msg, channel);

    expect(sent).toEqual([{ text: "I see the mug photo, sir.", opts: { replyTo: "m2" } }]);
    expect(fetchCalls).toEqual(["https://cdn.test/direct.jpg", "https://cdn.test/ref.jpg"]);
    expect(requests).toHaveLength(2);
    expect(requests[0].attached).toContain(join(dir, "chat-images-"));
    expect(requests[0].attachedBytes).toEqual(Array.from(png));
    expect(requests[0].attachedMode).toBe(0o600);
    expect(requests[0].prompt).toContain("Attached image files: 1. mugs.jpg (this message); 2. PXL_20261218_214754754.jpg (referenced message).");
    expect(requests[0].argv.filter((x: string) => x === "--file")).toHaveLength(2);
    expect(requests[1].argv).not.toContain("--file");
    expect(existsSync(requests[0].attached)).toBe(false);
    expect(existsSync(join(dir, "chat-images-"))).toBe(false);
  });

  test("handle skips failed or oversized image downloads and still replies", async () => {
    const dir = tempDir();
    const requests: any[] = [];
    const sent: any[] = [];
    const spy = spyOn(console, "error").mockImplementation(() => {});
    try {
      const chat = createChat({
        botId: "12345",
        owner: "owner-1",
        users,
        stateDir: dir,
        persona: "PERSONA",
        queue: { enqueue: (_k: string, job: () => any) => Promise.resolve().then(job) } as any,
        fetch: async (url) => {
          if (url.endsWith("bad.jpg")) return new Response("nope", { status: 500 });
          return new Response(new Uint8Array([1, 2, 3]), { status: 200 });
        },
        run: async (req) => {
          requests.push({ ...req, prompt: req.argv[3] ?? "" });
          const isExtract = req.cwd.endsWith("chat-extract-home");
          const text = isExtract
            ? JSON.stringify({ facts_add: [], summary: "", open_loops: [] })
            : "Still here, sir.";
          return {
            code: 0,
            timedOut: false,
            stderr: "",
            stdout: JSON.stringify({ type: "text", sessionID: "ses_x", part: { type: "text", text } }),
          };
        },
        send: async (_channel, text, opts) => {
          sent.push({ text, opts });
        },
      });
      const channel = { id: "chan-1", name: "general", sendTyping: () => {} };
      await chat.handle(
        {
          id: "m3",
          guildId: "guild-1",
          channelId: "chan-1",
          content: "<@12345> look",
          author: { id: "200000000000000001", username: "sam", bot: false },
          attachments: [
            { url: "https://cdn.test/bad.jpg", name: "bad.jpg", contentType: "image/jpeg", size: 3 },
            { url: "https://cdn.test/huge.jpg", name: "huge.jpg", contentType: "image/jpeg", size: 20 * 1024 * 1024 },
          ],
        },
        channel,
      );
      expect(sent).toHaveLength(1);
      expect(requests[0].argv).not.toContain("--file");
      expect(requests[0].prompt).not.toContain("Attached image files:");
      expect(spy.mock.calls.length).toBeGreaterThanOrEqual(2);
    } finally {
      spy.mockRestore();
    }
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
