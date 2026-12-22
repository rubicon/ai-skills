import { expect, test } from 'claude-code/testing'
import { buildInventory, isModHooks, loadInventory, parseRegistry } from '../hooks/inventory'
import type { Layers } from '../hooks/scopes'

const empty = (): Layers => ({ user: {}, project: {}, local: {}, flag: {}, policy: {} })
const MOD = '{"modules":["./register.tsx"]}'

test('modules found is a mod', async () => {
  expect(buildInventory([{ id: 'a@m', hooksJson: MOD }], empty(), 'breaker-box-mod')).toEqual([
    { id: 'a@m', name: 'a', kind: 'mod' },
  ])
})

test('no modules key is not a mod', async () => {
  expect(isModHooks('{"hooks":{}}')).toBe(false)
  expect(isModHooks('{"modules":[]}')).toBe(false)
  expect(isModHooks('{nope')).toBe(false)
  expect(buildInventory([{ id: 'a@m', hooksJson: '{"hooks":{}}' }], empty(), 'breaker-box-mod')).toEqual([])
})

test('missing hooks.json is skipped', async () => {
  expect(isModHooks(null)).toBe(false)
  expect(buildInventory([{ id: 'a@m', hooksJson: null }], empty(), 'breaker-box-mod')).toEqual([])
})

test('builtin from any layer', async () => {
  const layers = { ...empty(), project: { 'x@builtin': true } }
  expect(buildInventory([], layers, 'breaker-box-mod')).toEqual([{ id: 'x@builtin', name: 'x', kind: 'builtin' }])
})

test('settings-only non-builtin id is not listed', async () => {
  const layers = { ...empty(), user: { 'ghost@m': true } }
  expect(buildInventory([], layers, 'breaker-box-mod')).toEqual([])
})

test('self marked and placed last', async () => {
  const rows = buildInventory(
    [{ id: 'breaker-box-mod@anything', hooksJson: MOD }, { id: 'a@m', hooksJson: MOD }],
    empty(),
    'breaker-box-mod',
  )
  expect(rows).toEqual([
    { id: 'a@m', name: 'a', kind: 'mod' },
    { id: 'breaker-box-mod@anything', name: 'breaker-box-mod', kind: 'self' },
  ])
})

test('duplicate install entries give one row', async () => {
  const text = JSON.stringify({
    version: 2,
    plugins: {
      'a@m': [
        { scope: 'user', installPath: '/home/user/.claude/plugins/cache/m/a/1' },
        { scope: 'project', installPath: '/home/user/.claude/plugins/cache/m/a/2' },
      ],
    },
  })
  expect(parseRegistry(text)).toEqual([{ id: 'a@m', installPath: '/home/user/.claude/plugins/cache/m/a/1' }])
  expect(
    buildInventory(
      [{ id: 'a@m', hooksJson: MOD }, { id: 'a@m', hooksJson: MOD }],
      empty(),
      'breaker-box-mod',
    ),
  ).toHaveLength(1)
})

test('unreadable registry', async () => {
  expect(() => parseRegistry('{}')).toThrow('installed_plugins.json could not be read')
})

test('order', async () => {
  const layers = { ...empty(), user: { 'c@builtin': true } }
  const rows = buildInventory(
    [
      { id: 'breaker-box-mod@m', hooksJson: MOD },
      { id: 'b@m', hooksJson: MOD },
      { id: 'a@m', hooksJson: MOD },
    ],
    layers,
    'breaker-box-mod',
  )
  expect(rows.map(r => r.name)).toEqual(['a', 'b', 'c', 'breaker-box-mod'])
})

const fakeEngine = (
  files: Record<string, string>,
  unreadable: string[] = [],
  env: Record<string, string | undefined> = { HOME: '/home/user' },
) => ({
  plugin: { name: 'breaker-box-mod' },
  env: { get: async (name: string) => env[name] },
  fs: {
    exists: async (path: string) => path in files || unreadable.includes(path),
    read: async (path: string) => {
      if (unreadable.includes(path)) throw new Error('failed: EACCES')
      if (!(path in files)) throw new Error('failed: ENOENT')
      return files[path]
    },
  },
  settings: { read: async ({ source }: { source: string }) => (source === 'user' ? { enabledPlugins: { 'c@builtin': true } } : {}) },
})

test('loadInventory reads registry, hooks.json files and layers', async () => {
  const files = {
    '/home/user/.claude/plugins/installed_plugins.json': JSON.stringify({
      plugins: {
        'a@m': [{ installPath: '/p/a' }],
        'cmd@m': [{ installPath: '/p/cmd' }],
        'none@m': [{ installPath: '/p/none' }],
      },
    }),
    '/p/a/hooks/hooks.json': MOD,
    '/p/cmd/hooks/hooks.json': '{"hooks":{}}',
  }
  const result = await loadInventory(fakeEngine(files))
  expect(result).toEqual({
    rows: [
      { id: 'a@m', name: 'a', kind: 'mod' },
      { id: 'c@builtin', name: 'c', kind: 'builtin' },
    ],
  })
})

test('loadInventory reports an unreadable registry', async () => {
  const files = { '/home/user/.claude/plugins/installed_plugins.json': '{}' }
  expect(await loadInventory(fakeEngine(files))).toEqual({ error: 'installed_plugins.json could not be read' })
})

test('loadInventory skips a hooks.json that exists but cannot be read', async () => {
  const files = {
    '/home/user/.claude/plugins/installed_plugins.json': JSON.stringify({
      plugins: { 'a@m': [{ installPath: '/p/a' }], 'bad@m': [{ installPath: '/p/bad' }] },
    }),
    '/p/a/hooks/hooks.json': MOD,
  }
  const result = await loadInventory(fakeEngine(files, ['/p/bad/hooks/hooks.json']))
  expect(result).toEqual({
    rows: [
      { id: 'a@m', name: 'a', kind: 'mod' },
      { id: 'c@builtin', name: 'c', kind: 'builtin' },
    ],
  })
})

test('loadInventory reads the registry under CLAUDE_CONFIG_DIR when it is set', async () => {
  const files = {
    '/cfg/claude/plugins/installed_plugins.json': JSON.stringify({ plugins: { 'a@m': [{ installPath: '/p/a' }] } }),
    '/p/a/hooks/hooks.json': MOD,
  }
  const result = await loadInventory(fakeEngine(files, [], { HOME: '/home/user', CLAUDE_CONFIG_DIR: '/cfg/claude' }))
  expect(result).toEqual({
    rows: [
      { id: 'a@m', name: 'a', kind: 'mod' },
      { id: 'c@builtin', name: 'c', kind: 'builtin' },
    ],
  })
})

test('loadInventory reports HOME is not set when no base exists', async () => {
  expect(await loadInventory(fakeEngine({}, [], {}))).toEqual({ error: 'HOME is not set' })
})
