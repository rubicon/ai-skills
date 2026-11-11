# breaker-box-mod 0.1.0 Implementation Plan

- Renamed from switchboard to breaker-box-mod on 2026-11-11, before the first release.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Claude Code mod whose `/mods` pane lists every installed mod and switches each one on or
off at user, project and local scope by editing `enabledPlugins`.

**Architecture:** There are five focused modules under `plugins/breaker-box-mod/hooks/`: `scopes.ts`,
`writer.ts`, `inventory.ts`, `apply.ts` and `pane.tsx`. `register.tsx` wires them to engine events.
The scope logic, the settings edit and the inventory parse are pure functions with plain unit tests.
I/O goes through `$.fs`, `$.settings.read`, `$.command.run` and `$.state`, and those parts are
tested with `claude plugin test`, which stands hooks in for the engine.

**Tech Stack:** TypeScript and TSX for the Claude Code mod API (2.1.321), using `claude-code/testing`
and `claude plugin test` / `claude plugin validate`.

**Spec:** `docs/specs/2026-11-11-breaker-box-mod-design.md` (issue https://github.com/rubicon/ai-skills/issues/211)

## Global Constraints

- Plugin folder: `plugins/breaker-box-mod/`. Plugin name `breaker-box-mod`. Starting version `0.1.0`. License `MIT`. Author `Dax Davis`. Homepage `https://github.com/rubicon/ai-skills`.
- Command `mods`; pane id `mods`; pane title `Mods`.
- Settings files: user `<HOME>/.claude/settings.json`; project `<cwd>/.claude/settings.json`; local `<cwd>/.claude/settings.local.json`. (Superseded at implementation: see spec 4.3.)
- Precedence: `policy` > `flag` > `local` > `project` > `user`.
- Verify: poll every `500` ms for up to `10000` ms.
- Project-scope confirm: question `This writes .claude/settings.json, which is committed to git (it will be created if missing). Write it?`, header `Breaker Box`, options `Write` and `Cancel`.
- Marker text: `takes effect next session`. Built-in marker: `built-in`. Self row text: `this mod; switch it with /plugin`. Locked text: `locked: set by policy` / `locked: set by flag`. Verify-failure text: `written, but Claude Code still reads <value>`.
- No polling timer in the pane. No retries in a loop.
- The engine may lay `.claude-plugin/types/` inside the plugin; never commit it.
- Examples in README and tests are invented, never copied from a real machine. `bash scripts/check-no-personal-data.sh` must pass.
- Commits are signed (`git commit -S`), carry no AI attribution, and are never pushed without Dax's approval.
- All commands run from the worktree root `worktrees/dev-211-breaker-box-mod-mod`.

## Review Focus

1. **A settings file that already has `enabledPlugins` with many entries.** Only the target key changes; the others keep their order (Task 3, `keeps other entries in order`).
2. **A press on a scope while a previous press is still verifying.** It is refused with `busy`, and no second write happens (Task 6, `second press while busy writes nothing`).
3. **A plugin id that appears in settings but is no longer installed.** It is not listed: only installed mods and `@builtin` ids appear (Task 4, `settings-only non-builtin id is not listed`).
4. **The local file missing on first use.** The press creates it with only `enabledPlugins` (Task 3, `empty text becomes a new object`; Task 6, `local press creates missing file`).
5. **The registry lists a plugin twice (user and project installs).** One row per id (Task 4, `duplicate install entries give one row`).

---

### Task 1: Verify the spec's open items (spec section 8) and multi-file modules

This is a check, not product code. It reuses the throwaway spike mod in the session's dev-mods folder
(`breaker-box-mod-spike`), or recreates it from the spike description in spec 3.1. Nothing from it is
committed.

**Files:**
- Modify: `docs/specs/2026-11-11-breaker-box-mod-design.md` (sections 3.1 and 8, results only)

- [ ] **Step 1: Check that a terminal reload re-runs `session.start`.** Dax runs `claude --plugin-dir <spike folder>` in a terminal, in a scratch folder, and types `/reload-plugins`. Expected: the spike log gets a second `session.start:` line timestamped after the reload. If no line appears, stop and revise spec 4.4 with Dax before Task 5.
- [ ] **Step 2: Measure user-scope latency.** Add a spike step that writes the dummy key `enabledPlugins["latency-probe@none"] = true` to the user file. It polls `$.settings.read({ source: 'user' })` every 250 ms and logs the elapsed ms when the key shows, then removes the key and confirms the file is byte-identical to its backup. Expected: under 10000 ms. If it's slower, raise the spec's verify window to the measured value times 2 and update Global Constraints.
- [ ] **Step 3: Check that a module can import a sibling file and a test can import a pure function.** Do this in a scratch copy of the spike: add `hooks/util.ts` exporting `export const one = (): number => 1`, import it from `register.tsx`, and add `tests/util.test.ts` asserting `one()` is `1`. Run `claude plugin validate <scratch>` and `claude plugin test <scratch>`. Expected: both pass. If imports fail, stop and tell Dax: the five-file layout has to change.
- [ ] **Step 4: Record the results** in spec 3.1 (new table rows) and section 8 (mark each item resolved, with the measured values).
- [ ] **Step 5: Commit**

```bash
git add docs/specs/2026-11-11-breaker-box-mod-design.md
git commit -S -m "docs: record breaker-box-mod open-item results (#211)"
```

---

### Task 2: Plugin scaffold and `scopes.ts`

**Files:**
- Create: `plugins/breaker-box-mod/.claude-plugin/plugin.json`: `name`, `version` `0.1.0`, `description` `"A /mods pane that turns each installed mod on or off at user, project and local scope."`, `author`, `homepage`, `license`, and `"types": "./types/index.d.ts"`.
- Create: `plugins/breaker-box-mod/hooks/hooks.json`: `{ "modules": ["./register.tsx"] }`
- Create: `plugins/breaker-box-mod/hooks/register.tsx` (an empty `register` for now)
- Create: `plugins/breaker-box-mod/types/index.d.ts` (`PluginState['breaker-box-mod']` with `pending: string[]`)
- Create: `plugins/breaker-box-mod/hooks/scopes.ts`
- Test: `plugins/breaker-box-mod/tests/scopes.test.ts`
- Modify: `.gitignore`: add `plugins/*/.claude-plugin/types/`

**Interfaces:**
- Produces, in `scopes.ts`:
  - `type Scope = 'user' | 'project' | 'local'`
  - `type ScopeValue = 'on' | 'off' | 'unset'`
  - `type Source = Scope | 'flag' | 'policy'`
  - `type Layers = Record<Source, Readonly<Record<string, unknown>>>`
  - `type ScopeView = { user: ScopeValue; project: ScopeValue; local: ScopeValue; effective: 'on' | 'off' | 'not set'; decidedBy?: Source; locked?: 'policy' | 'flag' }`
  - `scopeView(layers: Layers, merged: Readonly<Record<string, unknown>>, id: string): ScopeView`
  - `nextValue(v: ScopeValue): ScopeValue`, which cycles `unset` → `on` → `off` → `unset`

- [ ] **Step 1: Write the failing tests** in `tests/scopes.test.ts`:
  - `unset everywhere`: all three `unset`, `effective` `'not set'`, no `decidedBy`.
  - `user on, local off`: `decidedBy` `'local'`; `effective` taken from `merged` (`false` gives `'off'`).
  - `policy decides`: `policy` has `false`, user has `true`. `locked` and `decidedBy` are `'policy'`.
  - `flag decides`: `locked` is `'flag'`.
  - `builtin id`: `'x@builtin'` with only `merged` `true` gives `effective` `'on'`.
  - `nextValue cycles`: `unset` → `on` → `off` → `unset`.
- [ ] **Step 2: Run** `claude plugin test plugins/breaker-box-mod`. Expected: FAIL, because `scopes.ts` doesn't exist yet.
- [ ] **Step 3: Implement `scopeView` and `nextValue`** in `hooks/scopes.ts`. A value counts only when it is exactly `true` or `false`.
- [ ] **Step 4: Run** `claude plugin test plugins/breaker-box-mod` and `claude plugin validate plugins/breaker-box-mod`. Expected: PASS.
- [ ] **Step 5: Commit**: `feat(breaker-box-mod): scaffold plugin and per-scope view (#211)`.

---

### Task 3: `writer.ts`, the settings edit, write and verify

**Files:**
- Create: `plugins/breaker-box-mod/hooks/writer.ts`
- Test: `plugins/breaker-box-mod/tests/writer.test.ts`

**Interfaces:**
- Consumes: `Scope` from `scopes.ts`.
- Produces:
  - `editEnabled(text: string, id: string, value: boolean | undefined): string`. It throws `Error('invalid JSON')` or `Error('not a JSON object')`.
  - `settingsPath(scope: Scope, cwd: string, home: string): string`
  - `writeScope($, scope: Scope, id: string, value: boolean | undefined): Promise<void>`. `cwd` comes from the session, `home` from `await $.env.get('HOME')`, and a missing file counts as `''`. (Superseded at implementation: see spec 4.3.)
  - `verifyScope($, scope: Scope, id: string, value: boolean | undefined): Promise<{ ok: true } | { ok: false; reads: unknown }>`, which polls 500 ms for up to 10000 ms with `$.clock.sleep`.

- [ ] **Step 1: Write the failing tests:**
  - `sets a key and keeps other keys`: input `{"model":"x","enabledPlugins":{"a@m":true}}\n` with `b@m`/`false` gives an object deep-equal to `{model:'x', enabledPlugins:{'a@m':true,'b@m':false}}`, text ending in `\n`, 2-space indent.
  - `keeps other entries in order`: keys `a`, `b` and `c`; setting `b` leaves `Object.keys` order `a,b,c`.
  - `removes the key for undefined`: the last key removed leaves `enabledPlugins: {}`.
  - `empty text becomes a new object`: `''` gives `{\n  "enabledPlugins": {\n    "a@m": true\n  }\n}\n`.
  - `no trailing newline stays without one`.
  - `invalid JSON throws`, and `array throws 'not a JSON object'`.
  - `settingsPath` for each scope, with cwd `/work/app` and home `/home/u`. (Superseded at implementation: see spec 4.3.)
  - `verifyScope times out`: the `settings.read` stand-in never returns the value. Advance the mocked clock 10000 ms; the result is `{ ok: false, reads: <stand-in value> }`.
- [ ] **Step 2: Run** `claude plugin test plugins/breaker-box-mod`. Expected: FAIL.
- [ ] **Step 3: Implement** the four functions in `hooks/writer.ts`. `editEnabled` uses `JSON.parse` and `JSON.stringify(obj, null, 2)`; assigning to an existing key keeps the insertion order.
- [ ] **Step 4: Run** the tests. Expected: PASS.
- [ ] **Step 5: Commit**: `feat(breaker-box-mod): edit one enabledPlugins key per settings file (#211)`.

---

### Task 4: `inventory.ts`, which mods exist

**Files:**
- Create: `plugins/breaker-box-mod/hooks/inventory.ts`
- Test: `plugins/breaker-box-mod/tests/inventory.test.ts`

**Interfaces:**
- Consumes: `Layers` from `scopes.ts`.
- Produces:
  - `type ModRow = { id: string; name: string; kind: 'mod' | 'builtin' | 'self' }`. `name` is the id before `@`.
  - `parseRegistry(text: string): { id: string; installPath: string }[]`. It throws `Error('installed_plugins.json could not be read')` when `plugins` is not an object, and it de-duplicates by id, keeping the first entry.
  - `isModHooks(text: string | null): boolean`: true when the text parses and `modules` is a non-empty array.
  - `buildInventory(entries: { id: string; hooksJson: string | null }[], layers: Layers, selfName: string): ModRow[]`. Order: `mod` rows by name, then `builtin` rows by name, then `self`.
  - `loadInventory($): Promise<{ rows: ModRow[] } | { error: string }>`. It reads `<HOME>/.claude/plugins/installed_plugins.json`, then each `<installPath>/hooks/hooks.json` (a missing file counts as `null`), then the five layers. `selfName` is `$.plugin.name`.

- [ ] **Step 1: Write the failing tests:**
  - `modules found`: kind `mod`.
  - `no modules key is not a mod`.
  - `missing hooks.json is skipped`.
  - `builtin from any layer`: `x@builtin` in `project` only gives one `builtin` row.
  - `settings-only non-builtin id is not listed`.
  - `self marked`: the id `breaker-box-mod@anything` gives kind `self`, placed last.
  - `duplicate install entries give one row`.
  - `unreadable registry`: `parseRegistry('{}')` throws the exact message.
  - `order`: mods `b`, `a`, builtin `c@builtin` and self give `a, b, c, breaker-box-mod`.
- [ ] **Step 2: Run** the tests. Expected: FAIL.
- [ ] **Step 3: Implement** in `hooks/inventory.ts`.
- [ ] **Step 4: Run** the tests. Expected: PASS.
- [ ] **Step 5: Commit**: `feat(breaker-box-mod): list installed mods and built-in entries (#211)`.

---

### Task 5: `apply.ts`, reload or pending

**Files:**
- Create: `plugins/breaker-box-mod/hooks/apply.ts`
- Test: `plugins/breaker-box-mod/tests/apply.test.ts`

**Interfaces:**
- Produces:
  - atom `pending` (`string[]`, initially `[]`), keyed under plugin `breaker-box-mod`, with shape tag `'breaker-box-mod-1'`.
  - `requestApply($, id: string): Promise<void>`. It adds `id` to `pending` (no duplicates), then calls `$.command.run({ command: 'reload-plugins', args: '' })`. When the reply's `text` starts with `Reloaded:`, it sets `pending` to `[]`. Any other reply, or a rejection (caught), leaves `pending` as it is. (Superseded at implementation: see spec 4.4.)

- [ ] **Step 1: Write the failing tests:**
  - `refused reload leaves pending`: the `command.run` stand-in answers `{ text: "/reload-plugins isn't available over a remote connection in this session." }`. Then `pending` is `['a@m']`.
  - `Reloaded reply clears all pending`: `pending` seeded `['b@m']`; the stand-in answers `{ text: 'Reloaded: 3 plugins · 2 skills' }`. After `requestApply($, 'a@m')`, `pending` is `[]`. (Superseded at implementation: see spec 4.4.)
  - `rejected command.run still leaves pending`.
  - `no duplicate ids`: two refused applies of `a@m` give `['a@m']`.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `apply.ts`.
- [ ] **Step 4: Run.** Expected: PASS.
- [ ] **Step 5: Commit**: `feat(breaker-box-mod): apply by reload, else mark pending (#211)`.

---

### Task 6: `pane.tsx`, the `/mods` command and the press flow

**Files:**
- Create: `plugins/breaker-box-mod/hooks/pane.tsx`
- Modify: `plugins/breaker-box-mod/hooks/register.tsx`
- Modify: `plugins/breaker-box-mod/types/index.d.ts` (add `errors: Record<string, string>`)
- Test: `plugins/breaker-box-mod/tests/pane.test.tsx`

**Interfaces:**
- Consumes everything above.
- Produces:
  - `press($, id: string, scope: Scope): Promise<void>`. It runs spec section 5 in order: next value, then the project confirm, then a `busy` guard (a module-level `Set<string>` of ids in flight), then `writeScope`, then `verifyScope`, then `requestApply` (only when verified), then `$.ui.invalidate('ui.render')`. (Superseded at implementation: see spec 5.)
  - A row error lives in the atom `errors` (`Record<string, string>`), with the error message or the verify-failure text, and is cleared on that id's next successful press.
  - Button keys: `<id>:<scope>` for the scope buttons, `refresh` for Refresh.
- `register.tsx`:
  - In `session.start`, call `$.command.register({ name: 'mods', description: 'Turn each mod on or off at user, project and local scope' })`.
  - Answer `command.run` on `{ command: 'mods' }` with `$.ui.open({ id: 'mods', title: 'Mods' })` and `{ text: 'Mods pane opened.' }`.
  - Answer `ui.render` on `{ component: 'Pane', requestId: 'mods' }` with the pane.

- [ ] **Step 1: Write the failing tests.** Loop each one over `['terminal', 'desktop'] as const` where it draws. The `fs.read`, `fs.write`, `settings.read`, `env.get`, `ui.ask` and `command.run` stand-ins hold invented data.
  - `rows draw with result and deciding scope`: the row `alpha-band` shows `ON` and `(user)`.
  - `local press writes the expected text`: pressing `alpha-band@m:local` writes `enabledPlugins["alpha-band@m"] = true` (the cycle runs from `unset` to `on`) to the local path.
  - `local press creates missing file`.
  - `project press asks first; Cancel writes nothing`: the `ui.ask` stand-in answers `Cancel`, and there are no `fs.write` calls.
  - `project press, Write, writes the project file`.
  - `locked and self rows have no buttons`: no Button with key `managed-mod@m:user` and none with `breaker-box-mod@m:user`.
  - `second press while busy writes nothing`: two presses without awaiting the first give exactly one `fs.write`.
  - `verify failure shows on the row`: the text `written, but Claude Code still reads` appears.
  - `pending marker shows after refused reload`.
  - `inventory error replaces the list`: a bad registry shows `installed_plugins.json could not be read`.
  - `built-in marker`: the row `gamma-tips@builtin` shows `built-in`.
  - `refresh re-reads`: change the `settings.read` stand-in, press `refresh`, and the row shows the new value.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement** `pane.tsx` and wire `register.tsx`.
- [ ] **Step 4: Run** `claude plugin test plugins/breaker-box-mod` and `claude plugin validate plugins/breaker-box-mod`. Expected: PASS, and validate reports no refusals.
- [ ] **Step 5: Commit**: `feat(breaker-box-mod): /mods pane with per-scope switches (#211)`.

---

### Task 7: Packaging, live checks, PR preparation

**Files:**
- Create: `plugins/breaker-box-mod/README.md`: what it does, the install line `/plugin install breaker-box-mod@rubicon`, usage, the scope and precedence table, the Desktop "takes effect next session" note, and invented examples.
- Create: `plugins/breaker-box-mod/CHANGELOG.md`: Keep a Changelog, with one entry `## 0.1.0 (2026-11-11)` and no `## [Unreleased]`.
- Modify: `.claude-plugin/marketplace.json`: append `{ "name": "breaker-box-mod", "source": "./plugins/breaker-box-mod", "description": "<plugin.json description>" }`.
- Modify: `release-please-config.json`: add `plugins/breaker-box-mod` with the JSON `extra-files` entry for `$.version`, matching `session-id-mod`.
- Modify: `.release-please-manifest.json`: add `"plugins/breaker-box-mod": "0.1.0"`.

- [ ] **Step 1: Run** `bash scripts/validate-skills.sh` and `bash scripts/check-no-personal-data.sh`. Expected: both exit 0.
- [ ] **Step 2: Commit**: `feat(breaker-box-mod): package plugin for the rubicon marketplace (#211)`.
- [ ] **Step 3: Live check in Desktop.** Load with `--plugin-dir` or install from the branch. Switch an invented test mod off at local scope, then:
  - see `takes effect next session`;
  - open a new session and see it off;
  - restore it to its previous value;
  - press a project-scope button, choose Cancel, and confirm no `.claude/settings.json` appears.

  Record the results for the PR body.
- [ ] **Step 4: Live check in a terminal.** The same switch clears the marker through `/reload-plugins`. Record it.
- [ ] **Step 5: Ask Dax** for approval to push `dev/211-breaker-box-mod-mod` and open the PR. Title: `feat(breaker-box-mod): /mods pane to switch mods per scope`. The body has `Closes #211`, the test summary and the live-check results. Push only on his yes.
