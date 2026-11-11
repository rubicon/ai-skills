import { expect, test } from 'claude-code/testing'
import { pending, requestApply } from '../hooks/apply'
import { read, update } from 'claude-code'

const fakeEngine = (reply: () => Promise<unknown>) => {
  const store = new Map<string, { value: unknown; version: number }>()
  const keyOf = (ref: { plugin: string; key: string; id?: string }) => `${ref.plugin}/${ref.key}/${ref.id ?? ''}`
  return {
    state: {
      get: async (ref: { plugin: string; key: string; id?: string }) =>
        store.get(keyOf(ref)) ?? { value: undefined, version: 0 },
      set: async (
        ref: { plugin: string; key: string; id?: string },
        value: unknown,
        options?: { ifVersion?: number },
      ) => {
        const cur = store.get(keyOf(ref)) ?? { value: undefined, version: 0 }
        if (options?.ifVersion !== undefined && options.ifVersion !== cur.version) {
          return { isSet: false, version: cur.version }
        }
        store.set(keyOf(ref), { value, version: cur.version + 1 })
        return { isSet: true, version: cur.version + 1 }
      },
    },
    command: { run: reply },
  }
}

const refused = async () => ({ text: "/reload-plugins isn't available over a remote connection in this session." })

test('refused reload leaves pending', async () => {
  const $ = fakeEngine(refused)
  await requestApply($, 'a@m')
  expect(await read($, pending)).toEqual(['a@m'])
})

test('Reloaded reply clears all pending', async () => {
  const $ = fakeEngine(async () => ({ text: 'Reloaded: 3 plugins · 2 skills' }))
  await update($, pending, () => ['b@m'])
  await requestApply($, 'a@m')
  expect(await read($, pending)).toEqual([])
})

test('rejected command.run still leaves pending', async () => {
  const $ = fakeEngine(async () => {
    throw new Error('boom')
  })
  await requestApply($, 'a@m')
  expect(await read($, pending)).toEqual(['a@m'])
})

test('no duplicate ids', async () => {
  const $ = fakeEngine(refused)
  await requestApply($, 'a@m')
  await requestApply($, 'a@m')
  expect(await read($, pending)).toEqual(['a@m'])
})

test('reload is requested with no args', async () => {
  const calls: unknown[] = []
  const $ = fakeEngine(async () => ({ text: 'nope' }))
  $.command.run = async (arg: unknown) => {
    calls.push(arg)
    return { text: 'nope' }
  }
  await requestApply($, 'a@m')
  expect(calls).toEqual([{ command: 'reload-plugins', args: '' }])
})

test('an id added while a reload is in flight stays pending', async () => {
  let release!: () => void
  const gate = new Promise<void>(resolve => {
    release = resolve
  })
  let calls = 0
  const $ = fakeEngine(async () => {
    calls += 1
    if (calls === 1) {
      await gate
      return { text: 'Reloaded: 3 plugins · 2 skills' }
    }
    return { text: "/reload-plugins isn't available over a remote connection in this session." }
  })
  const first = requestApply($, 'a@m')
  await new Promise(resolve => setTimeout(resolve, 0))
  await requestApply($, 'b@m')
  release()
  await first
  expect(await read($, pending)).toEqual(['b@m'])
})
