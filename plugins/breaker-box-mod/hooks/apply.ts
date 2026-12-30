import { atom, read, update } from 'claude-code'

export const pending = atom({ plugin: 'breaker-box-mod', key: 'pending' } as const, [], {
  shape: 'breaker-box-mod-1',
})

export function readPending($: any): Promise<string[]> {
  return read($, pending)
}

export async function requestApply($: any, id: string): Promise<void> {
  const before = await update($, pending, list => (list.includes(id) ? list : [...list, id]))
  try {
    const reply = await $.command.run({ command: 'reload-plugins', args: '' })
    if (typeof reply?.text === 'string' && reply.text.startsWith('Reloaded:')) {
      await update($, pending, list => list.filter(one => !before.includes(one)))
    }
  } catch {
    // the reload did not run; the id stays pending
  }
}
