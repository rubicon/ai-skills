export type Scope = 'user' | 'project' | 'local'
export type ScopeValue = 'on' | 'off' | 'unset'
export type Source = Scope | 'flag' | 'policy'
export type Layers = Record<Source, Readonly<Record<string, unknown>>>
export type ScopeView = {
  user: ScopeValue
  project: ScopeValue
  local: ScopeValue
  effective: 'on' | 'off' | 'not set'
  decidedBy?: Source
  locked?: 'policy' | 'flag'
}

const PRECEDENCE: Source[] = ['policy', 'flag', 'local', 'project', 'user']

const valueOf = (layer: Readonly<Record<string, unknown>>, id: string): ScopeValue =>
  layer[id] === true ? 'on' : layer[id] === false ? 'off' : 'unset'

export function scopeView(
  layers: Layers,
  merged: Readonly<Record<string, unknown>>,
  id: string,
): ScopeView {
  const view: ScopeView = {
    user: valueOf(layers.user, id),
    project: valueOf(layers.project, id),
    local: valueOf(layers.local, id),
    effective: merged[id] === true ? 'on' : merged[id] === false ? 'off' : 'not set',
  }
  const decidedBy = PRECEDENCE.find(source => valueOf(layers[source], id) !== 'unset')
  if (decidedBy) view.decidedBy = decidedBy
  if (decidedBy === 'policy' || decidedBy === 'flag') view.locked = decidedBy
  return view
}

export function nextValue(v: ScopeValue): ScopeValue {
  return v === 'unset' ? 'on' : v === 'on' ? 'off' : 'unset'
}
