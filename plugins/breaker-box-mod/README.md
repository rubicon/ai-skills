# breaker-box-mod

A Claude Code mod that adds a `/mods` command. It opens a pane listing every installed mod, with each mod's effective on/off state, the scope that decides it, and one button per scope to switch it. The switch is Claude Code's own `enabledPlugins` setting, so it works on a mod written by anyone, not only on mods that read a switch file of their own.

A mod is an installed plugin whose `hooks/hooks.json` names `modules`.

## Install

```bash
/plugin marketplace add rubicon/ai-skills
/plugin install breaker-box-mod@rubicon
```

Requires a Claude Code release that runs mods. Tested on Claude Code 2.1.321 and on macOS only; not run on earlier versions or other systems. Start a new session after installing so the mod loads, then type `/mods`.

## Usage

The pane has one row per mod:

```text
alpha-band          ON   (user)       User [on]   Project [–]   Local [–]
beta-guard          OFF  (local)      User [on]   Project [–]   Local [off]   takes effect next session
managed-mod         ON   (policy)     locked: set by policy
gamma-tips          ON   (user)       User [on]   Project [–]   Local [–]     built-in
breaker-box-mod         ON   (user)       this mod; switch it with /plugin
```

- The word after the name is the effective result. `not set` means no scope has an entry for that mod; the pane does not guess what Claude Code does then.
- The word in parentheses is the scope that decides the result.
- Each scope button shows that scope's value (`on`, `off`, or `–` for unset). Pressing it cycles unset, then on, then off, then unset.
- Rows are ordered mods by name, then built-in entries by name, then breaker-box-mod itself.
- The pane reads when it opens, after each press, and on Refresh. It does not poll.

### Scopes and precedence

| Scope | File | Notes |
|---|---|---|
| User | `<config dir>/settings.json` | All your projects |
| Project | `<project root>/.claude/settings.json` | Committed to git, so the pane asks before writing it |
| Local | `<git root>/.claude/settings.local.json` | This project, this machine |

`<config dir>` is `CLAUDE_CONFIG_DIR` when that is set, else `~/.claude`. `<project root>` is the session's project root, where the session started (or where `/cd` took it), not a subdirectory the shell moved to. `<git root>` is the top level of the git repository containing the project root; outside git, or when that top level is your home directory, the local file is under the project root instead.

When scopes disagree, the highest-precedence scope with an entry wins: policy, then a `--settings` flag, then local, then project, then user. A row decided by policy or a `--settings` flag shows `locked: set by <source>` and has no buttons. The breaker-box-mod's own row has none either.

## Behavior and limits

- **Project scope asks first.** The dialog says it writes `.claude/settings.json`, which is committed to git, and that the file is created if missing. Cancel writes nothing.
- **One press at a time.** While any write is in progress, a press on any mod is refused and its row shows `busy`.
- **Verify, then reload.** After a write the mod checks that Claude Code reads the new value, waiting up to 10 seconds, then runs `/reload-plugins`. If Claude Code still reads another value, the row says `written, but Claude Code still reads <value>`.
- **Claude Desktop.** `/reload-plugins` is refused there, so the row shows `takes effect next session`. The setting is saved; a new session picks it up. The marker clears only when a reload replies `Reloaded:`; any other reply keeps it. A mod switched while a reload is in flight keeps its own marker.
- **Built-in entries.** Any `<name>@builtin` key found in `enabledPlugins` at any scope gets a row marked `built-in`.
- **Not covered.** Installing, removing or updating plugins; plugin options; plugins that are not mods; plugins loaded from a folder with `--plugin-dir`, which `enabledPlugins` does not govern.
- **Registry file.** The list of installed mods comes from `<config dir>/plugins/installed_plugins.json`, which Claude Code does not document. If it is missing or does not parse, the pane says so instead of guessing a list.
- **Concurrent writes.** Claude Code also writes the user `settings.json`. The read and write are milliseconds apart. The verify step detects Claude Code overwriting the breaker-box-mod's key afterwards, but it cannot detect the breaker-box-mod overwriting a key another writer changed between its read and its write, because the mod API offers no file lock.

## What it reads and writes

It edits your Claude Code configuration, so, exactly:

- **Reads:** the `HOME` and `CLAUDE_CONFIG_DIR` environment variables; the session's project root; `<config dir>/plugins/installed_plugins.json`; the `hooks/hooks.json` of each installed plugin; each scope's `enabledPlugins` through the mod settings API (user, project, local, flag, policy); the settings file it is about to change.
- **Writes:** only the `enabledPlugins` entry of the one mod you pressed, in the one settings file for the scope you pressed. Every other key and value, and the key order, are kept. The file is re-serialized as 2-space JSON with LF line endings: keys and values are kept, other formatting (indent width, tabs, CRLF) is not. A trailing newline is kept if the file had one. Pressing back to unset removes the entry. If `enabledPlugins` is present but is not an object, the press fails with a message and writes nothing.
- **Runs:** `git rev-parse --show-toplevel`, in the project root, to find the git root for the local file; then `/reload-plugins`, after a verified write.
- It uses no network and runs no other programs.

## Tests

```bash
claude plugin test plugins/breaker-box-mod
```
