import { expect, mock, test } from 'claude-code/testing'

const HOME = '/home/user'
const CWD = '/work/app/sub'
const ROOT = '/work/app'
const REGISTRY = `${HOME}/.claude/plugins/installed_plugins.json`
const PATHS = {
  user: `${HOME}/.claude/settings.json`,
  project: `${ROOT}/.claude/settings.json`,
  local: `${ROOT}/.claude/settings.local.json`,
} as const
const ASK = 'This writes .claude/settings.json, which is committed to git (it will be created if missing). Write it?'

const PANE = {
  plugin: 'breaker-box-mod',
  component: 'Pane',
  requestId: 'mods',
  props: {
    title: 'Mods',
    isFocused: false,
    bodyColumns: 100,
    placement: 'dock',
    scroll: { offset: 0, bodyRows: 30 },
    view: {},
  },
} as const

type Kit = Parameters<Parameters<typeof test>[1]>
type Layer = Record<string, unknown>
type Source = 'user' | 'project' | 'local' | 'flag' | 'policy'
type World = {
  files: Map<string, string>
  layers: Record<Source, Layer>
  writes: { path: string; text: string }[]
  asks: string[]
  reloads: number
  opened: unknown[]
  registered: unknown[]
  answer: string
  reloadReply: string
  stale: boolean
  top?: string
  gitCalls: { argv: readonly string[]; init: unknown }[]
  gate?: Promise<void>
  clock: ReturnType<typeof mock.clock>
}

const modNames = ['alpha-band', 'beta-guard', 'managed-mod', 'breaker-box-mod']

// The hooks beneath the plugin stand for the engine: files, settings, the
// session, the question dialog and /reload-plugins.
function stage(on: Kit[1], over: Partial<World> = {}): World {
  const registry: Record<string, unknown> = {}
  const files = new Map<string, string>()
  for (const name of modNames) {
    registry[`${name}@m`] = [{ installPath: `/plugins/${name}` }]
    files.set(`/plugins/${name}/hooks/hooks.json`, JSON.stringify({ modules: ['./register.tsx'] }))
  }
  files.set(REGISTRY, JSON.stringify({ version: 2, plugins: registry }))
  const world: World = {
    files,
    layers: {
      user: { 'alpha-band@m': true, 'breaker-box-mod@m': true, 'gamma-tips@builtin': true },
      project: {},
      local: {},
      flag: {},
      policy: { 'managed-mod@m': true },
    },
    writes: [],
    asks: [],
    reloads: 0,
    gitCalls: [],
    opened: [],
    registered: [],
    answer: 'Write',
    reloadReply: "/reload-plugins isn't available over a remote connection in this session.",
    stale: false,
    clock: mock.clock(on),
    ...over,
  }
  const pathOf = (scope: keyof typeof PATHS) =>
    scope === 'local' && world.top ? `${world.top}/.claude/settings.local.json` : PATHS[scope]
  const scopeOf = (path: string) => (Object.keys(PATHS) as (keyof typeof PATHS)[]).find(s => pathOf(s) === path)

  on('session.cwd', () => ({ value: CWD }))
  on('session.root', () => ({ value: ROOT }))
  on('process.run', (_, e) => {
    world.gitCalls.push({ argv: e.argv, init: e.init })
    const ok = world.top !== undefined
    return {
      value: { exitCode: ok ? 0 : 128, stdout: ok ? `${world.top}\n` : '', stderr: '', isStdoutTruncated: false, isStderrTruncated: false },
    }
  })
  on('env.get', (_, e) => ({ value: e.name === 'HOME' ? HOME : undefined }))
  on('fs.exists', (_, e) => ({ value: world.files.has(e.path) }))
  on('fs.read', (_, e) => {
    const text = world.files.get(e.path)
    if (text === undefined) throw new Error('ENOENT')
    return { value: text }
  })
  on('fs.write', (_, e) => {
    world.writes.push({ path: e.path, text: e.text })
    world.files.set(e.path, e.text)
    const scope = scopeOf(e.path)
    // Claude Code re-reads the file it was just told changed.
    if (scope && !world.stale) world.layers[scope] = JSON.parse(e.text).enabledPlugins ?? {}
    return { value: undefined }
  })
  on('settings.read', (_, e) => {
    if (e.source) return { value: { enabledPlugins: world.layers[e.source] } }
    const merged = { ...world.layers.user, ...world.layers.project, ...world.layers.local, ...world.layers.flag, ...world.layers.policy }
    return { value: { enabledPlugins: merged } }
  })
  on('tool.call', async (_, e) => {
    world.asks.push(JSON.stringify(e))
    if (world.gate) await world.gate
    const question = (e as any).questions?.[0]?.question ?? ''
    return { result: { questions: [], answers: { [question]: world.answer } } } as any
  })
  on('command.run', (_, e) => {
    if (e.command === 'reload-plugins') world.reloads += 1
    return { text: world.reloadReply }
  })
  on('command.register', (_, e) => {
    world.registered.push(e)
    return { value: { command: 'mods' } }
  })
  on('ui.open', (_, e) => {
    world.opened.push(e)
    return { value: { isPlaced: true } }
  })
  return world
}

type Node = { type?: string; key?: string; props?: Record<string, any>; children?: Array<Node | string> }

const textOf = (node: Node | string): string =>
  typeof node === 'string' ? node : (node.children ?? []).map(textOf).join(' ')

function find(node: Node | string, match: (n: Node) => boolean): Node | undefined {
  if (typeof node === 'string') return undefined
  if (match(node)) return node
  for (const child of node.children ?? []) {
    const hit = find(child, match)
    if (hit) return hit
  }
  return undefined
}

async function drawn(ui: { drawn: () => Promise<unknown> }): Promise<Node> {
  return (await ui.drawn()) as Node
}

async function row(ui: { drawn: () => Promise<unknown> }, id: string): Promise<string> {
  const tree = await drawn(ui)
  const hit = find(tree, n => n.key === `row:${id}` || n.props?.key === `row:${id}`)
  return hit ? textOf(hit).replace(/\s+/g, ' ').trim() : ''
}

async function page(ui: { drawn: () => Promise<unknown> }): Promise<string> {
  return textOf(await drawn(ui)).replace(/\s+/g, ' ')
}

const SURFACES = ['terminal', 'desktop'] as const

test('rows draw with result and deciding scope', async ($, on) => {
  stage(on)
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const alpha = await row(ui, 'alpha-band@m')
    expect(alpha).toContain('alpha-band')
    expect(alpha).toContain('ON')
    expect(alpha).toContain('(user)')
    await ui.unmount()
  }
})

test('local press writes the expected text', async ($, on) => {
  const world = stage(on)
  world.files.set(PATHS.local, '{"model":"x"}\n')
  for (const surface of SURFACES) {
    world.writes.length = 0
    world.layers.local = {}
    world.files.set(PATHS.local, '{"model":"x"}\n')
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Button', key: 'alpha-band@m:local' })).toBeDefined()
    await ui.press({ key: 'alpha-band@m:local' })
    await world.clock.settle()
    expect(world.writes).toEqual([
      { path: PATHS.local, text: '{\n  "model": "x",\n  "enabledPlugins": {\n    "alpha-band@m": true\n  }\n}\n' },
    ])
    await ui.unmount()
  }
})

test('local press creates a missing file', async ($, on) => {
  const world = stage(on)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'alpha-band@m:local' })
  await world.clock.settle()
  expect(world.writes).toEqual([
    { path: PATHS.local, text: '{\n  "enabledPlugins": {\n    "alpha-band@m": true\n  }\n}\n' },
  ])
  await ui.unmount()
})

test('project press asks first; Cancel writes nothing', async ($, on) => {
  const world = stage(on, { answer: 'Cancel' })
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    await ui.press({ key: 'alpha-band@m:project' })
    await world.clock.settle()
    expect(world.asks.length).toBeGreaterThan(0)
    expect(world.asks[world.asks.length - 1]).toContain(ASK)
    expect(world.asks[world.asks.length - 1]).toContain('Breaker Box')
    expect(world.writes).toEqual([])
    await ui.unmount()
  }
})

test('project press, Write, writes the project file', async ($, on) => {
  const world = stage(on, { answer: 'Write' })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  await ui.press({ key: 'alpha-band@m:project' })
  await world.clock.settle()
  expect(world.asks.length).toBe(1)
  expect(world.writes).toEqual([
    { path: PATHS.project, text: '{\n  "enabledPlugins": {\n    "alpha-band@m": true\n  }\n}\n' },
  ])
  await ui.unmount()
})

test('locked and self rows have no buttons', async ($, on) => {
  stage(on)
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Button', key: 'managed-mod@m:user' })).toBeUndefined()
    expect(await ui.find({ type: 'Button', key: 'breaker-box-mod@m:user' })).toBeUndefined()
    expect(await row(ui, 'managed-mod@m')).toContain('locked: set by policy')
    expect(await row(ui, 'breaker-box-mod@m')).toContain('this mod; switch it with /plugin')
    await ui.unmount()
  }
})

test('second press while busy writes nothing', async ($, on) => {
  const world = stage(on)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const first = ui.press({ key: 'alpha-band@m:local' })
  const second = ui.press({ key: 'alpha-band@m:local' })
  await Promise.all([first, second])
  await world.clock.settle()
  expect(world.writes.length).toBe(1)
  await ui.unmount()
})

test('presses on two mods while a write is in flight write once', async ($, on) => {
  const world = stage(on, { stale: true })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const first = ui.press({ key: 'alpha-band@m:local' })
  await world.clock.advance(500)
  const second = ui.press({ key: 'beta-guard@m:local' })
  await world.clock.settle()
  expect(world.writes.length).toBe(1)
  expect(world.writes[0].text).toContain('alpha-band@m')
  expect(await row(ui, 'beta-guard@m')).toContain('busy')
  for (let i = 0; i < 25; i++) await world.clock.advance(500)
  await Promise.all([first, second])
  expect(await row(ui, 'beta-guard@m')).not.toContain('busy')
  await ui.unmount()
})

test('second project press while the dialog is open asks once', async ($, on) => {
  let release = () => {}
  const world = stage(on, { gate: new Promise<void>(resolve => (release = resolve)) })
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  const first = ui.press({ key: 'alpha-band@m:project' })
  await world.clock.settle()
  const second = ui.press({ key: 'beta-guard@m:project' })
  await world.clock.settle()
  expect(world.asks.length).toBe(1)
  expect(await row(ui, 'beta-guard@m')).toContain('busy')
  release()
  await Promise.all([first, second])
  await world.clock.settle()
  expect(world.writes.length).toBe(1)
  expect(world.writes[0].text).toContain('alpha-band@m')
  expect(await row(ui, 'beta-guard@m')).not.toContain('busy')
  await ui.unmount()
})

test('verify failure shows on the row and does not reload', async ($, on) => {
  const world = stage(on, { stale: true })
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const pressed = ui.press({ key: 'alpha-band@m:local' })
    for (let i = 0; i < 25; i++) await world.clock.advance(500)
    await pressed
    expect(await row(ui, 'alpha-band@m')).toContain('written, but Claude Code still reads')
    expect(world.reloads).toBe(0)
    await ui.unmount()
  }
})

test('a write that rejects shows on the row', async ($, on) => {
  const world = stage(on)
  world.files.set(PATHS.local, '{nope')
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'alpha-band@m:local' })
  await world.clock.settle()
  expect(await row(ui, 'alpha-band@m')).toContain('invalid JSON')
  expect(world.writes).toEqual([])
  expect(world.reloads).toBe(0)
  await ui.unmount()
})

test('pending marker shows after a refused reload', async ($, on) => {
  const world = stage(on)
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    await ui.press({ key: 'alpha-band@m:local' })
    await world.clock.settle()
    expect(world.reloads).toBeGreaterThan(0)
    expect(await row(ui, 'alpha-band@m')).toContain('takes effect next session')
    await ui.unmount()
  }
})

test('a Reloaded reply leaves no marker', async ($, on) => {
  const world = stage(on, { reloadReply: 'Reloaded: 3 plugins · 2 skills' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'alpha-band@m:local' })
  await world.clock.settle()
  expect(await row(ui, 'alpha-band@m')).not.toContain('takes effect next session')
  await ui.unmount()
})

test('inventory error replaces the list', async ($, on) => {
  const world = stage(on)
  world.files.set(REGISTRY, 'not json')
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    const text = await page(ui)
    expect(text).toContain('installed_plugins.json could not be read')
    expect(text).not.toContain('alpha-band')
    await ui.unmount()
  }
})

test('built-in marker', async ($, on) => {
  stage(on)
  for (const surface of SURFACES) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await row(ui, 'gamma-tips@builtin')).toContain('built-in')
    await ui.unmount()
  }
})

test('the row shows busy while its write is in flight', async ($, on) => {
  const world = stage(on, { stale: true })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const pressed = ui.press({ key: 'alpha-band@m:local' })
  await world.clock.advance(500)
  expect(await row(ui, 'alpha-band@m')).toContain('busy')
  for (let i = 0; i < 25; i++) await world.clock.advance(500)
  await pressed
  expect(await row(ui, 'alpha-band@m')).not.toContain('busy')
  await ui.unmount()
})

test('rows come in order: mods, built-ins, self', async ($, on) => {
  stage(on)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const text = await page(ui)
  const at = (name: string) => text.indexOf(name)
  expect(at('alpha-band')).toBeLessThan(at('managed-mod'))
  expect(at('managed-mod')).toBeLessThan(at('gamma-tips'))
  expect(at('gamma-tips')).toBeLessThan(at('breaker-box-mod'))
  await ui.unmount()
})

test('refresh re-reads', async ($, on) => {
  const world = stage(on)
  const ui = await $.ui.mount({ ...PANE, surface: 'desktop' })
  expect(await row(ui, 'alpha-band@m')).toContain('ON')
  world.layers.user = { ...world.layers.user, 'alpha-band@m': false }
  await ui.press({ key: 'refresh' })
  expect(await row(ui, 'alpha-band@m')).toContain('OFF')
  await ui.unmount()
})

test('the mods command opens the pane', async ($, on) => {
  const world = stage(on)
  on('session.start', (_, e) => ({ cwd: e.cwd }))
  await $.session.start({ cwd: CWD, surface: 'terminal', isInteractive: true })
  expect(world.registered).toEqual([
    { name: 'mods', description: 'Turn each mod on or off at user, project and local scope' },
  ])
  const reply = await $.command.run({ command: 'mods', args: '' })
  expect(reply.text).toBe('Mods pane opened.')
  expect(world.opened).toEqual([{ id: 'mods', title: 'Mods' }])
})

test('the project file and the header come from the session root, not the cwd', async ($, on) => {
  const world = stage(on)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const text = await page(ui)
  expect(text).toContain('project: app')
  expect(text).not.toContain('project: sub')
  await ui.press({ key: 'alpha-band@m:project' })
  await world.clock.settle()
  expect(world.writes.map(w => w.path)).toEqual([`${ROOT}/.claude/settings.json`])
  await ui.unmount()
})

test('the local file is at the git top-level when git answers', async ($, on) => {
  const world = stage(on, { top: '/work' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'alpha-band@m:local' })
  await world.clock.settle()
  expect(world.writes.map(w => w.path)).toEqual(['/work/.claude/settings.local.json'])
  expect(world.gitCalls).toEqual([{ argv: ['git', 'rev-parse', '--show-toplevel'], init: { cwd: ROOT } }])
  await ui.unmount()
})
