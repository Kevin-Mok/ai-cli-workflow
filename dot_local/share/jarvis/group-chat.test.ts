import { afterEach, describe, expect, test } from "bun:test";
import { mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  GROUP_IDLE_MS,
  MAX_GROUP_PARTICIPANTS,
  MAX_GROUP_RECENT,
  MAX_GROUP_TURNS,
  addParticipant,
  formatGroupRecent,
  formatParticipantMemories,
  freshGroupConversation,
  groupAllowedMentions,
  groupConversationActive,
  groupConversationPath,
  loadGroupConversation,
  parseGroupConversation,
  participantDirectory,
  pushGroupRecent,
  sanitizeMentions,
  saveGroupConversation,
} from "./group-chat";

const dirs: string[] = [];
function tempDir(): string {
  const dir = mkdtempSync(join(tmpdir(), "jarvis-group-chat-"));
  dirs.push(dir);
  return dir;
}

afterEach(() => {
  while (dirs.length) rmSync(dirs.pop()!, { recursive: true, force: true });
});

const A = "200000000000000001";
const B = "200000000000000002";

describe("group chat pure helpers", () => {
  test("group conversation path lives under memory/conversations/group", () => {
    expect(groupConversationPath("/state", "chan-1")).toBe(
      join("/state", "memory", "conversations", "group", "chan-1.json"),
    );
  });

  test("parses, caps, validates drift, and saves group conversations 0600", () => {
    const dir = tempDir();
    const conversation = freshGroupConversation();
    expect(conversation).toEqual({
      session_id: null,
      status: "ended",
      turns: 0,
      last_active: 0,
      participants: [],
      recent: [],
    });
    expect(() => parseGroupConversation({ schema: 2, status: "active", turns: 0, last_active: 0, participants: [], recent: [] })).toThrow();
    expect(() => parseGroupConversation({ schema: 1, status: "weird", turns: 0, last_active: 0, participants: [], recent: [] })).toThrow();
    expect(() => parseGroupConversation({ schema: 1, status: "active", turns: -1, last_active: 0, participants: [], recent: [] })).toThrow();
    expect(() => parseGroupConversation({ schema: 1, status: "active", turns: 0, last_active: 0, participants: [{}], recent: [] })).toThrow();
    expect(() => parseGroupConversation({ schema: 1, status: "active", turns: 0, last_active: 0, participants: [], recent: [{ role: "bad", text: "x" }] })).toThrow();

    conversation.session_id = "ses_group_1";
    conversation.status = "active";
    conversation.turns = 3;
    conversation.last_active = 1000;
    conversation.participants = Array.from({ length: MAX_GROUP_PARTICIPANTS + 3 }, (_, i) => ({
      id: `id-${i}`,
      name: `User ${i}`,
    }));
    conversation.recent = Array.from({ length: MAX_GROUP_RECENT + 2 }, (_, i) => ({
      role: i % 2 === 0 ? ("user" as const) : ("assistant" as const),
      ...(i % 2 === 0 ? { speaker_id: A, speaker_name: "Sam" } : {}),
      text: `line ${i}`,
    }));
    saveGroupConversation(dir, "chan-1", conversation);
    const path = groupConversationPath(dir, "chan-1");
    expect(statSync(path).mode & 0o777).toBe(0o600);
    const saved = JSON.parse(readFileSync(path, "utf8"));
    expect(saved.schema).toBe(1);
    expect(saved.channel_id).toBe("chan-1");
    expect(saved.participants).toHaveLength(MAX_GROUP_PARTICIPANTS);
    expect(saved.recent).toHaveLength(MAX_GROUP_RECENT);

    const loaded = loadGroupConversation(dir, "chan-1");
    expect(loaded.session_id).toBe("ses_group_1");
    expect(loaded.participants).toHaveLength(MAX_GROUP_PARTICIPANTS);
    expect(loaded.recent).toHaveLength(MAX_GROUP_RECENT);
    expect(loaded.personality).toBeUndefined();

    conversation.personality = "me";
    saveGroupConversation(dir, "chan-1", conversation);
    expect(loadGroupConversation(dir, "chan-1").personality).toBe("me");
    conversation.personality = "leo";
    saveGroupConversation(dir, "chan-1", conversation);
    expect(loadGroupConversation(dir, "chan-1").personality).toBe("leo");
    expect(() =>
      parseGroupConversation({ schema: 1, status: "active", turns: 0, last_active: 0, participants: [], recent: [], personality: "bad" }),
    ).toThrow();
    conversation.personality_version = "v1.0.0";
    saveGroupConversation(dir, "chan-1", conversation);
    expect(loadGroupConversation(dir, "chan-1").personality_version).toBe("v1.0.0");
    expect(parseGroupConversation({ schema: 1, status: "active", turns: 0, last_active: 0, participants: [], recent: [], personality_version: "v1.1.0" }).personality_version).toBe("v1.1.0");
    expect(() =>
      parseGroupConversation({ schema: 1, status: "active", turns: 0, last_active: 0, participants: [], recent: [], personality_version: "v0.0.0" }),
    ).toThrow();

    writeFileSync(path, "{not json", { mode: 0o600 });
    expect(loadGroupConversation(dir, "chan-1")).toEqual(freshGroupConversation());
  });

  test("active window uses status, idle gap, and turn cap", () => {
    const base = {
      session_id: "ses",
      status: "active" as const,
      turns: 1,
      last_active: 1000,
      participants: [],
      recent: [],
    };
    expect(groupConversationActive(base, 1000 + GROUP_IDLE_MS - 1)).toBe(true);
    expect(groupConversationActive(base, 1000 + GROUP_IDLE_MS)).toBe(false);
    expect(groupConversationActive({ ...base, turns: MAX_GROUP_TURNS }, 1000)).toBe(false);
    expect(groupConversationActive({ ...base, status: "ended" }, 1000)).toBe(false);
  });

  test("participants dedupe, update, keep most recent, and directory labels mentions", () => {
    let list = addParticipant([], { id: A, name: "Sam" });
    list = addParticipant(list, { id: B, name: "Alex" });
    list = addParticipant(list, { id: A, name: "Samuel" });
    expect(list).toEqual([
      { id: B, name: "Alex" },
      { id: A, name: "Samuel" },
    ]);
    for (let i = 0; i < MAX_GROUP_PARTICIPANTS + 5; i++) {
      list = addParticipant(list, { id: `id-${i}`, name: `User ${i}` });
    }
    expect(list).toHaveLength(MAX_GROUP_PARTICIPANTS);
    expect(list[list.length - 1].name).toBe(`User ${MAX_GROUP_PARTICIPANTS + 4}`);

    const directory = participantDirectory([
      { id: A, name: "Sam" },
      { id: B, name: "Alex" },
    ]);
    expect(directory).toContain("Sam");
    expect(directory).toContain(`<@${A}>`);
    expect(directory).toContain("Alex");
    expect(directory).toContain(`<@${B}>`);
  });

  test("formats labeled participant memories and speaker-labeled recent lines", () => {
    const memories = formatParticipantMemories([
      {
        participant: { id: A, name: "Sam" },
        memory: { facts: ["likes tea"], preferences: ["brief replies"], summary: "met before", open_loops: ["trip"] },
      },
      {
        participant: { id: B, name: "Alex" },
        memory: { facts: [], preferences: [], summary: "", open_loops: [] },
      },
    ]);
    expect(memories).toContain("Sam");
    expect(memories).toContain(`<@${A}>`);
    expect(memories).toContain("likes tea");
    expect(memories).toContain("brief replies");
    expect(memories).toContain("met before");
    expect(memories).toContain("trip");
    expect(memories).toContain("Alex");
    expect(memories).toContain("(none)");

    const recent = formatGroupRecent([
      { role: "user", speaker_id: A, speaker_name: "Sam", text: "hello" },
      { role: "assistant", text: "hi Sam" },
    ]);
    expect(recent).toContain(`Sam (<@${A}>): hello`);
    expect(recent).toContain("JARVIS: hi Sam");

    let list = pushGroupRecent([], { role: "user", speaker_id: A, speaker_name: "Sam", text: "a" });
    list = pushGroupRecent(list, { role: "assistant", text: "b" });
    expect(list).toHaveLength(2);
    for (let i = 0; i < MAX_GROUP_RECENT + 2; i++) {
      list = pushGroupRecent(list, { role: "user", speaker_id: B, speaker_name: "Alex", text: `m${i}` });
    }
    expect(list).toHaveLength(MAX_GROUP_RECENT);
    expect(list[list.length - 1].text).toBe(`m${MAX_GROUP_RECENT + 1}`);
  });

  test("mention sanitization keeps only participant user mentions and builds allowedMentions", () => {
    const input = `hi <@${A}> and <@!${A}> skip <@999999999999999999> <@&123456> @everyone @here`;
    const clean = sanitizeMentions(input, [A]);
    expect(clean).toBe(`hi <@${A}> and <@${A}> skip`);
    expect(clean).not.toContain("999999999999999999");
    expect(clean).not.toContain("@everyone");
    expect(clean).not.toContain("@here");
    expect(clean).not.toContain("<@&");

    expect(sanitizeMentions("line one\n  <@999> keep <@2>\nline two", ["2"])).toContain("keep <@2>");
    expect(groupAllowedMentions([A, B, A])).toEqual({
      parse: [],
      repliedUser: false,
      users: [A, B],
    });
  });
});
