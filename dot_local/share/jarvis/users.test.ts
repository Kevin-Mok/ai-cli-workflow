import { afterEach, describe, expect, spyOn, test } from "bun:test";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { loadUsers, parseUsers, usersPath } from "./users";

const dirs: string[] = [];
function tempDir(): string {
  const dir = mkdtempSync(join(tmpdir(), "jarvis-users-"));
  dirs.push(dir);
  return dir;
}

afterEach(() => {
  while (dirs.length) rmSync(dirs.pop()!, { recursive: true, force: true });
});

describe("users.ts", () => {
  test("parses valid users and reminder pings", () => {
    const parsed = parseUsers({
      users: { "123456789012345678": { name: "Alex", notes: "likes tea" } },
      reminder_ping_users: ["123456789012345678"],
    });
    expect(parsed).toEqual({
      users: { "123456789012345678": { name: "Alex", notes: "likes tea" } },
      reminder_ping_users: ["123456789012345678"],
    });
  });

  test("rejects invalid shapes and ids", () => {
    expect(() => parseUsers(null)).toThrow();
    expect(() => parseUsers({ users: {}, reminder_ping_users: "x" })).toThrow();
    expect(() => parseUsers({ users: { abc: { name: "A" } }, reminder_ping_users: [] })).toThrow();
    expect(() => parseUsers({ users: { "12345": { name: "" } }, reminder_ping_users: [] })).toThrow();
    expect(() => parseUsers({ users: {}, reminder_ping_users: ["bad"] })).toThrow();
  });

  test("missing or invalid file returns empty and logs", () => {
    const dir = tempDir();
    const spy = spyOn(console, "error").mockImplementation(() => {});
    try {
      expect(loadUsers(dir)).toEqual({ users: {}, reminder_ping_users: [] });
      expect(spy).toHaveBeenCalled();
      writeFileSync(usersPath(dir), "{bad", { mode: 0o600 });
      expect(loadUsers(dir)).toEqual({ users: {}, reminder_ping_users: [] });
    } finally {
      spy.mockRestore();
    }
  });

  test("warns when file is readable by group or others", () => {
    const dir = tempDir();
    writeFileSync(
      usersPath(dir),
      JSON.stringify({ users: { "12345": { name: "A" } }, reminder_ping_users: [] }),
      { mode: 0o644 },
    );
    const spy = spyOn(console, "error").mockImplementation(() => {});
    try {
      expect(loadUsers(dir).users["12345"].name).toBe("A");
      expect(spy).toHaveBeenCalledWith(expect.stringContaining("readable by group or others"));
    } finally {
      spy.mockRestore();
    }
  });
});
