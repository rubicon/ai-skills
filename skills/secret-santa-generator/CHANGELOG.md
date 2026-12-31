# Changelog — secret-santa-generator

All notable changes to this skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
The version tracks the `version:` field in `SKILL.md`.

## [4.1.0](https://github.com/rubicon/ai-skills/compare/secret-santa-generator-v4.0.1...secret-santa-generator-v4.1.0) - 2026-12-30

The skill used to shuffle the names in the model's head and pair each person with the next one, so every draw came out as a single loop through the whole group. It could also declare a draw impossible when a valid one existed, which is a poor way to lose a Secret Santa. A script now picks at random from every valid assignment and says "impossible" only when it can prove it. There is also an opt-in rule that keeps two people from drawing each other. Names with spaces and hyphens survive the trip.


### Features

* **secret-santa-generator:** uniform scripted draw with optional no-mutual-pairs ([#215](https://github.com/rubicon/ai-skills/issues/215)) ([2f8471f](https://github.com/rubicon/ai-skills/commit/2f8471f199f2a1a4173e1366ebc5573671a1e0e0))

## [4.0.1](https://github.com/rubicon/ai-skills/compare/secret-santa-generator-v4.0.0...secret-santa-generator-v4.0.1) (2026-10-09)


### Bug Fixes

* restore canonical contents overwritten by mirror snapshot, port cache-money ([#7](https://github.com/rubicon/ai-skills/issues/7)) ([4c32275](https://github.com/rubicon/ai-skills/commit/4c32275c02459353e56f7ee365e7f1f166284b97)), closes [#6](https://github.com/rubicon/ai-skills/issues/6)

## [4.0.0] — 2026-06-18
- Adopted SemVer version format (was `4.0`) and introduced this per-skill changelog.
- Earlier 1.x–3.x history predates per-skill changelogs and is not reconstructed here.
