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
  const enabled: Record<string, unknown> =
    typeof current === 'object' && current !== null && !Array.isArray(current)
      ? { ...(current as Record<string, unknown>) }
      : {}
  if (value === undefined) delete enabled[id]
  else enabled[id] = value
  obj.enabledPlugins = enabled
  return JSON.stringify(obj, null, 2) + (text === '' || text.endsWith('\n') ? '\n' : '')
}

export function settingsPath(scope: Scope, cwd: string, home: string): string {
  if (scope === 'user') return `${home}/.claude/settings.json`
  return `${cwd}/.claude/${scope === 'project' ? 'settings.json' : 'settings.local.json'}`
}

export async function writeScope(
  $: any,
  scope: Scope,
  id: string,
  value: boolean | undefined,
): Promise<void> {
  const cwd: string = await $.session.cwd()
  const home: string = await $.env.get('HOME')
  const path = settingsPath(scope, cwd, home)
  let text = ''
  try {
    text = await $.fs.read(path)
  } catch {
    text = ''
  }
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
