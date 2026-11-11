import { expect, test } from 'claude-code/testing'
import { press } from '../hooks/pane'

test('a throw while redrawing does not leave the guard held', async () => {
  const written: string[] = []
  let failNext = true
  const $ = {
    ui: {
      invalidate: () => {
        if (failNext) {
          failNext = false
          throw new Error('invalidate failed')
        }
      },
    },
    settings: { read: async () => ({ enabledPlugins: {} }) },
    session: { root: async () => '/work/app' },
    env: { get: async (name: string) => (name === 'HOME' ? '/home/user' : undefined) },
    process: { run: async () => ({ exitCode: 128, stdout: '' }) },
    fs: {
      exists: async () => false,
      read: async () => '',
      write: async (path: string) => {
        written.push(path)
      },
    },
    clock: { sleep: async () => {} },
  }
  await press($, 'a@m', 'user').catch(() => {})
  await press($, 'a@m', 'user').catch(() => {})
  expect(written).toEqual(['/home/user/.claude/settings.json'])
})
