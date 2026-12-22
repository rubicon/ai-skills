import { expect, test } from 'claude-code/testing'
import { nextValue, scopeView, type Layers } from '../hooks/scopes'

const layers = (over: Partial<Layers> = {}): Layers => ({
  user: {},
  project: {},
  local: {},
  flag: {},
  policy: {},
  ...over,
})

test('unset everywhere', async () => {
  const v = scopeView(layers(), {}, 'demo@market')
  expect(v.user).toBe('unset')
  expect(v.project).toBe('unset')
  expect(v.local).toBe('unset')
  expect(v.effective).toBe('not set')
  expect(v.decidedBy).toBeUndefined()
  expect(v.locked).toBeUndefined()
})

test('user on, local off', async () => {
  const v = scopeView(
    layers({ user: { 'demo@market': true }, local: { 'demo@market': false } }),
    { 'demo@market': false },
    'demo@market',
  )
  expect(v.user).toBe('on')
  expect(v.local).toBe('off')
  expect(v.decidedBy).toBe('local')
  expect(v.effective).toBe('off')
  expect(v.locked).toBeUndefined()
})

test('policy decides', async () => {
  const v = scopeView(
    layers({ user: { 'demo@market': true }, policy: { 'demo@market': false } }),
    { 'demo@market': false },
    'demo@market',
  )
  expect(v.locked).toBe('policy')
  expect(v.decidedBy).toBe('policy')
  expect(v.effective).toBe('off')
})

test('flag decides', async () => {
  const v = scopeView(
    layers({ user: { 'demo@market': false }, flag: { 'demo@market': true } }),
    { 'demo@market': true },
    'demo@market',
  )
  expect(v.locked).toBe('flag')
  expect(v.decidedBy).toBe('flag')
  expect(v.effective).toBe('on')
})

test('builtin id', async () => {
  const v = scopeView(layers(), { 'x@builtin': true }, 'x@builtin')
  expect(v.effective).toBe('on')
  expect(v.user).toBe('unset')
  expect(v.decidedBy).toBeUndefined()
})

test('non-boolean values do not count', async () => {
  const v = scopeView(layers({ user: { 'demo@market': ['a'] } }), {}, 'demo@market')
  expect(v.user).toBe('unset')
  expect(v.decidedBy).toBeUndefined()
})

test('nextValue cycles', async () => {
  expect(nextValue('unset')).toBe('on')
  expect(nextValue('on')).toBe('off')
  expect(nextValue('off')).toBe('unset')
})
