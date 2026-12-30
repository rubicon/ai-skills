# Salience: put the statistics in code

Design for https://github.com/rubicon/ai-skills/issues/46 and https://github.com/rubicon/ai-skills/issues/44.
Written 2026-10-18, revised the same night after two reviews. Decisions marked as Dax's were made
by him. The author's own calls are listed at the end so they can be checked.

Sequenced **after** https://github.com/rubicon/ai-skills/issues/180, which builds the recording
path and owns the store format this design depends on.

## As built (2026-12-29)

The design below was followed. What it left open, and what changed:

- **Bands:** `no-read`, `unconfirmed`, `directional`, `supported`, and `not-yet` for a declared
  comparison whose outcomes are still coming in.
- **Freezing a hypothesis** is a command, `declare`. A declared comparison cannot be edited and gives
  no result until its last outcome is due, so there is one look rather than many. An undeclared
  comparison stops at `directional`, whatever its size.
- **The script writes the confidence line.** The design said it emits no prose. The line is the one
  exception, so the skill copies it instead of composing it.
- **Group sizes** are derived, and tests recompute them. The reasoning is in
  `plugins/salience/skills/salience-analytics/references/confidence.md`.
- **Weekly profile counts stop at `directional`,** because one week's count depends on the last.
- **Outreach replies** are scored from experiment measurements, one 0 or 1 per message.
- **The store is JSON,** two files, as settled in https://github.com/rubicon/ai-skills/issues/180.
- https://github.com/rubicon/ai-skills/issues/58 is included, because it changes the same rule.

## Intent

Salience guards against inflated analytics findings by telling the model not to inflate them. The
guard is a sentence. A model that is also writing the narrative can talk its way around a sentence,
and the failure is verbal rather than arithmetic: it hedges correctly once and then writes a
confident recommendation two paragraphs later.

This change moves the judgement into a script. The script computes a confidence band from the
actual numbers and the model narrates a band it cannot change.

## What is actually there now

**1. The threshold is referenced by nothing.** `min_samples_before_concluding: 5` appears exactly
once, in `plugins/salience/config/defaults.yaml:141`. Nothing reads it. Searched: all 50 Markdown
files under `plugins/salience/skills/`, the plugin README, and `scripts/`. No skill, reference or
script names `defaults.yaml` at all.

**2. The floor survives only as a duplicated sentence.**
`salience-analytics/references/outcome-tracking.md:76` reads: *"Refuse conclusions from too little
data. Two posts is not a trend. Say 'not enough yet.' The configured floor is five samples."* That
sentence is the entire enforcement mechanism, and the number is hard-coded beside a config key
nothing reads. Issue 44's framing understates the problem: the guard is not badly tuned, it is
inert.

**3. No computation script, no test suite.** `scripts/salience-store.sh` is 116 lines of bash that
computes nothing. `find plugins/salience -type d -name tests` returns nothing. This introduces the
plugin's first arithmetic and its first tests.

**4. "Tier" already means two things.** `salience-data` uses T0-T3 for retrieval tiers;
`salience-analytics` uses tier 1-4 for outcome quality. Any new field must say which.

**5. Only tier-4 outcomes are numeric per item.** A post carries
`tier4: { impressions, reactions, comments }` as numbers; tiers 1-3 are free text. Profile views
are therefore not scorable at launch.

**6. The analytics store is empty.** On a real install, `content-log.yaml` and `experiments.yaml`
are 63-byte stubs with zero records, while `identity.yaml`, `voice.yaml` and `positioning.yaml`
hold 1,330, 1,249 and 398 lines. The schema is described in `salience-analytics/SKILL.md:47` under
"What to track"; nothing says when a record is written, what triggers it, or who does it. That gap
is https://github.com/rubicon/ai-skills/issues/180, and it is why this work is sequenced behind it.

## Decisions taken

Dax's, 2026-10-18.

1. **Three tiers of statement, not a yes/no gate.** Observation is always permitted. Explanation is
   always attempted. "I cannot tell why" is a required answer when true. Uncertainty is quantified
   rather than hedged in prose.
2. **A script computes the score from the actual numbers.** Not the model.
3. **The score replaces the floor.** `min_samples_before_concluding` is removed, not tuned.
4. **A band is what the reader sees, with the statistic beside it.**
5. **Thin data is still scored, with its data tier named.** Tier 0 stays first-class.
6. **The script reads the store itself.** The model never assembles the numbers it will be judged
   by. Pasted figures are recorded first and scored from the record.
7. **The band is bound by a checkable contract.** Every scored read carries a literal confidence
   line naming the band and the statistic, and `evals/test-cases.yaml` gains cases that fail when
   prose outruns its band. Prose-only binding is the mechanism that already failed.
8. **All three comparisons ship together.**
9. **An unconfirmed association is reported as unconfirmed.** A hypothesis that cannot yet be
   tested is shown with its candidate explanation and an explicit statement that confirmation needs
   more posts. Salience will often have no confirmed answer in a user's first months, which is the
   truth about ten posts of data.

## Inference

This section replaces an earlier design that was wrong. See Reviews.

**Ranking is descriptive and never scored.** "These three performed best" is counting. It is
reported with item identities, values, rank and observed differences, and it carries **no band and
no p-value, ever**. Scoring it is circular: the group is selected by the same outcome being tested,
so the result is predetermined. On pure noise, the top five of twenty observations is the single
most extreme of all 15,504 splits in 200 of 200 simulated trials, giving p = 1/15,504 every time.
A regression test must forbid an inferential score on an outcome-selected ranking.

**Explanation is scored on attributes, not ranks.** The grouping comes from labels recorded before
the outcome was known: pillar, format, hook type. Example: long-post items against carousel items,
within a stated publication window, on 7-day impressions.

- The grouping rule, window, metric and observation age are frozen before the outcomes used for the
  test are examined.
- Two-sided, two-sample permutation test of the difference in arithmetic means, preserving group
  sizes. Exact enumeration where feasible; otherwise deterministic seeded Monte Carlo with the
  plus-one correction, so a p-value is never reported as zero.
- **Each item contributes one observation.** Its 7-day and 30-day measurements are separate
  endpoints, never two independent samples from one post.
- A hypothesis discovered by looking at this window's winners is **exploratory** and is tested on a
  later, untouched window. A hold-out that re-selects winners inside the hold-out is not a hold-out.
- One declared contrast and endpoint per hypothesis at launch. If a family of contrasts is ever
  tested automatically, the family is declared and a multiple-testing procedure such as Holm is
  applied, rather than reporting whichever contrast looks strongest.
- Claim and goal stay context, not groupings, unless the recorder supplies a predefined
  classification. The narrator does not invent categories after seeing results.

This measures association between a recorded attribute and an outcome under exchangeability. It is
not causation, and a p-value is not the probability that an explanation is correct. The skill text
must not let either be implied.

**Window over window** and **before and after** group by date or by a declared intervention, both
independent of the outcome, so permutation is sound. The windows are declared before the outcomes
in them are examined, for the same reason.

## The store

Owned by https://github.com/rubicon/ai-skills/issues/180, which lands first.

The canonical analytics store becomes JSON that the standard library can read: a schema version and
a records array. YAML remains for the human-facing identity, voice and positioning files. There are
never two writable analytics stores; one is authoritative.

The contract keeps everything the YAML schema carried: per-item identity, date, pillar, format,
hook type, claim, goal and notes; 7-day and 30-day outcomes held separately; tiers 1-3 as text and
tier 4 as numbers; a missing outcome distinguishable from a recorded zero; and for experiments, the
existing aggregates and narrative plus per-observation measurements where they exist. Aggregates
are never expanded into fabricated samples. Recorder and scorer share one schema validation, and a
write validates the whole document before replacing it atomically.

### Existing installs

The one install checked is empty. **That does not prove every install is empty**, and Salience is
public.

- An empty, comment-only stub is recognised as holding no observations. Scoring stays read-only and
  reports no data.
- Initialisation creates the JSON store deliberately, without overwriting the old stub.
- **Populated legacy YAML is preserved and reported as requiring conversion.** It is never silently
  treated as empty, and never ignored because a JSON store also exists.

If scoring arbitrary populated YAML directly ever becomes a requirement, this design does not
satisfy it: that needs a real YAML reader or a change to the dependency constraint.

## Goals

- Confidence is computed, reproducible, and identical across two runs on the same input.
- The language of a conclusion is bound by the band, checkably.
- Changing the calibration changes the behaviour.
- The observation layer never goes silent, whatever the sample size.

## Non-goals

- Replacing the analyst.
- Causal claims. This measures association only.
- Sophisticated inference. The honest ceiling on ten posts is low and should be visible.
- Any change to retrieval, governance, or the approval matrix.
- Scoring outside `salience-analytics`. https://github.com/rubicon/ai-skills/issues/36 and
  https://github.com/rubicon/ai-skills/issues/57 land separately and on top.

## Anti-goals

- A band computed and then ignored. Decision 7 exists to prevent it.
- A second inert config key.
- Any inferential score on an outcome-selected group. This is the defect the first draft shipped.
- A p-value presented as the probability an explanation is correct.
- Silence on thin data.
- A store write that loses a recorded outcome, or a populated legacy store read as empty.

## Constraints

- **Shipped scripts are stdlib-only.** CI installs PyYAML in exactly one job, `validate-skills`;
  every per-plugin suite runs a bare `python3 <file>` with no pip step. The plugin installs on
  arbitrary machines. (PyYAML was installed on the maintainer's Mac on 2026-10-18. That fixes local
  validator runs and does not change this constraint.)
- Salience is a release-please package: no hand version bump, no hand CHANGELOG entry.
- Self-contained plugin; no `../` references.
- `validate-skills.sh` and `check-no-personal-data.sh` must pass.
- Public repo: no personal data in installed content, and no real store contents in tests.
- TDD: a failing test first for every behaviour.

## The shape of it

**A script** under `plugins/salience/scripts/`, invoked as
`"${CLAUDE_PLUGIN_ROOT}/scripts/<name>"`. It reads the canonical store, takes a comparison
specification, and emits one JSON object: the comparison, the grouping, the endpoint, the sample
sizes, the effect, the statistic, the band, the `data_tier`, and whether the result is confirmatory
or exploratory. It never emits prose.

**Config** gains per-surface calibration in JSON and loses `min_samples_before_concluding`.

**`salience-analytics`** gains a vocabulary table keyed by band, a required confidence line, and the
rule that a ranking is reported without a band. `outcome-tracking.md:76` loses the five-sample
sentence.

**`evals/test-cases.yaml`** gains cases that fail when prose outruns its band, and cases that fail
when a ranking is given a confidence score.

**Tests** under `plugins/salience/tests/`, stdlib-only and self-running, plus a `salience-tests` job
in `.github/workflows/ci.yaml` mirroring `loadout-tests`. See
https://github.com/rubicon/ai-skills/issues/164.

## How it gets verified

- A regression test that an outcome-selected ranking cannot receive an inferential score.
- Exhaustive small-sample checks of the permutation test against hand-computed values.
- Repeated null simulations showing a controlled false-positive rate for predefined groups.
- Cases for ties, all-zero outcomes, missing follow-ups, duplicate item identities, and an injected
  attribute-associated effect that the test must detect.
- Tests exercise the whole selection-and-testing procedure, not just the arithmetic.
- Store round-trips under bare Python with site packages disabled: multiline text, quotes, Unicode,
  every outcome tier, zeroes, missing follow-ups. Malformed records and duplicate IDs are rejected.
- Fresh store, old empty stub, populated legacy YAML, and conflicting old and new files.
- A failed write leaves the previous valid store intact, and scoring changes no file.

## Reviews

**Builder check** (fresh Claude subagent) corrected two things: profile views are not scorable
(finding 5), and shipped scripts are stdlib-only, which moved calibration to JSON.

**Codex adversarial review**, `codex-cli 0.163.0`, 2026-10-18, two P2 findings, both upheld. Reports
in `.reviews/codex/`.

1. *Outcome-selected groups.* The original comparison 1 scored top-performers against the rest,
   which is circular and returns maximal confidence on pure noise. The Inference section above is
   the replacement. Codex's remedy was requested separately and adopted: it added the separate-
   endpoints rule, the later-window validation of discovered hypotheses, the multiple-testing
   requirement, and the plus-one correction, none of which the author had.
2. *YAML ingestion under stdlib-only.* Moving calibration to JSON left the observations unparseable.
   The store section above is the replacement, and the format decision moves to issue 180.

Codex also corrected the author's reasoning that migration is free because the store is empty: one
empty install does not generalise to every install. The Existing installs rules follow from that.

## The author's calls

- **Python, stdlib only.** The repo's other suites are Python; bash is wrong for a permutation test.
- **Calibration in JSON**, because the script cannot depend on PyYAML and a hand-rolled YAML parser
  is worse than a format change.
- **Band cut points derived from sample size and the permutation result together**, so a large
  effect on six posts cannot reach the top band. Cut points live in the calibration file.
- **An explicit lowest band for "not computable"** (n too small, zero variance, group absent), so
  decision 5 has somewhere to land instead of erroring.
- **`data_tier` and `outcome_tier` spelled in full**, given finding 4.
- **Launch endpoints are impressions, reactions and comments**; adding one later is a calibration
  entry, not a code change.
- **Band names are user-facing** and will be proposed with the implementation.
- **JSON records array rather than JSON Lines.** Lines would append more cheaply and survive partial
  corruption; a whole-document validate-then-replace is easier to validate and matches the atomic
  write rule. This is issue 180's to settle finally.
