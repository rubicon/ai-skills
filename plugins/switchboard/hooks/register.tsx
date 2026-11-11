import type { Register } from 'claude-code'
import { renderPane } from './pane'

const PANE = 'mods'

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'mods',
      description: 'Turn each mod on or off at user, project and local scope',
    })

    return next(e)
  })

  on('command.run', { command: 'mods' }, async $ => {
    await $.ui.open({ id: PANE, title: 'Mods' })

    return { text: 'Mods pane opened.' }
  })

  on('ui.render', { component: 'Pane', requestId: PANE }, ($, e) => renderPane($, e))
}
