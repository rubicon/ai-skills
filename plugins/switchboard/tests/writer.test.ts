import { expect, mock, test } from 'claude-code/testing'
import { editEnabled, settingsPath, verifyScope, writeScope } from '../hooks/writer'

test('sets a key and keeps other keys', async () => {
  const out = editEnabled('{"model":"x","enabledPlugins":{"a@m":true}}\n', 'b@m', false)
  expect(JSON.parse(out)).toEqual({ model: 'x', enabledPlugins: { 'a@m': true, 'b@m': false } })
  expect(out.endsWith('\n')).toBe(true)
  expect(out).toContain('\n  "model": "x"')
})

test('keeps other entries in order', async () => {
  const out = editEnabled('{"enabledPlugins":{"a":true,"b":true,"c":true}}', 'b', false)
  expect(Object.keys(JSON.parse(out).enabledPlugins)).toEqual(['a', 'b', 'c'])
})

test('removes the key for undefined', async () => {
  const out = editEnabled('{"enabledPlugins":{"a@m":true}}\n', 'a@m', undefined)
  expect(JSON.parse(out)).toEqual({ enabledPlugins: {} })
})

test('empty text becomes a new object', async () => {
  expect(editEnabled('', 'a@m', true)).toBe('{\n  "enabledPlugins": {\n    "a@m": true\n  }\n}\n')
})

test('no trailing newline stays without one', async () => {
  expect(editEnabled('{}', 'a@m', true).endsWith('\n')).toBe(false)
})

test('invalid JSON throws', async () => {
  expect(() => editEnabled('{nope', 'a@m', true)).toThrow('invalid JSON')
})

test('array throws not a JSON object', async () => {
  expect(() => editEnabled('[]', 'a@m', true)).toThrow('not a JSON object')
})

test('settingsPath for each scope', async () => {
  expect(settingsPath('user', '/work/app', '/home/user')).toBe('/home/user/.claude/settings.json')
  expect(settingsPath('project', '/work/app', '/home/user')).toBe('/work/app/.claude/settings.json')
  expect(settingsPath('local', '/work/app', '/home/user')).toBe('/work/app/.claude/settings.local.json')
})

const writes: string[] = []

const fakeEngine = (
  files: Record<string, string>,
  settings: unknown,
  sleep: (ms: number) => Promise<void>,
  readError?: Error,
) => ({
  session: { cwd: async () => '/work/app' },
  env: { get: async (name: string) => (name === 'HOME' ? '/home/user' : undefined) },
  fs: {
    exists: async (path: string) => path in files,
    read: async (path: string) => {
      if (readError) throw readError
      if (!(path in files)) throw new Error('failed: ENOENT')
      return files[path]
    },
    write: async (path: string, text: string) => {
      writes.push(path)
      files[path] = text
    },
  },
  settings: { read: async () => settings },
  clock: { sleep },
})

test('writeScope edits an existing file', async () => {
  const files = { '/work/app/.claude/settings.json': '{"model":"x"}\n' }
  await writeScope(fakeEngine(files, {}, async () => {}), 'project', 'a@m', true)
  expect(JSON.parse(files['/work/app/.claude/settings.json'])).toEqual({
    model: 'x',
    enabledPlugins: { 'a@m': true },
  })
})

test('writeScope treats a missing file as empty', async () => {
  const files: Record<string, string> = {}
  await writeScope(fakeEngine(files, {}, async () => {}), 'user', 'a@m', false)
  expect(files['/home/user/.claude/settings.json']).toBe('{\n  "enabledPlugins": {\n    "a@m": false\n  }\n}\n')
})

test('writeScope rethrows a read error that is not a missing file', async () => {
  writes.length = 0
  const files = { '/work/app/.claude/settings.json': '{"model":"x"}\n' }
  const $ = fakeEngine(files, {}, async () => {}, new Error('failed: EACCES'))
  await expect(writeScope($, 'project', 'a@m', true)).rejects.toThrow('EACCES')
  expect(writes).toEqual([])
  expect(files['/work/app/.claude/settings.json']).toBe('{"model":"x"}\n')
})

test('verifyScope times out', async (_$, on) => {
  const clock = mock.clock(on)
  const $ = fakeEngine({}, { enabledPlugins: { 'a@m': false } }, ms => clock.sleep(ms))
  const pending = verifyScope($, 'user', 'a@m', true)
  await clock.advance(10000)
  expect(await pending).toEqual({ ok: false, reads: false })
})

test('verifyScope succeeds when the value is read', async () => {
  const $ = fakeEngine({}, { enabledPlugins: { 'a@m': true } }, async () => {})
  expect(await verifyScope($, 'user', 'a@m', true)).toEqual({ ok: true })
})
