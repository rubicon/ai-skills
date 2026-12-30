# breaker-box-mod design

- Renamed from switchboard to breaker-box-mod on 2026-11-11, before the first release.
- Status: design approved; spec awaiting review.
- Issue: https://github.com/rubicon/ai-skills/issues/211
- Date: 2026-11-11

## 1. Purpose

A Claude Code mod is a plugin with a hooks module (`hooks/hooks.json` naming `modules`). There is no
single place to see every installed mod and turn each one on or off. Existing switchboards toggle
only the mods that read the switchboard's own switch file, so a mod written by anyone else cannot be
switched.

`breaker-box-mod` is a mod that lists every installed mod and switches it through Claude Code's own
`enabledPlugins` setting, separately at user, project and local scope, showing which scope decides
the result.

## 2. Scope

**0.1.0** (this issue):

- One mod, `plugins/breaker-box-mod/`, with one command, `/mods`, which opens a pane titled **Mods**.
- Lists mods and `@builtin` entries; shows per-scope values and the effective result; switches a
  scope by editing one key; applies the change by reload where the surface allows it.

**Out of scope:**

- Installing, uninstalling or updating plugins.
- Plugin options (`pluginConfigs`).
- Plugins that are not mods.
- Plugins loaded from a folder (`--plugin-dir`, `CLAUDE_CODE_PLUGIN_DIRS`), which `enabledPlugins`
  does not govern.
- Other switchboards' switch files.

## 3. Approach

The breaker-box-mod reads and writes the settings files itself (`$.fs`), rather than calling the
`claude plugin enable|disable` CLI. Reasons:

- No dependency on locating the `claude` binary from a mod's process, which a Desktop-launched
  session may not have on `PATH`.
- No CLI quirk: once a local-scope entry exists, `claude plugin disable --scope project` fails with
  `not_installed_at_scope`.
- `@builtin` entries, which `claude plugin list` does not report, are handled the same way as every
  other mod.

The cost is that the writer depends on the settings file shape, which is documented
(https://code.claude.com/docs/en/settings), and on `installed_plugins.json`, which is not (see 4.1).

### 3.1 Spike findings (Claude Code 2.1.321, throwaway mod, not kept)

| Question | Finding |
|---|---|
| Can a mod read each scope separately? | Yes. `$.settings.read({ source })` returns one scope's settings for `user`, `project`, `local`, `flag` and `policy`. |
| Can a mod write the three settings files? | Yes. `$.fs.write` rewrote the user and local files with byte-identical results, and created a new project-style `.claude/settings.json`. |
| Does a changed `enabledPlugins` reach the engine? | Yes. `$.settings.read` showed the new value within 5 seconds of the write. |
| Does the change unload the mod? | No. The mod stayed loaded (its command stayed listed) until a reload. |
| Can a mod reload plugins? | Not in the Desktop app. `$.command.run({ command: 'reload-plugins' })` resolved with the text "/reload-plugins isn't available over a remote connection in this session." and did not reload. The same text answers the command typed by hand there. Not yet checked in a terminal session (see 8). |
| Does a pane work in the Desktop app? | Yes. `$.ui.open` resolved `{ isPlaced: true }`, and the pane stayed placed across a hot reload of the mod. |
| Does `/reload-plugins` work outside the Desktop app? | Yes. In `claude -p` it replied "Reloaded: N plugins · …". |
| Does a reload re-run an unchanged mod's `session.start`? | No. It ran once. The typings say a reload re-runs `session.start` for changed modules only, so a mod cannot detect its own reload that way. |
| How fast is a user-scope write seen? | 1267 ms until `$.settings.read({ source: 'user' })` returned a new key. The file was restored byte for byte afterwards. |
| Can a hooks module import a sibling file, and a test import a pure function? | Yes. `claude plugin validate` and `claude plugin test` both pass. |

## 4. Units

Each unit is its own file under `hooks/`, with one job, and is testable alone.

### 4.1 `inventory.ts` — which mods exist

- Reads `<config dir>/plugins/installed_plugins.json` (config dir: see 4.3), shaped
  `{ version, plugins: { "<name>@<marketplace>": [{ scope, installPath, version, ... }] } }`.
- An entry is a mod when `<installPath>/hooks/hooks.json` parses and its `modules` is a non-empty
  array.
- Adds every key ending in `@builtin` found in `enabledPlugins` at any scope.
- Marks the breaker-box-mod's own id as `self`.
- The registry file is undocumented. When it is missing or does not parse, `inventory` returns an
  error that the pane shows as such. It never guesses a list.
- An entry whose `hooks/hooks.json` is missing or unparseable is not a mod. It is skipped, not
  reported as an error.

### 4.2 `scopes.ts` — what each scope says (pure)

Input: the five scope objects from `$.settings.read({ source })` and a mod id. Output per mod:

- `user`, `project`, `local`: `on`, `off` or `unset`, from `enabledPlugins[id]` (`true`, `false`,
  absent).
- `effective`: `enabledPlugins[id]` from the merged `$.settings.read()`, shown `on` or `off`. When
  no scope has an entry, it is `not set` and the pane shows `not set`. The breaker-box-mod does not guess
  what the engine does with a plugin that has no entry.
- `decidedBy`: the highest-precedence scope that has an entry, by `policy` > `flag` > `local` >
  `project` > `user`. When none has an entry, it is absent.
- `locked`: `policy` or `flag` when that scope decides; otherwise absent.

### 4.3 `writer.ts` — change one key

- Config base: `await $.env.get('CLAUDE_CONFIG_DIR')` when set and non-empty, else
  `<await $.env.get('HOME')>/.claude`. The writer and the inventory share one helper for it. When
  neither yields a base, the user-scope write rejects with `HOME is not set` before any write, and
  `loadInventory` returns `{ error: 'HOME is not set' }`.
- Target file per scope:
  - user: `<config base>/settings.json`.
  - project: `<root>/.claude/settings.json`, where `<root>` is `await $.session.root()`. Claude Code
    reads the shared project file from the session's primary working directory, not from a
    subdirectory the session happens to be in.
  - local: `<top-level>/.claude/settings.local.json`, where `<top-level>` is the output of
    `git rev-parse --show-toplevel` run through `$.process.run` with `<root>` as its working
    directory. Claude Code keeps the local file at the repository root when a session starts in a
    subdirectory of a git repository. When git is missing, exits non-zero, prints nothing, or the
    top-level is the home directory, the local file is `<root>/.claude/settings.local.json`.
    (Claude Code's Windows and ownership-check exceptions are out of scope.) Source:
    https://code.claude.com/docs/en/settings.
  - The pane header shows the last segment of `<root>` as the project name.
- `editEnabled(text, id, value)` is pure: `value` is `true`, `false` or `undefined` (remove the key).
  - It parses `text`; empty text counts as `{}`. Anything that is not a JSON object is an error.
  - An `enabledPlugins` that is present but not an object (a string, array, `null` or number) is an error: `enabledPlugins is not an object`. Nothing is written.
  - It creates `enabledPlugins` when missing. Removing the last key leaves `enabledPlugins: {}`.
  - It keeps every other key and the key order, writes with 2-space indent, and keeps the original
    trailing newline (adds one when the text was empty).
- `write(scope, id, value)` reads the file (missing counts as empty), applies `editEnabled`, and
  writes at once.
- Verify: read `$.settings.read({ source: scope })` every 500 ms for up to 10 s until
  `enabledPlugins[id]` matches. On timeout the row reports `written, but Claude Code still reads <x>`.

### 4.4 `apply.ts` — put the change into effect

1. Add the mod id to `pending` in `$.state`.
2. Call `$.command.run({ command: 'reload-plugins', args: '' })`.
3. When the reply's text starts with `Reloaded:`, clear only the ids that were pending before this
   reload's `command.run`: the reload applied every write made up to that point. A mod switched while
   the reload was in flight stays pending. Any other reply (the Desktop refusal, changed wording) or
   a rejection keeps `pending`. Read this way, the reply can only err toward a stale marker that
   lasts until the next session, never toward hiding a change that has not taken effect.
4. `pending` lives in `$.state`, which is per session, so a new session starts with no markers.

A reload does not re-run an unchanged mod's `session.start` (3.1), so the breaker-box-mod cannot detect
its own reload. The reply text is the only signal.

### 4.5 `pane.tsx` — the pane

```
Mods  ·  project: example-app                              [Refresh]

alpha-band          ON   (user)       User [on]   Project [ – ]   Local [ – ]
beta-guard          OFF  (local)      User [on]   Project [ – ]   Local [off]   takes effect next session
gamma-tips          ON   (user)       User [on]   Project [ – ]   Local [ – ]   built-in
managed-mod         ON   (policy)     locked: set by policy
breaker-box-mod         ON   (user)       this mod; switch it with /plugin
```

- Columns: name, effective result, deciding scope in brackets, then one Button per scope. `–` is
  unset.
- A scope Button cycles `unset` → `on` → `off` → `unset`. Each Button has a stable `key` (`<id>:<scope>`)
  so a surface can find it again and the keyboard works in the terminal.
- Locked rows and the `self` row have no scope Buttons.
- Markers: `takes effect next session` (from `pending`), `built-in` (`@builtin` ids), and the last
  error for that row.
- Order: mods by name, then `@builtin` entries by name, then `self`.
- The pane re-reads on open, after each write, and on Refresh. It does not poll.

## 5. Data flow of one press

1. One busy guard covers every press. It is taken at the start of the press, before the project
   dialog, and released when the press ends. A press made while any write is in progress, on any mod,
   is refused, and the refused row shows `busy`.
2. The pane computes the next value from the scope's current value.
3. Project scope only: `$.ui.ask("This writes .claude/settings.json, which is committed to git (it
   will be created if missing). Write it?", { header: "Breaker Box", options: ["Write", "Cancel"] })`.
   Anything other than `Write` stops here and writes nothing.
4. `writer.write`, then verify (4.3).
5. `apply` (4.4).
6. Re-read and redraw.

## 6. Error handling

- Every failure shows on its own row in plain words and changes nothing else.
- No retries in a loop and no silent fallback.
- An inventory failure replaces the list with one line saying what could not be read.

**Known risk:** Claude Code also writes the user `settings.json` (for example `pluginConfigs`). The
read and write are milliseconds apart. The verify step detects Claude Code overwriting the
breaker-box-mod's key afterwards, but it cannot detect the breaker-box-mod overwriting a key another writer
changed between the breaker-box-mod's read and its write. The mod API offers no file lock.

## 7. Testing

Test-first, per unit.

- **Unit tests (pure functions):**
  - `scopes.ts`: unset everywhere; user on and local off; policy decides; flag decides; a
    `@builtin` id.
  - `editEnabled`: other keys, order, indent and trailing newline kept; `enabledPlugins` created;
    key removed; non-object JSON and invalid JSON refused; empty text.
  - `inventory`: modules found and not found; missing or bad `hooks.json` skipped; `@builtin` ids
    from settings; `self` marked; unreadable registry reported.
- **Mod tests (`claude plugin test`, `claude-code/testing`),** with hooks standing in for the engine
  at its boundary, as `plugins/session-id-mod/tests/` does:
  - rows draw on terminal and desktop;
  - a press writes the expected text;
  - a project press asks first, and Cancel writes nothing;
  - locked and `self` rows have no Buttons;
  - after a refused reload the marker shows, and after a `Reloaded:` reply it clears.
- **Live checks, recorded in the PR:**
  - Desktop: switch a mod off at local scope, see the marker, open a new session and see it off.
  - Terminal: the same switch clears the marker through `/reload-plugins`.
  - The project-scope dialog appears, and Cancel leaves no file.

**CI gap:** `.github/workflows/ci.yaml` and `scripts/` run neither `claude plugin test` nor
`claude plugin validate`, so mod tests (including `session-id-mod`'s) run locally only. Adding them
to CI is a separate issue.

## 8. Open items (resolved 2026-11-11)

1. ~~A successful `/reload-plugins` re-runs the breaker-box-mod's `session.start`.~~ It does not (3.1).
   Section 4.4 now clears the marker on a `Reloaded:` reply.
2. User-scope latency: 1267 ms, inside the 10 s verify window, which stands.

## 9. Packaging

- `plugins/breaker-box-mod/` holds:
  - `.claude-plugin/plugin.json` (`name`, `version: 0.1.0`, `description`, `types`);
  - `hooks/hooks.json` and `hooks/register.tsx`, plus the five unit files;
  - `types/index.d.ts`, declaring `pending` and `errors` under `PluginState`;
  - `tests/`, `README.md` and `CHANGELOG.md`.
- `.claude-plugin/marketplace.json` gets an entry. `release-please-config.json` and
  `.release-please-manifest.json` get the plugin's entries.
- `bash scripts/validate-skills.sh` and `bash scripts/check-no-personal-data.sh` pass. README
  examples are invented.
