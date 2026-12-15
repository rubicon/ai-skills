# Runbook: inventory and migrate agent config into skillshare

Companion to
[`docs/specs/2026-12-15-single-source-agent-config.md`](../specs/2026-12-15-single-source-agent-config.md).
Run on the machine whose apps you are consolidating. Every step up to "Adopt" is
read-only.

**Keep the output private.** It names your servers, projects and, in places,
your paths. Save it under `~/.config/skillshare/` (the private repo) or in
`CLAUDE.local.md`, never in this public repository.

## 0. Back up and check the version

```bash
skillshare version            # want 0.38 or later for mcp, hooks and plugin
skillshare backup --all       # snapshot skill and agent targets before anything changes
mkdir -p ~/agent-config-inventory && cd ~/agent-config-inventory
```

## 1. Inventory (read-only)

skillshare can read every app's native files and list what it does not manage
yet. Nothing below writes to an app.

```bash
# MCP servers: managed and unmanaged, per app
skillshare mcp list --json                          > mcp-managed.json
for app in claude codex claude-desktop cursor gemini; do
  skillshare mcp import --from "$app" --no-tui --dry-run > "mcp-candidates-$app.txt" 2>&1
done

# Hooks: managed, unmanaged, and "left as is" sources it will not import
skillshare hooks list --json                        > hooks.json

# Plugins: configured bindings and native install state
skillshare plugin list --json                       > plugins.json

# Agents and skills that exist in a target but not in the source
skillshare collect agents claude --dry-run --json   > agents-claude.json
skillshare diff --stat --no-tui                     > diff.txt 2>&1 || true

# Context cost per app
skillshare analyze --json                           > analyze.json 2>&1 || true
```

Then the things skillshare does not read:

```bash
ls ~/.codex/agents 2>/dev/null                      > codex-agents.txt
grep -n '^\[hooks' ~/.codex/config.toml             > codex-inline-hooks.txt 2>/dev/null || true
ls ~/.claude/plugins/marketplaces 2>/dev/null       > claude-marketplaces.txt
```

In Claude Code, run `/mcp` and note which entries start with `claude.ai` — those
are account connectors, managed in claude.ai settings. In Claude Desktop, open
**Settings → Extensions** and note any Desktop Extensions; they are not in
`claude_desktop_config.json`.

## 2. Decide

For each item, mark one of:

- **global** — every session needs it
- **per project** — list the project roots that use it
- **drop** — duplicate or unused

Duplicates to look for: the same MCP server in `~/.claude.json`,
`claude_desktop_config.json` and `~/.codex/config.toml`; a server that is also a
claude.ai connector; a plugin that bundles a server you also define by hand; the
same hook in a plugin and in `settings.json`.

## 3. Adopt into skillshare

Preview every step first (`--dry-run`), then run it without.

```bash
# MCP: import one server from the app that has it, choose receiving apps
skillshare mcp import NAME --from claude --target claude --target codex --dry-run
# a per-project server: edit config.yaml → mcp.servers.NAME.global: false,
# and add NAME to mcp.projects.<root>.use

# Hooks
skillshare hooks import NAME --from claude --dry-run

# Agents (.md)
skillshare collect agents claude --dry-run

# Codex agents (.toml) as an extra
skillshare extras init codex-agents --target ~/.codex/agents
skillshare extras collect codex-agents --from ~/.codex/agents --dry-run

# Plugins: adopt what is installed, without reinstalling
skillshare plugin import NATIVE-ID --from claude --no-tui
```

## 4. Sync and verify

```bash
skillshare sync --all --dry-run        # skills, agents, extras, MCP, hooks
skillshare sync --all
skillshare sync plugins --dry-run && skillshare sync plugins
skillshare hooks sync --trust -g       # once, so Codex runs the managed hooks
skillshare mcp check --live            # every server starts; token cost per server
```

Then open a fresh session in two projects and confirm each loads only its own
set: in Claude Code run `/mcp`, `/agents` and `/hooks`, or `/loadout:audit` for
skills and plugins.

## 5. Commit the source

```bash
cd ~/.config/skillshare && git add -A && git commit -m "Adopt MCP, hooks, agents and plugins"
```

Check `git diff --cached` for secrets before committing: every credential should
be a `{fromEnv: VAR}` reference.

## Rollback

`skillshare mcp restore BACKUP_ID`, `skillshare hooks restore BACKUP_ID`, and
`skillshare restore TARGET` (skills and agents, from `skillshare backup --list`)
undo a sync from its backup. `hooks list --json` and
`mcp list --json` show the backup IDs.
