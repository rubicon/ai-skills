# Changelog

All notable changes to this plugin are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions use [Semantic Versioning](https://semver.org/).

## 0.1.0 (2026-11-11)

### Added

- `/mods` opens a Mods pane listing every installed mod, plus `@builtin` entries found in settings, with each mod's effective on/off state and the scope that decides it.
- A User, Project and Local button per mod cycles that scope's `enabledPlugins` entry through unset, on and off. Project scope asks before writing the committed `.claude/settings.json`.
- After a write, the mod verifies that Claude Code reads the new value, then runs `/reload-plugins`. Where that command is refused (the Claude Desktop app), the row shows `takes effect next session`.
- Rows decided by policy or a `--settings` flag are locked. One press runs at a time; a press during another write shows `busy`.
