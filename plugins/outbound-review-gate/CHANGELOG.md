# Changelog

All notable changes to the `outbound-review-gate` plugin are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versions use [Semantic Versioning](https://semver.org/).

## [0.1.1](https://github.com/rubicon/ai-skills/compare/outbound-review-gate-v0.1.0...outbound-review-gate-v0.1.1) (2026-12-31)


### Bug Fixes

* **outbound-review-gate:** close the edges deferred from the first release ([#252](https://github.com/rubicon/ai-skills/issues/252)) ([503a36d](https://github.com/rubicon/ai-skills/commit/503a36d1192119718eb6d76a6e160b7b6ab329de))

## [0.1.0] - 2026-10-14

### Added
- Initial release. A PreToolUse hook that denies posts to third-party repositories unless a review receipt exists for the exact text, plus the `record`, `disposition` and `hash` helper subcommands.
