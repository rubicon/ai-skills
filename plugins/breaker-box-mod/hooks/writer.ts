import { settingsPath } from './paths'
import type { Scope } from './scopes'

const POLL_MS = 500
const TIMEOUT_MS = 10000

export function editEnabled(text: string, id: string, value: boolean | undefined): string {
  let root: unknown = {}
  if (text.trim() !== '') {
    try {
      root = JSON.parse(text)
    } catch {
      throw new Error('invalid JSON')
    }
  }
  if (typeof root !== 'object' || root === null || Array.isArray(root)) {
    throw new Error('not a JSON object')
  }
  const obj = root as Record<string, unknown>
  const current = obj.enabledPlugins
  if ('enabledPlugins' in obj && (typeof current !== 'object' || current === null || Array.isArray(current))) {
    throw new Error('enabledPlugins is not an object')
  }
  const enabled: Record<string, unknown> = { ...((current as Record<string, unknown> | undefined) ?? {}) }
  if (value === undefined) delete enabled[id]
  else enabled[id] = value
  obj.enabledPlugins = enabled
  return JSON.stringify(obj, null, 2) + (text === '' || text.endsWith('\n') ? '\n' : '')
}

export async function writeScope(
  $: any,
  scope: Scope,
  id: string,
  value: boolean | undefined,
): Promise<void> {
  const path = await settingsPath($, scope)
  const text: string = (await $.fs.exists(path)) ? await $.fs.read(path) : ''
  await $.fs.write(path, editEnabled(text, id, value))
}

export async function verifyScope(
  $: any,
  scope: Scope,
  id: string,
  value: boolean | undefined,
): Promise<{ ok: true } | { ok: false; reads: unknown }> {
  for (let waited = 0; ; waited += POLL_MS) {
    const settings = await $.settings.read({ source: scope })
    const reads = settings?.enabledPlugins?.[id]
    if (reads === value) return { ok: true }
    if (waited >= TIMEOUT_MS) return { ok: false, reads }
    await $.clock.sleep(POLL_MS)
  }
}
