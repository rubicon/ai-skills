# One source of truth for MCP servers, agents, hooks and plugins

Status: proposed · 2026-12-15

## Goal

Every skill, plugin, MCP server, subagent and hook exists in **one** place, and
[skillshare](https://github.com/runkids/skillshare) decides which apps and which
projects receive it. Nothing loads in a session that does not need it, because
each loaded resource costs context.

Skills are covered by the existing skillshare setup. This document extends the
same model to the other four resource types.

## Key finding: skillshare already manages all five types

skillshare is no longer skills-only. As of v0.38.6 (2026-12-12) it has:

| Command | Manages | Source of truth |
|---|---|---|
| `skillshare sync` | skills | `~/.config/skillshare/skills/` |
| `skillshare sync agents` | single-file `.md` subagents | `~/.config/skillshare/agents/` |
| `skillshare mcp …` / `sync mcp` | MCP server definitions | `mcp:` in `~/.config/skillshare/config.yaml` (or a file named by `sources.mcp`) |
| `skillshare hooks …` / `sync hooks` | native hooks | `hooks:` in `config.yaml` |
| `skillshare plugin …` / `sync plugins` | whole native plugins | `plugin` declarations in `config.yaml` |
| `skillshare extras …` | any other file set (rules, commands, prompts) | `~/.config/skillshare/extras/<name>/` |

`skillshare sync --all` runs skills, agents, extras, MCP and hooks in one pass.
Plugins are separate (`skillshare sync plugins`). Every write is previewed
(`--dry-run`), backed up, and can be restored.

So the proposal below is a configuration and migration plan, not new tooling.

## Where each resource lives today, per app

Paths are the documented defaults. `~` is the home directory. "Project" means
relative to a repository root.

### MCP servers

| App | User / global | Project | Notes |
|---|---|---|---|
| Claude Code (CLI and desktop app) | `~/.claude.json` → `mcpServers` (user scope), and per-project entries under `projects.<path>` (local scope) | `.mcp.json` | Plugin-bundled servers and claude.ai connectors also load. Precedence: local, project, user, plugin, connectors. |
| claude.ai connectors | Account-level, set in claude.ai settings | — | Not a file. They reach claude.ai, Claude Desktop and Claude Code. In Claude Code, `/mcp` can turn one off per project (`disabledMcpServers` in `~/.claude.json`). |
| Claude Desktop | `claude_desktop_config.json` in the app's data directory → `mcpServers` | none | Also installs Desktop Extensions (`.mcpb`) through its UI; those are not in this file. |
| Codex (CLI and app) | `~/.codex/config.toml` → `[mcp_servers.<name>]` | `.codex/config.toml` (trusted projects only) | |
| Cursor | `~/.cursor/mcp.json` | `.cursor/mcp.json` | |
| VS Code / Copilot | user `mcp.json`; Copilot CLI `~/.copilot/mcp-config.json` | `.vscode/mcp.json`, `.github/mcp.json` | |
| Gemini CLI | `~/.gemini/settings.json` → `mcpServers` | `.gemini/settings.json` | |

skillshare writes all of these except claude.ai connectors and Desktop
Extensions. Its Claude Desktop sync is global only and stdio only (macOS and
Windows).

### Subagents

| App | User | Project | Format |
|---|---|---|---|
| Claude Code | `~/.claude/agents/` | `.claude/agents/` | one `.md` per agent, YAML frontmatter |
| Codex | `~/.codex/agents/` | `.codex/agents/` | one `.toml` per agent (`name`, `description`, `developer_instructions`) |
| Cursor | `~/.cursor/agents/` | `.cursor/agents/` | `.md` |
| Copilot CLI | `~/.copilot/agents/` | `.github/agents/` | `.md` |
| Plugins | inside each plugin's `agents/` | — | loaded with the plugin |

`skillshare sync agents` covers the `.md` targets. It does **not** have a Codex
agents target, because Codex agents are TOML.

### Hooks

| App | User | Project | Shape |
|---|---|---|---|
| Claude Code | `~/.claude/settings.json` → `hooks` | `.claude/settings.json`; `.claude/settings.local.json` (not imported by skillshare) | event map with matcher groups |
| Codex | `~/.codex/hooks.json`, or inline `[hooks]` in `config.toml` | `.codex/hooks.json` or `.codex/config.toml` (trusted projects only) | event map |
| Cursor | `~/.cursor/hooks.json` | `.cursor/hooks.json` | version 1 |
| Gemini CLI | `~/.gemini/settings.json` → `hooks` | `.gemini/settings.json` | event map |
| Copilot CLI | `~/.copilot/hooks/*.json` | `.github/hooks/*.json` | version 1 |
| Plugins | each plugin's `hooks/hooks.json` | — | loaded with the plugin |
| Git | `~/.config/git/…` | `.git/hooks`, Git 2.54+ `hook.<name>` | skillshare can manage these too |

skillshare's `hooks list` reports Codex inline `[hooks]` tables and Claude's
`settings.local.json` as "left as is": it shows them but will not import them.
Move them into `hooks.json` / `settings.json` first.

### Plugins

| App | Where installed | Per-project control |
|---|---|---|
| Claude Code | `~/.claude/plugins/` (marketplaces + cache), enabled in `enabledPlugins` of `~/.claude/settings.json` | `enabledPlugins` in `.claude/settings.json` or `.claude/settings.local.json` (what `loadout` writes) |
| Claude Desktop / Cowork | account-synced plugins (`name@synced`), managed in the app | the headless CLI can disable them; the desktop app may still load them |
| Codex | Codex plugin store | global only in skillshare |
| Cursor | Cursor plugin store | global only in skillshare |

### What this repository itself defines

This repository is a **publisher**, not a consumer. It defines:

- `skills/` — public skills, installed through skillshare.
- `plugins/` + `.claude-plugin/marketplace.json` — the `rubicon` marketplace.
  Three of its plugins carry hooks (`outbound-review-gate`, `right-stuff-guard`,
  and the `session-id-mod` mod module). None bundle MCP servers or subagents.

It holds no MCP server definitions, no standalone agents, and no standalone
hooks. That is correct: those are per-machine choices and some carry secrets, so
they do not belong in a public repository.

## Proposed layout

One private Git repository is the source of truth for everything skillshare
manages. Today the private `skillshare-skills` repository tracks only the
skills directory. Extend it (or replace it with one rooted one level up) so it
tracks the whole skillshare home:

```text
~/.config/skillshare/            ← private Git repo (no secrets in it)
├── config.yaml                  ← targets, mcp:, hooks:, plugins, extras, per-project rules
├── skills/                      ← unchanged (today's skillshare-skills content)
├── agents/                      ← Claude/Cursor/Copilot .md subagents
└── extras/
    ├── codex-agents/            ← Codex .toml subagents (extra → ~/.codex/agents)
    └── rules/                   ← optional shared rule files
```

### Per resource type

**MCP servers** — `mcp.servers` in `config.yaml`.

- Default every server to `global: false`. It then loads in **no** project until
  a project lists it under `mcp.projects.<root>.use`. Only servers you want
  everywhere stay global.
- Pick receiving apps per server with `targets:` (`claude`, `codex`,
  `claude-desktop`, `cursor`, …).
- Secrets: never inline. Use `{fromEnv: VAR}` for `env`, `headers` and
  `bearerToken`, and load the variables from 1Password. Claude Desktop, Codex
  options, Goose, LM Studio and Warp reject `fromEnv` in some fields; keep those
  servers' secrets in the environment the app launches with.
- Adopt existing entries with `skillshare mcp import NAME --from claude` (or
  `--from codex`, `--from claude-desktop`). Then remove the hand-written copy
  from the app's own file, or let `sync mcp --replace-entry` take it over.
- claude.ai connectors stay in claude.ai (they are account-level, not files).
  Keep only the connectors you use daily connected there, and turn off the rest
  per project with `/mcp` in Claude Code.
- Run `skillshare mcp check --live` to catch broken servers before an app starts
  them. The live check also estimates each server's tool-definition tokens, so
  you can see what each one costs in context (`skillshare analyze` adds them up
  per app).

**Subagents** — `~/.config/skillshare/agents/*.md` for Claude Code, Cursor and
Copilot. Use the frontmatter `targets:` list to keep an agent out of apps that
cannot read it. Codex agents live in `extras/codex-agents/*.toml`, an extra whose
target is `~/.codex/agents`. Adopt existing agents with
`skillshare collect agents claude`. Agents that ship inside a plugin stay in the
plugin.

**Hooks** — `hooks.entries` in `config.yaml`, one named entry with a binding per
app. Per-project hooks go under `hooks.projects.<root>`. Adopt existing hooks
with `skillshare hooks import --from claude` / `--from codex`. Hooks that ship
inside a plugin stay in the plugin. Hooks another tool rewrites on upgrade go in
`hooks.external` so skillshare leaves them alone. For Codex, run
`skillshare hooks sync --trust` once so Codex accepts them.

**Plugins** — the plugin *source* stays where it is published: this repository's
`rubicon` marketplace for your own plugins, third-party marketplaces for the
rest. Installation and app selection move to `skillshare plugin add` /
`plugin import`, so one list says which plugin goes to Claude Code, Codex or
Cursor. Per-project enablement in Claude Code stays with `enabledPlugins`, set
by the `loadout` plugin. Use `--machine-local` for a plugin only one machine
should have.

**Skills** — unchanged: `~/.config/skillshare/skills/`, with per-project sets in
project mode (`.skillshare/`).

### Context budget rules

1. **Global means "every session".** Only put something in global scope when
   almost every session uses it. Everything else is per project.
2. MCP: `global: false` + `use` per project. Claude Code's tool search defers
   MCP tool definitions by default, but each server still connects and its
   instructions still load.
3. Plugins: install once, enable per project with `enabledPlugins`. A plugin's
   skills cannot be turned off one by one; only disabling the plugin removes them.
4. Re-measure after each change with `/loadout:audit` (Claude Code) and
   `skillshare mcp check --live`.

## What needs the machine

None of the following can be read from this repository or from a cloud session.
Run the steps in
[`docs/runbooks/agent-config-inventory.md`](../runbooks/agent-config-inventory.md)
on the machine and keep the output private (not in this public repository):

- the current MCP servers in each app's file, including claude.ai connectors in use
- standalone agents in `~/.claude/agents` and `~/.codex/agents`
- hooks in each app's settings file, including Codex inline `[hooks]`
- installed and enabled plugins per app
- the current `~/.config/skillshare/config.yaml` and skillshare version

## Decisions needed

1. **Where the private source repo is rooted**: extend `skillshare-skills` to
   track all of `~/.config/skillshare/` (recommended, one repo), or keep it
   skills-only and add a second private repo for `config.yaml`, `agents/` and
   `extras/`.
2. **Which MCP servers stay global.** Recommended default: none, then promote
   the ones that every project turns on.
3. **claude.ai connectors**: which stay connected at the account level, since
   those reach every Claude surface.

## Sources

- skillshare README and docs, v0.38.6: `mcp`, `hooks`, `plugin`, `extras`,
  `collect` references and the Agents guide — <https://github.com/runkids/skillshare>
- Claude Code MCP configuration — <https://code.claude.com/docs/en/mcp-configuration>
- Codex advanced configuration — <https://learn.chatgpt.com/docs/config-file/config-advanced>
- Codex subagents — <https://learn.chatgpt.com/docs/agent-configuration/subagents>
