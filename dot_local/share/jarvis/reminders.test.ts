import { describe, expect, test } from "bun:test";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import {
  createReminder,
  formatLocalTime,
  loadReminders,
  parseReminderInput,
  parseReminderTime,
  reminderConfirmation,
  dueReminders,
} from "./reminders";

const now = new Date(2026, 11, 16, 10, 0, 0); // 2026-12-16 10:00 local

describe("parseReminderTime", () => {
  test("durations m/h/d and compounds", () => {
    expect(parseReminderTime("12h", now)).toEqual({ dueAt: new Date(2026, 11, 16, 22, 0, 0).getTime() });
    expect(parseReminderTime("15m", now)).toEqual({ dueAt: new Date(2026, 11, 16, 10, 15, 0).getTime() });
    expect(parseReminderTime("2d", now)).toEqual({ dueAt: new Date(2026, 11, 18, 10, 0, 0).getTime() });
    expect(parseReminderTime("1h30m", now)).toEqual({ dueAt: new Date(2026, 11, 16, 11, 30, 0).getTime() });
  });

  test("military clock formats assume today", () => {
    expect(parseReminderTime("17:30", now)).toEqual({ dueAt: new Date(2026, 11, 16, 17, 30, 0).getTime() });
    expect(parseReminderTime("17.30", now)).toEqual({ dueAt: new Date(2026, 11, 16, 17, 30, 0).getTime() });
    expect(parseReminderTime("1730", now)).toEqual({ dueAt: new Date(2026, 11, 16, 17, 30, 0).getTime() });
    expect(parseReminderTime("17", now)).toEqual({ dueAt: new Date(2026, 11, 16, 17, 0, 0).getTime() });
    expect(parseReminderTime("00:05", now)).toEqual({ dueAt: new Date(2026, 11, 17, 0, 5, 0).getTime() });
  });

  test("past clock time rolls to tomorrow", () => {
    expect(parseReminderTime("09.30", now)).toEqual({ dueAt: new Date(2026, 11, 17, 9, 30, 0).getTime() });
  });

  test("rejects invalid and zero times", () => {
    for (const bad of ["", "0h", "12x", "25:00", "12:60", "24", "2460", "90000", "tomorrow"]) {
      expect(parseReminderTime(bad, now)).toEqual({ error: expect.any(String) });
    }
  });
});

describe("parseReminderInput", () => {
  test("splits description and trailing time", () => {
    expect(parseReminderInput(["take pills", "12h"], now)).toEqual({
      text: "take pills",
      dueAt: new Date(2026, 11, 16, 22, 0, 0).getTime(),
    });
    expect(parseReminderInput(["call", "mom", "at", "17.30"], now)).toEqual({
      text: "call mom at",
      dueAt: new Date(2026, 11, 16, 17, 30, 0).getTime(),
    });
  });

  test("requires description and valid time", () => {
    expect(parseReminderInput([], now)).toEqual({ error: expect.any(String) });
    expect(parseReminderInput(["12h"], now)).toEqual({ error: expect.any(String) });
    expect(parseReminderInput(["take pills", "bogus"], now)).toEqual({ error: expect.any(String) });
  });
});

describe("reminder store", () => {
  test("create, confirm, due selection and persistence validation", () => {
    const store: any = {};
    const id = createReminder(store, "chan1", "take pills", now.getTime() + 60000, now.getTime());
    expect(id.length).toBeGreaterThanOrEqual(4);
    expect(store[id]).toMatchObject({ chat: "chan1", text: "take pills" });
    expect(store[id].target).toBeUndefined();
    const targeted = createReminder(store, "chan1", "call", now.getTime() + 120000, now.getTime(), "42");
    expect(store[targeted]).toMatchObject({ chat: "chan1", text: "call", target: "42" });
    expect(reminderConfirmation("take pills", now.getTime() + 60000)).toContain("take pills");
    expect(reminderConfirmation("take pills", now.getTime() + 60000)).toContain(formatLocalTime(now.getTime() + 60000));
    expect(reminderConfirmation("take pills", now.getTime() + 60000, "123")).toContain("<@123>");
    expect(reminderConfirmation("take pills", now.getTime() + 60000, "123", ["7", "8"])).toContain("<@7> <@8>");
    const pinged = createReminder(store, "chan1", "ping", now.getTime() + 180000, now.getTime(), "42", ["7", "8"]);
    expect(store[pinged]).toMatchObject({ pingUsers: ["7", "8"] });
    expect(dueReminders(store, now.getTime()).map((r) => r.id)).toEqual([]);
    expect(dueReminders(store, now.getTime() + 60000).map((r) => r.id)).toEqual([id]);

    const dir = mkdtempSync(join(tmpdir(), "jarvis-reminders-"));
    try {
      const file = join(dir, "reminders.json");
      writeFileSync(
        file,
        JSON.stringify({
          good: { chat: "c", text: "ok", dueAt: 100, created: 1 },
          targeted: { chat: "c", text: "ok", dueAt: 100, created: 1, target: "42" },
          badChat: { chat: 1, text: "x", dueAt: 100, created: 1 },
          badDue: { chat: "c", text: "x", dueAt: "soon", created: 1 },
          nullEntry: null,
        }),
      );
      const loaded = loadReminders(file);
      expect(Object.keys(loaded).sort()).toEqual(["good", "targeted"]);
      expect(loaded.good.target).toBeUndefined();
      expect(loaded.targeted.target).toBe("42");
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  });
});
