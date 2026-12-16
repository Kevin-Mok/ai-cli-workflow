import { randomBytes } from "node:crypto";
import { readFileSync } from "node:fs";

export interface Reminder {
  chat: string;
  text: string;
  dueAt: number;
  created: number;
  target?: string;
  pingUsers?: string[];
}

export const REMINDER_PING_USERS = ["142822767497052161", "319815191305125888"];

export type ReminderStore = Record<string, Reminder>;

export type ReminderTime = { dueAt: number } | { error: string };

export type ReminderInput = { text: string; dueAt: number } | { error: string };

export const REMINDER_USAGE = "usage: /remind <description> <12h|15m|2d|HH:MM|HH.MM|HHMM>";

function pad(n: number): string {
  return String(n).padStart(2, "0");
}

export function formatLocalTime(ms: number): string {
  const d = new Date(ms);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export function parseReminderTime(spec: string, now: Date = new Date()): ReminderTime {
  const raw = spec.trim().toLowerCase();
  if (!raw) return { error: `missing time. ${REMINDER_USAGE}` };

  const duration = /^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?$/.exec(raw);
  if (duration && (duration[1] || duration[2] || duration[3])) {
    const days = Number(duration[1] ?? 0);
    const hours = Number(duration[2] ?? 0);
    const minutes = Number(duration[3] ?? 0);
    const delta = ((days * 24 + hours) * 60 + minutes) * 60_000;
    if (delta <= 0) return { error: `time must be in the future: "${spec}"` };
    return { dueAt: now.getTime() + delta };
  }

  let hour: number;
  let minute = 0;
  const colon = /^(\d{1,2})[:.](\d{2})$/.exec(raw);
  const hhmm = /^(\d{2})(\d{2})$/.exec(raw);
  const hourOnly = /^(\d{1,2})$/.exec(raw);
  if (colon) {
    hour = Number(colon[1]);
    minute = Number(colon[2]);
  } else if (hhmm) {
    hour = Number(hhmm[1]);
    minute = Number(hhmm[2]);
  } else if (hourOnly) {
    hour = Number(hourOnly[1]);
  } else {
    return { error: `invalid time "${spec}". ${REMINDER_USAGE}` };
  }
  if (hour > 23 || minute > 59) {
    return { error: `invalid time "${spec}": use 24-hour clock (00:00-23:59)` };
  }

  const due = new Date(now.getTime());
  due.setHours(hour, minute, 0, 0);
  if (due.getTime() <= now.getTime()) {
    due.setDate(due.getDate() + 1);
  }
  return { dueAt: due.getTime() };
}

export function parseReminderInput(args: string[], now: Date = new Date()): ReminderInput {
  const joined = args.join(" ").trim();
  if (!joined) return { error: REMINDER_USAGE };
  const tokens = joined.split(/\s+/);
  if (tokens.length < 2) return { error: REMINDER_USAGE };
  const spec = tokens[tokens.length - 1];
  const text = tokens.slice(0, -1).join(" ");
  if (!text) return { error: REMINDER_USAGE };
  const parsed = parseReminderTime(spec, now);
  if ("error" in parsed) return parsed;
  return { text, dueAt: parsed.dueAt };
}

export function reminderConfirmation(text: string, dueAt: number, target?: string, pingUsers: string[] = []): string {
  const who = [...new Set([target, ...pingUsers].filter((u): u is string => Boolean(u)))].map((u) => `<@${u}>`).join(" ");
  const pings = who ? ` · pings ${who}` : "";
  return `⏰ Reminder set for ${formatLocalTime(dueAt)}${pings}: ${text}`;
}

export function createReminder(
  store: ReminderStore,
  chat: string,
  text: string,
  dueAt: number,
  created: number = Date.now(),
  target?: string,
  pingUsers?: string[],
): string {
  let id = "";
  do {
    id = randomBytes(3).toString("hex");
  } while (store[id]);
  store[id] = {
    chat,
    text,
    dueAt,
    created,
    ...(target ? { target } : {}),
    ...(pingUsers?.length ? { pingUsers } : {}),
  };
  return id;
}

export function dueReminders(store: ReminderStore, nowMs: number): Array<Reminder & { id: string }> {
  const out: Array<Reminder & { id: string }> = [];
  for (const [id, r] of Object.entries(store)) {
    if (r && typeof r.dueAt === "number" && r.dueAt <= nowMs) out.push({ id, ...r });
  }
  return out.sort((a, b) => a.dueAt - b.dueAt);
}

export function loadReminders(path: string): ReminderStore {
  let parsed: unknown;
  try {
    parsed = JSON.parse(readFileSync(path, "utf8"));
  } catch {
    return {};
  }
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return {};
  const out: ReminderStore = {};
  for (const [id, value] of Object.entries(parsed as Record<string, unknown>)) {
    const r = value as any;
    if (!r || typeof r !== "object") continue;
    if (typeof r.chat !== "string" || !r.chat) continue;
    if (typeof r.text !== "string" || !r.text) continue;
    if (typeof r.dueAt !== "number" || !Number.isFinite(r.dueAt)) continue;
    if (typeof r.created !== "number" || !Number.isFinite(r.created)) continue;
    const target = typeof r.target === "string" && r.target ? r.target : undefined;
    out[id] = { chat: r.chat, text: r.text, dueAt: r.dueAt, created: r.created, ...(target ? { target } : {}) };
  }
  return out;
}
