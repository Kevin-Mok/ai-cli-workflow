import { readFileSync, statSync } from "node:fs";
import { join } from "node:path";

export type KnownUser = { name: string; notes?: string };
export type UsersFile = { users: Record<string, KnownUser>; reminder_ping_users: string[] };

const USER_ID_RE = /^\d{5,25}$/;

export function usersPath(configDir: string): string {
  return join(configDir, "users.json");
}

export function parseUsers(raw: unknown): UsersFile {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) {
    throw new Error("users.json must be an object");
  }
  const obj = raw as any;
  if (!obj.users || typeof obj.users !== "object" || Array.isArray(obj.users)) {
    throw new Error("users.json users must be an object");
  }
  if (!Array.isArray(obj.reminder_ping_users)) {
    throw new Error("users.json reminder_ping_users must be an array");
  }
  const users: Record<string, KnownUser> = {};
  for (const [id, value] of Object.entries(obj.users)) {
    if (!USER_ID_RE.test(id)) throw new Error(`invalid user id`);
    if (!value || typeof value !== "object" || Array.isArray(value)) {
      throw new Error(`invalid user entry`);
    }
    const name = (value as any).name;
    const notes = (value as any).notes;
    if (typeof name !== "string" || !name.trim()) throw new Error(`invalid user name`);
    if (notes !== undefined && typeof notes !== "string") throw new Error(`invalid user notes`);
    users[id] = { name: name.trim(), ...(notes !== undefined ? { notes } : {}) };
  }
  const pings: string[] = [];
  for (const id of obj.reminder_ping_users) {
    if (typeof id !== "string" || !USER_ID_RE.test(id)) throw new Error(`invalid reminder ping user`);
    pings.push(id);
  }
  return { users, reminder_ping_users: pings };
}

export function loadUsers(configDir: string): UsersFile {
  const empty: UsersFile = { users: {}, reminder_ping_users: [] };
  const path = usersPath(configDir);
  try {
    const mode = statSync(path).mode;
    if (mode & 0o077) {
      console.error(`users.json is readable by group or others: mode ${(mode & 0o777).toString(8)}`);
    }
    return parseUsers(JSON.parse(readFileSync(path, "utf8")));
  } catch (err: any) {
    console.error(`users.json unavailable or invalid: ${String(err?.message ?? err)}`);
    return empty;
  }
}
