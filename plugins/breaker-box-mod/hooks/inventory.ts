import { configBase } from './paths'
import type { Layers, Source } from './scopes'

export type ModRow = { id: string; name: string; kind: 'mod' | 'builtin' | 'self' }

const SOURCES: Source[] = ['user', 'project', 'local', 'flag', 'policy']
const nameOf = (id: string): string => id.split('@')[0]
const byName = (a: ModRow, b: ModRow): number => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0)

export function parseRegistry(text: string): { id: string; installPath: string }[] {
  let root: any
  try {
    root = JSON.parse(text)
  } catch {
    throw new Error('installed_plugins.json could not be read')
  }
  const plugins = root?.plugins
  if (typeof plugins !== 'object' || plugins === null || Array.isArray(plugins)) {
    throw new Error('installed_plugins.json could not be read')
  }
  const seen = new Set<string>()
  const out: { id: string; installPath: string }[] = []
  for (const [id, installs] of Object.entries(plugins)) {
    const installPath = Array.isArray(installs) ? (installs[0] as any)?.installPath : undefined
    if (typeof installPath !== 'string' || seen.has(id)) continue
    seen.add(id)
    out.push({ id, installPath })
  }
  return out
}

export function isModHooks(text: string | null): boolean {
  if (text === null) return false
  try {
    const modules = JSON.parse(text)?.modules
    return Array.isArray(modules) && modules.length > 0
  } catch {
    return false
  }
}

export function buildInventory(
  entries: { id: string; hooksJson: string | null }[],
  layers: Layers,
  selfName: string,
): ModRow[] {
  const mods = new Map<string, ModRow>()
  let self: ModRow | undefined
  for (const { id, hooksJson } of entries) {
    if (!isModHooks(hooksJson) || mods.has(id) || self?.id === id) continue
    const row: ModRow = { id, name: nameOf(id), kind: 'mod' }
    if (row.name === selfName) self = { ...row, kind: 'self' }
    else mods.set(id, row)
  }
  const builtins = new Map<string, ModRow>()
  for (const source of SOURCES) {
    for (const id of Object.keys(layers[source])) {
      if (id.endsWith('@builtin') && !builtins.has(id)) {
        builtins.set(id, { id, name: nameOf(id), kind: 'builtin' })
      }
    }
  }
  return [...[...mods.values()].sort(byName), ...[...builtins.values()].sort(byName), ...(self ? [self] : [])]
}

export async function loadInventory($: any): Promise<{ rows: ModRow[] } | { error: string }> {
  let base: string
  try {
    base = await configBase($)
  } catch (error) {
    return { error: error instanceof Error ? error.message : String(error) }
  }
  const registryPath = `${base}/plugins/installed_plugins.json`
  let registry: { id: string; installPath: string }[]
  try {
    registry = parseRegistry(
      (await $.fs.exists(registryPath)) ? await $.fs.read(registryPath) : '',
    )
  } catch {
    return { error: 'installed_plugins.json could not be read' }
  }
  const entries: { id: string; hooksJson: string | null }[] = []
  for (const { id, installPath } of registry) {
    const path = `${installPath}/hooks/hooks.json`
    let hooksJson: string | null = null
    try {
      if (await $.fs.exists(path)) hooksJson = await $.fs.read(path)
    } catch {
      hooksJson = null
    }
    entries.push({ id, hooksJson })
  }
  const layers = {} as Layers
  for (const source of SOURCES) layers[source] = (await $.settings.read({ source }))?.enabledPlugins ?? {}
  return { rows: buildInventory(entries, layers, $.plugin.name) }
}
