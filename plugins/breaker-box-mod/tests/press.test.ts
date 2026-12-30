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
    clock: { sleep: async () => {}, after: (_ms: number, fn: () => void) => (fn(), { cancel: () => {} }) },
  }
  const settled = () => new Promise(resolve => setTimeout(resolve, 0))
  await press($, 'a@m', 'user').catch(() => {})
  await settled()
  await press($, 'a@m', 'user').catch(() => {})
  await settled()
  expect(written).toEqual(['/home/user/.claude/settings.json'])
})

// A press is a hook with a 10 s budget, and the dialog's wait was counted against it in Desktop. The press only takes the guard and hands the work to a timer.
test('a press returns before the dialog is answered, and holds the guard until it is', async () => {
  const timers: (() => void)[] = []
  const asks: string[] = []
  let answer: (value: string) => void = () => {}
  const $ = {
    ui: {
      invalidate: () => {},
      ask: (question: string) => {
        asks.push(question)
        return new Promise<string>(resolve => (answer = resolve))
      },
    },
    settings: { read: async () => ({ enabledPlugins: {} }) },
    clock: {
      after: (_ms: number, fn: () => void) => {
        timers.push(fn)
        return { cancel: () => {} }
      },
      sleep: async () => {},
    },
  }
  await press($, 'a@m', 'project')
  expect(timers.length).toBe(1)
  expect(asks.length).toBe(0)
  timers[0]()
  await new Promise(resolve => setTimeout(resolve, 0))
  expect(asks.length).toBe(1)
  await press($, 'b@m', 'project')
  expect(timers.length).toBe(1)
  answer('Cancel')
  await new Promise(resolve => setTimeout(resolve, 0))
  await press($, 'b@m', 'project')
  expect(timers.length).toBe(2)
  // the guard lives in the module: release it so the next test starts free
  timers[1]()
  await new Promise(resolve => setTimeout(resolve, 0))
  answer('Cancel')
  await new Promise(resolve => setTimeout(resolve, 0))
})

test('the timer work settles even when the last redraw throws', async () => {
  const timers: (() => unknown)[] = []
  const $ = {
    ui: {
      invalidate: () => {
        throw new Error('invalidate failed')
      },
      ask: async () => 'Cancel',
    },
    settings: { read: async () => ({ enabledPlugins: {} }) },
    clock: {
      after: (_ms: number, fn: () => unknown) => {
        timers.push(fn)
        return { cancel: () => {} }
      },
      sleep: async () => {},
    },
  }
  await press($, 'c@m', 'project')
  let rejected: unknown
  await Promise.resolve(timers[0]()).catch(error => (rejected = error))
  expect(rejected).toBeUndefined()
  await press($, 'c@m', 'project')
  expect(timers.length).toBe(2)
})
