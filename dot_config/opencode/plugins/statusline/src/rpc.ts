// RPC contract shared by the server plugin (`.`) and the TUI plugin (`./tui`).
// The server owns the key, fetching and caching; the TUI only renders.

import { Rpc } from "@opencode/plugin/rpc"
import type { WindowUsage } from "./quota"

const windowSchema = {
  type: "object",
  properties: { percentage: { type: "number" }, resetAt: { type: "number" } },
  required: ["percentage"],
  additionalProperties: false,
} as const

const snapshotSchema = {
  type: "object",
  properties: { providerID: { type: "string" }, fetchedAt: { type: "number" }, fiveHour: windowSchema, weekly: windowSchema },
  required: ["providerID", "fetchedAt"],
  additionalProperties: false,
} as const

const messageSchema = {
  type: "object",
  properties: { message: { type: "string" } },
  required: ["message"],
  additionalProperties: false,
} as const

export interface UsageSnapshot {
  /** Index signature keeps this assignable to the RPC's JSON record types. */
  readonly [key: string]: unknown
  /** Provider whose quota this describes; lets the TUI drop events from other providers. */
  readonly providerID: string
  readonly fetchedAt: number
  readonly fiveHour?: WindowUsage
  readonly weekly?: WindowUsage
}

export const StatuslineRpc = Rpc.define({
  id: "statusline",
  methods: {
    /** Cached quota for `providerID`; fetches when older than `maxAgeMs` (default 60s). */
    get: {
      input: {
        type: "object",
        properties: { providerID: { type: "string" }, maxAgeMs: { type: "number" } },
        required: ["providerID"],
        additionalProperties: false,
      },
      output: snapshotSchema,
      errors: { no_credentials: messageSchema, unavailable: messageSchema },
    },
  },
  events: {
    /** Emitted after every successful fetch. */
    refreshed: { schema: snapshotSchema },
  },
})
