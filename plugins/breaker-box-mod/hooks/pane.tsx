import { atom, read, update } from 'claude-code'
import { readPending, requestApply } from './apply'
import { loadInventory } from './inventory'
import type { ModRow } from './inventory'
import { nextValue, scopeView } from './scopes'
import type { Layers, Scope, ScopeValue, Source } from './scopes'
import { verifyScope, writeScope } from './writer'

const ASK = 'This writes .claude/settings.json, which is committed to git (it will be created if missing). Write it?'
const SCOPES: { scope: Scope; label: string }[] = [
  { scope: 'user', label: 'User' },
  { scope: 'project', label: 'Project' },
  { scope: 'local', label: 'Local' },
]
const SOURCES: Source[] = ['user', 'project', 'local', 'flag', 'policy']

export const errors = atom({ plugin: 'breaker-box-mod', key: 'errors' } as const, {} as Record<string, string>, {
  shape: 'breaker-box-mod-1',
})

// One press at a time, for every mod: two writes to one settings file would read the same text and the later would drop the earlier. `holder` is the mod being pressed (its dialog open or its write in flight); `refused` are the ids pressed meanwhile, shown as busy.
let holder: string | undefined
const refused = new Set<string>()

const scopeValue = (v: unknown): ScopeValue => (v === true ? 'on' : v === false ? 'off' : 'unset')
const readsAs = (v: unknown): string => (v === true ? 'on' : v === false ? 'off' : v === undefined ? 'unset' : JSON.stringify(v))

async function setError($: any, id: string, message: string | undefined): Promise<void> {
  await update($, errors, all => {
    const rest = { ...all }
    if (message === undefined) delete rest[id]
    else rest[id] = message
    return rest
  })
}

// A press is a hook with a 10 s budget: the verify's sleeps count against it, and in Desktop so did the open dialog. The press only takes the guard and hands the work to a timer, which runs with no budget.
export async function press($: any, id: string, scope: Scope): Promise<void> {
  if (holder !== undefined) {
    refused.add(id)
    $.ui.invalidate('ui.render')
    return
  }
  holder = id
  try {
    $.clock.after(0, () => run($, id, scope))
  } catch (error) {
    holder = undefined
    throw error
  }
}

async function run($: any, id: string, scope: Scope): Promise<void> {
  try {
    $.ui.invalidate('ui.render')
    const current = scopeValue((await $.settings.read({ source: scope }))?.enabledPlugins?.[id])
    const next = nextValue(current)
    if (scope === 'project') {
      const answer = await $.ui.ask(ASK, { header: 'Breaker Box', options: ['Write', 'Cancel'] })
      if (answer !== 'Write') return
    }
    const value = next === 'on' ? true : next === 'off' ? false : undefined
    await writeScope($, scope, id, value)
    const verified = await verifyScope($, scope, id, value)
    if (!verified.ok) {
      await setError($, id, `written, but Claude Code still reads ${readsAs(verified.reads)}`)
      return
    }
    await setError($, id, undefined)
    await requestApply($, id)
  } catch (error) {
    try {
      await setError($, id, error instanceof Error ? error.message : String(error))
    } catch {
      // the row cannot show it; nothing may escape the press
    }
  } finally {
    holder = undefined
    refused.clear()
    try {
      $.ui.invalidate('ui.render')
    } catch {
      // nothing waits on the timer's work, so a throw here would go unhandled
    }
  }
}

async function readLayers($: any): Promise<{ layers: Layers; merged: Record<string, unknown> }> {
  const layers = {} as Layers
  for (const source of SOURCES) layers[source] = (await $.settings.read({ source }))?.enabledPlugins ?? {}
  return { layers, merged: (await $.settings.read())?.enabledPlugins ?? {} }
}

export async function renderPane($: any, e: any) {
  const { Box, Button, Text } = $.ui.resolve(e)
  const refresh = (
    <Button key="refresh" onPress={() => $.ui.invalidate('ui.render')}>
      Refresh
    </Button>
  )
  const root: string = await $.session.root()
  const header = (
    <Box flexDirection="row" columnGap={2}>
      <Text bold>Mods</Text>
      <Text dimColor>project: {root.split('/').filter(Boolean).pop() ?? root}</Text>
      {refresh}
    </Box>
  )

  let rows: ModRow[]
  let layers: Layers
  let merged: Record<string, unknown>
  try {
    const inventory = await loadInventory($)
    if ('error' in inventory) {
      return (
        <Box flexDirection="column">
          {header}
          <Text color="error">{inventory.error}</Text>
        </Box>
      )
    }
    rows = inventory.rows
    ;({ layers, merged } = await readLayers($))
  } catch (error) {
    return (
      <Box flexDirection="column">
        {header}
        <Text color="error">Settings could not be read: {error instanceof Error ? error.message : String(error)}</Text>
      </Box>
    )
  }
  const waiting = await readPending($)
  const failed = await read($, errors)

  return (
    <Box flexDirection="column">
      {header}
      {rows.map(modRow => {
        const view = scopeView(layers, merged, modRow.id)
        const result = view.effective === 'on' ? 'ON' : view.effective === 'off' ? 'OFF' : 'not set'
        return (
          <Box key={`row:${modRow.id}`} flexDirection="row" columnGap={2}>
            <Box width={24}>
              <Text>{modRow.name}</Text>
            </Box>
            <Text>{result}</Text>
            <Text dimColor>{view.decidedBy ? `(${view.decidedBy})` : ''}</Text>
            {modRow.kind === 'self' ? (
              <Text dimColor>this mod; switch it with /plugin</Text>
            ) : view.locked ? (
              <Text dimColor>locked: set by {view.locked}</Text>
            ) : (
              SCOPES.map(({ scope, label }) => (
                <Button key={`${modRow.id}:${scope}`} onPress={() => press($, modRow.id, scope)}>
                  {`${label} [${view[scope] === 'unset' ? '–' : view[scope]}]`}
                </Button>
              ))
            )}
            {modRow.kind === 'builtin' && <Text dimColor>built-in</Text>}
            {waiting.includes(modRow.id) && <Text dimColor>takes effect next session</Text>}
            {(holder === modRow.id || refused.has(modRow.id)) && <Text dimColor>busy</Text>}
            {failed[modRow.id] !== undefined && <Text color="error">{failed[modRow.id]}</Text>}
          </Box>
        )
      })}
    </Box>
  )
}
