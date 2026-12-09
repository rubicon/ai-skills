import { expect, mock, test } from 'claude-code/testing'
import { editEnabled, verifyScope, writeScope } from '../hooks/writer'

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

const writes: string[] = []

type Over = {
  cwd?: string
  root?: string
  env?: Record<string, string | undefined>
  git?: (argv: readonly string[], init: any) => Promise<{ exitCode: number; stdout: string }>
}

const noGit = async () => ({ exitCode: 128, stdout: '' })

const fakeEngine = (
  files: Record<string, string>,
  settings: unknown,
  sleep: (ms: number) => Promise<void>,
  readError?: Error,
  over: Over = {},
) => {
  const env = over.env ?? { HOME: '/home/user' }
  return {
    session: { cwd: async () => over.cwd ?? '/work/app', root: async () => over.root ?? '/work/app' },
    env: { get: async (name: string) => env[name] },
    process: { run: over.git ?? noGit },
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
  }
}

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

test('the project file is under the session root, not the cwd', async () => {
  const files: Record<string, string> = {}
  const $ = fakeEngine(files, {}, async () => {}, undefined, { cwd: '/work/app/sub', root: '/work/app' })
  await writeScope($, 'project', 'a@m', true)
  expect(Object.keys(files)).toEqual(['/work/app/.claude/settings.json'])
})

test('the local file is at the git top-level when git answers', async () => {
  const files: Record<string, string> = {}
  const calls: { argv: readonly string[]; init: any }[] = []
  const $ = fakeEngine(files, {}, async () => {}, undefined, {
    root: '/work/app/sub',
    git: async (argv, init) => {
      calls.push({ argv, init })
      return { exitCode: 0, stdout: '/work/app\n' }
    },
  })
  await writeScope($, 'local', 'a@m', true)
  expect(Object.keys(files)).toEqual(['/work/app/.claude/settings.local.json'])
  expect(calls).toEqual([{ argv: ['git', 'rev-parse', '--show-toplevel'], init: { cwd: '/work/app/sub' } }])
})

test('the local file is under the root when git fails, is missing or answers nothing', async () => {
  const answers = [
    async () => ({ exitCode: 128, stdout: '' }),
    async () => ({ exitCode: 0, stdout: '  \n' }),
    async () => {
      throw new Error('spawn git ENOENT')
    },
  ]
  for (const git of answers) {
    const files: Record<string, string> = {}
    const $ = fakeEngine(files, {}, async () => {}, undefined, { root: '/work/app/sub', git })
    await writeScope($, 'local', 'a@m', true)
    expect(Object.keys(files)).toEqual(['/work/app/sub/.claude/settings.local.json'])
  }
})

test('the local file is under the root when the git top-level is HOME', async () => {
  const files: Record<string, string> = {}
  const $ = fakeEngine(files, {}, async () => {}, undefined, {
    root: '/home/user/notes',
    git: async () => ({ exitCode: 0, stdout: '/home/user\n' }),
  })
  await writeScope($, 'local', 'a@m', true)
  expect(Object.keys(files)).toEqual(['/home/user/notes/.claude/settings.local.json'])
})

test('the user file is under CLAUDE_CONFIG_DIR when it is set', async () => {
  const files: Record<string, string> = {}
  const $ = fakeEngine(files, {}, async () => {}, undefined, {
    env: { HOME: '/home/user', CLAUDE_CONFIG_DIR: '/cfg/claude' },
  })
  await writeScope($, 'user', 'a@m', true)
  expect(Object.keys(files)).toEqual(['/cfg/claude/settings.json'])
})

test('an empty CLAUDE_CONFIG_DIR falls back to HOME', async () => {
  const files: Record<string, string> = {}
  const $ = fakeEngine(files, {}, async () => {}, undefined, { env: { HOME: '/home/user', CLAUDE_CONFIG_DIR: '' } })
  await writeScope($, 'user', 'a@m', true)
  expect(Object.keys(files)).toEqual(['/home/user/.claude/settings.json'])
})

test('with neither CLAUDE_CONFIG_DIR nor HOME the user write rejects before any write', async () => {
  writes.length = 0
  const files: Record<string, string> = {}
  const $ = fakeEngine(files, {}, async () => {}, undefined, { env: {} })
  await expect(writeScope($, 'user', 'a@m', true)).rejects.toThrow('HOME is not set')
  expect(writes).toEqual([])
  expect(files).toEqual({})
})

test('an enabledPlugins that is not an object throws', async () => {
  for (const bad of ['"x"', '[]', 'null', '3']) {
    expect(() => editEnabled(`{"enabledPlugins":${bad}}`, 'a@m', true)).toThrow('enabledPlugins is not an object')
  }
})
