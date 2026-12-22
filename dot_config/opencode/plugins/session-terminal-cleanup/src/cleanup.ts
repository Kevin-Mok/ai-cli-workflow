export type PersistentTerminal = {
  id: string
}

export type PersistentPtyClient = {
  experimental: {
    persistentPty: {
      list(input: { sessionID: string }): Promise<PersistentTerminal[]>
      remove(input: { ptyID: string }): Promise<unknown>
    }
  }
}

export function removedSessionIDs(
  previous: ReadonlySet<string>,
  current: Iterable<string>
): string[] {
  const next = new Set(current)
  return [...previous].filter((sessionID) => !next.has(sessionID))
}

export function closedLastTab(previous: ReadonlySet<string>, current: Iterable<string>): boolean {
  return previous.size > 0 && [...current].length === 0
}

export async function removeSessionTerminals(
  client: PersistentPtyClient,
  sessionID: string,
  log: (message: string) => void = () => {}
): Promise<number> {
  let terminals: PersistentTerminal[]
  try {
    terminals = await client.experimental.persistentPty.list({ sessionID })
  } catch (error) {
    log(`failed to list terminals for ${sessionID}: ${String(error)}`)
    return 0
  }

  let removed = 0
  for (const terminal of terminals ?? []) {
    try {
      await client.experimental.persistentPty.remove({ ptyID: terminal.id })
      removed += 1
    } catch (error) {
      log(`failed to remove terminal ${terminal.id} for ${sessionID}: ${String(error)}`)
    }
  }
  return removed
}
