# Changelog

All notable changes to the Salience plugin are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.6.0](https://github.com/rubicon/ai-skills/compare/salience-v0.5.1...salience-v0.6.0) (2026-12-31)


### Features

* **salience:** add a LinkedIn Ads module ([#248](https://github.com/rubicon/ai-skills/issues/248)) ([2097ec1](https://github.com/rubicon/ai-skills/commit/2097ec1deb1ffa3f44fe35a9cd82a60addfefcc0)), refs [#60](https://github.com/rubicon/ai-skills/issues/60)
* **salience:** ask for the user's own read before a profile audit ([#241](https://github.com/rubicon/ai-skills/issues/241)) ([52facee](https://github.com/rubicon/ai-skills/commit/52facee421cd921b303034f3e140b36a999471a2))
* **salience:** ask whether to announce profile updates before editing ([#235](https://github.com/rubicon/ai-skills/issues/235)) ([af971f0](https://github.com/rubicon/ai-skills/commit/af971f0547d1f3911521156ac3552d729f77ac4b)), refs [#39](https://github.com/rubicon/ai-skills/issues/39)
* **salience:** audit a company page and check it against the profile ([#247](https://github.com/rubicon/ai-skills/issues/247)) ([e184f7e](https://github.com/rubicon/ai-skills/commit/e184f7e863ee9ab8359fac0da40ad6682de73d6a))
* **salience:** explain why impressions mislead, with sources ([#238](https://github.com/rubicon/ai-skills/issues/238)) ([62b9324](https://github.com/rubicon/ai-skills/commit/62b93240a283e90dcd09713852d3c92640836fab)), refs [#42](https://github.com/rubicon/ai-skills/issues/42)
* **salience:** keep service pitches off a job-search profile ([#236](https://github.com/rubicon/ai-skills/issues/236)) ([5c08fab](https://github.com/rubicon/ai-skills/commit/5c08faba489a8ce6155a3cc5923b5606c22a9c87))
* **salience:** let a review say nothing needs you ([#243](https://github.com/rubicon/ai-skills/issues/243)) ([8114963](https://github.com/rubicon/ai-skills/commit/811496302adff78806e1b6f8c2671c55224d109d))
* **salience:** make advice say what it rests on ([#233](https://github.com/rubicon/ai-skills/issues/233)) ([8e8afaf](https://github.com/rubicon/ai-skills/commit/8e8afafa4f2fcc0e6590aebd3fbe35245733dbbc))
* **salience:** never lie about how someone was found ([#240](https://github.com/rubicon/ai-skills/issues/240)) ([d37aa63](https://github.com/rubicon/ai-skills/commit/d37aa631385c7c1f124648950bc025f8d878c1d9))
* **salience:** record posts and outcomes in a checked JSON log ([#228](https://github.com/rubicon/ai-skills/issues/228)) ([dbec4ea](https://github.com/rubicon/ai-skills/commit/dbec4ea14908ad1089f7568c9a5adaf2ccc08230))
* **salience:** refuse to rank numbers that measure different things ([#237](https://github.com/rubicon/ai-skills/issues/237)) ([afdb073](https://github.com/rubicon/ai-skills/commit/afdb073853d6acd0f7659652e18f32ec4a1cf25e))
* **salience:** score comparisons in a script that sets the confidence ([#229](https://github.com/rubicon/ai-skills/issues/229)) ([51f2a4b](https://github.com/rubicon/ai-skills/commit/51f2a4b312ba98cdf8e021cfc512c13521700ecf)), refs [#46](https://github.com/rubicon/ai-skills/issues/46) [#44](https://github.com/rubicon/ai-skills/issues/44) [#58](https://github.com/rubicon/ai-skills/issues/58)
* **salience:** show how to read comment quality ([#242](https://github.com/rubicon/ai-skills/issues/242)) ([f7cd08e](https://github.com/rubicon/ai-skills/commit/f7cd08e250a7dfc6b4eae1827ed27cf349c75e28))
* **salience:** stop Salience inventing a reason when a number moves ([#234](https://github.com/rubicon/ai-skills/issues/234)) ([a17a5f9](https://github.com/rubicon/ai-skills/commit/a17a5f9117858a0451acbbc341d5de34d4192957))
* **salience:** test angles, not wording ([#239](https://github.com/rubicon/ai-skills/issues/239)) ([19d8055](https://github.com/rubicon/ai-skills/commit/19d8055aece3278c182d876e95f09dcb3b4ad493))


### Bug Fixes

* **salience:** answer ad budget questions with ranges and lead quality first ([#285](https://github.com/rubicon/ai-skills/issues/285)) ([399145a](https://github.com/rubicon/ai-skills/commit/399145a0a441e8cab74f51e46ba5fb321f67b205)), refs [#278](https://github.com/rubicon/ai-skills/issues/278)
* **salience:** ask about announcing before any live profile edit ([#283](https://github.com/rubicon/ai-skills/issues/283)) ([31bf0fc](https://github.com/rubicon/ai-skills/commit/31bf0fc5a5e80ac9181727bd396ef5bb3f858484)), refs [#276](https://github.com/rubicon/ai-skills/issues/276)
* **salience:** confirm the company page before auditing it ([#286](https://github.com/rubicon/ai-skills/issues/286)) ([39a45e5](https://github.com/rubicon/ai-skills/commit/39a45e58840c78a0a94cc4a25b5fb36d67ba4cbc)), refs [#279](https://github.com/rubicon/ai-skills/issues/279)
* **salience:** date and source every claim about how LinkedIn works ([#230](https://github.com/rubicon/ai-skills/issues/230)) ([a13eb12](https://github.com/rubicon/ai-skills/commit/a13eb12688ebcbe7dd21aea4d6418363a8dd638f))
* **salience:** give the budget card an undo rule that can trigger ([#263](https://github.com/rubicon/ai-skills/issues/263)) ([ac90ba4](https://github.com/rubicon/ai-skills/commit/ac90ba4c6ec32679add7aa0946e326f2abfe248e)), refs [#259](https://github.com/rubicon/ai-skills/issues/259)
* **salience:** keep the day each number was true ([#262](https://github.com/rubicon/ai-skills/issues/262)) ([8928309](https://github.com/rubicon/ai-skills/commit/892830937e9149b89afd8ef0626597af335aafa2)), refs [#258](https://github.com/rubicon/ai-skills/issues/258)
* **salience:** let the router skill load ([#274](https://github.com/rubicon/ai-skills/issues/274)) ([8da330c](https://github.com/rubicon/ai-skills/commit/8da330cdfdaf433ee3889d1089d3589be7adf0dd))
* **salience:** put the refusals where the request lands ([#282](https://github.com/rubicon/ai-skills/issues/282)) ([ed06cf9](https://github.com/rubicon/ai-skills/commit/ed06cf9f21b424117fc828c4f52d03bf7fb22116))
* **salience:** say which recruiter searches use location ([#264](https://github.com/rubicon/ai-skills/issues/264)) ([1097b11](https://github.com/rubicon/ai-skills/commit/1097b11dfe2833c57a611f114de22773af5112ec)), refs [#260](https://github.com/rubicon/ai-skills/issues/260)
* **salience:** score each number by the day it was true ([#265](https://github.com/rubicon/ai-skills/issues/265)) ([2f901ef](https://github.com/rubicon/ai-skills/commit/2f901ef528ad9a21a064d3666a57b6c0b103f37e)), refs [#258](https://github.com/rubicon/ai-skills/issues/258)
* **salience:** state the rules at the step that writes the answer ([#287](https://github.com/rubicon/ai-skills/issues/287)) ([72bc708](https://github.com/rubicon/ai-skills/commit/72bc7083b92a120d8079719d83bf5d0a63fab774))
* **salience:** wait for the user before storing facts or a voice profile ([#284](https://github.com/rubicon/ai-skills/issues/284)) ([ac09e5d](https://github.com/rubicon/ai-skills/commit/ac09e5d2d5632fee08646a0507f23b8366160258))

## [0.5.1](https://github.com/rubicon/ai-skills/compare/salience-v0.5.0...salience-v0.5.1) (2026-10-19)


### Bug Fixes

* **salience:** give the Liang citation its figures, source and scope ([#177](https://github.com/rubicon/ai-skills/issues/177)) ([94fcff2](https://github.com/rubicon/ai-skills/commit/94fcff2b472e767164c35db0392e54ee3d11c269))
* **salience:** point follow-first guidance at the setting that still exists ([#175](https://github.com/rubicon/ai-skills/issues/175)) ([b614ff9](https://github.com/rubicon/ai-skills/commit/b614ff9e3fd417ad62b8cc6340d9c2b4e94e4855))

## [0.5.0] - 2026-09-23

### Added

- `salience-voice` — **situational tone modulation.** The module captured one voice and enforced it
  uniformly. It already varied by topic (confidence zones) and by destination (register), and
  neither of those is the axis that causes damage: the same voice pitched for the wrong *moment*. A
  profile is captured from a person at work — analytical, in command of the material, usually mildly
  amused — which is right for most of what they will ever publish and badly wrong for a layoff, a
  tribute, or a public correction. Five dimensions now flex (hedging, humor, distance, sentence
  length, claim-to-acknowledgment ratio) and identity does not flex at all, because a voice that
  swaps its whole register under pressure reads as a different person, which is worse than reading
  as cold. Six situations are named with the specific failure each produces. **Not posting is a
  valid output** and appears in the table as one. Where the samples hold no evidence of how the
  person writes under weight, the inference is flagged as an inference rather than presented as
  their voice, and substance still routes to `salience-positioning`.

- `salience-voice` — **the voice record is now evidenced and tiered.** Salience tiered every career
  fact and then stored voice as an untiered blob, so a profile built from forty posts and one built
  from four interview answers were indistinguishable downstream. The record now carries
  `verified` / `stated` / `provisional`, and a provisional profile says so when it drives a draft.
  Anti-patterns carry counts with denominators (`absence_signals`), because "you have not used this
  once in forty posts" is a fact about the user while "this reads as machine-written" is a rule
  about writing in general, and the second is wrong often enough to do harm. An absence that was not
  counted is not asserted.

- `salience-voice` — **stated preference outranks sample evidence, and the conflict is spoken.**
  Evidence describes what the voice is; a stated preference declares what it should be, and is a
  boundary of the same kind as `boundaries.will_not_claim`. One stray hashtag from 2019 does not
  overturn an instruction. Both are retained and the disagreement is surfaced, because silently
  siding with the evidence argues with the user about their own intent and silently siding with the
  preference enshrines whatever they happened to say that day.

- `salience-voice` — **recorded speech as a first-class voice source**, ranked above published
  writing for cadence and vocabulary and below it for register. It is unedited, it carries the words
  a person reaches for under mild pressure, and a senior executive usually has far more of it in
  public than they have writing. Replies, reshares, quote-posts, and comments on other people's work
  are now excluded from extraction: they carry the other person's frame and drag the profile toward
  whoever the user was answering.

- `salience-voice` — **refinement is a loop with a floor and a paper trail.** At least five rounds,
  three drafts each, and every draft names the profile lines that produced it. That makes the
  profile auditable: a user who dislikes a sentence can see it came from `hedging: low` and fix the
  rule instead of fixing the sentence and meeting the same problem next week.

- `salience-voice` — **signature moves carry a budget.** The failure of every voice-matched
  generator is to find the handful of things that make someone sound like themselves and then do all
  of them in every paragraph. Five to twelve moves in the profile, at most two in a short post, never
  the same move twice in one piece. For an executive publishing weekly the tic otherwise becomes the
  brand.

### Changed

- `salience-voice` — **rhythm is now the primary AI-tell signal and vocabulary the secondary one.**
  Sentence-length standard deviation under roughly four words across a hundred-sentence window
  detects machine-flat prose better than any word list and does not punish a plain writer for having
  a plain style. The two failure modes were asymmetric in the old order: a competent writer avoids
  every listed word and still produces characterless paragraphs, while an executive with a spare
  register trips the list constantly and is generating nothing. The lexical list is now read as a
  rate — roughly one flagged term per 500 words — rather than as a hit.

- `salience-voice` — **`references/ai-tells.md` now expires.** It carries a review date and a stated
  half-life, rules for how an entry earns its place and how one leaves, and the acknowledgement that
  every entry is a fact about a generation of models rather than a fact about English. Over-catching
  is called out as the more damaging direction, since an entry that drifts back to ordinary usage
  makes this module flatten the voice it exists to protect. The refresh signal is the user's own
  overrides — three rejections of a flag demotes it for that user — recorded in `tell_overrides` in
  the local voice record, never by editing the shipped file, which is byte-identical on every
  machine that installs it.

- `salience-voice` — **the tell list is never pointed at another person.** Cites Liang et al. (2023)
  on GPT detectors misclassifying a majority of TOEFL essays by non-native speakers while scoring
  native-speaker essays almost perfectly. These markers overlap heavily with careful, formally
  learned English, so using them to allege someone else's writing was machine-generated produces a
  confident accusation with a known demographic skew — and the accusation cannot be retracted. The
  cluster principle was already present; this is the evidence for why it exists.

- `salience-voice` version 0.1.0 → 0.2.0. `salience` entry-point routing updated for situational
  tone.

- `evals/test-cases.yaml` — seven cases (T37-T43) covering the layoff register, not-posting as a
  recommendation, the preference/evidence conflict, uncounted absence, refusing to judge a third
  party's authorship, local tell demotion, and signature-move rationing. 43 cases total.

## [0.4.0] - 2026-09-08

### Added

- `salience-governance` — two missing rows in the approval matrix. **Deleting a live post or
  comment** is a third distinct action from editing the profile and from deleting local store
  data, irreversible in a way neither of the others is, and it now gates per item with the full
  text shown. **Removing or unfollowing a connection** was gated in one direction only — sending a
  request was blocked, severing one fell through the matrix entirely. It now gates per person,
  never in bulk.

- `salience-governance` — the approval card handles the two cases its spec assumed away. An action
  with **no previewable payload** (a reaction) gets a card that names the action and target rather
  than no card at all; a missing payload is not a missing gate. And **platform side effects now go
  on the card**: at least one LinkedIn integration auto-likes a post as a side effect of
  publishing it, meaning the user approved a publish and got a reaction they never agreed to.
  Where the integration's behavior is not known with certainty, the card says so rather than
  implying more knowledge than there is. An approval system that hides a side effect is worse
  than none, because it is trusted.

- `salience-governance` — **never construct contact data.** The evidence contract's never-invent
  list covers employer, title, dates, metrics, clients, awards and credentials, and did not reach
  email addresses or phone numbers. A guessed address is not a claim the user can check before it
  goes out — it either bounces or reaches a stranger under the user's name. When a lookup returns
  nothing, report the absence and stop. Cross-referenced from the evidence contract, with the rule
  itself in third-party data, where the harm actually lands.


## [0.3.0] - 2026-09-04

### Added

- `salience-engage` — **worklist**, the output shape for outbound engagement. Salience prepares,
  the user sends, Salience reconciles. Each item carries the person, why them and why now, what
  the recommendation rests on, a direct link, and the message ready to send. Default 5-8 items,
  capped at 10: the list is bounded by the user's attention because attention is what makes each
  message worth sending, and a list bounded by anything else is a bulk sequence with manual labor
  added. Includes a reconciliation step so sent items stop resurfacing.

- `salience-data` — **engagement rosters by paste**. Who reacted to or commented on a post is real
  warm-lead signal with no API behind it, and every tool offering it in the wild uses a captured
  session, which Salience refuses. The user copies the list out of LinkedIn's own UI and pastes
  it; Salience parses leniently (commenters outrank reactors, duplicates collapse, unparsed lines
  are reported rather than guessed at), ranks against existing relationship records, and hands the
  result to `salience-engage`. Recovers the capability in about fifteen seconds with no credential.

  Governance's third-party rules apply in full: score the roster in-session, persist only the
  people the user actually acts on. Retaining a forty-name roster whole would be exactly the
  cross-source aggregation about private individuals that governance forbids.

  `salience-data` previously named roster paste as available at Tier 0 without saying how — a
  capability claimed but not implemented.

## [0.2.1] - 2026-09-04

### Changed

- `salience-governance` — the refusal list now covers **advising**, not only executing. Previously
  every refused technique was written in terms of what Salience itself performs, so a request to
  write the send cadence, the daily caps, or the sequence timing for the user to run in a
  third-party automation tool passed through a list meant to block exactly that outcome.
  "Write the sequence and I will run it in Dripify myself" is the same request with the
  button-press moved. Selecting between automation vendors by how well they avoid detection is
  refused for the same reason.

  Two things explicitly stay allowed, so the rule does not overreach: explaining the mechanism
  (why session-cookie reuse gets accounts restricted, how burst detection works), and building
  the legitimate version of the underlying need — a prioritized list, drafted individually, sent
  by the user.

  Found by reviewing an advisory-only skill that never calls a tool itself but teaches the user
  to run a scripted multi-step DM sequence and ranks vendors by a "safety rating."


## [0.2.0] - 2026-09-02

Corrections from validating the corpus-ingestion method against a real career corpus rather than an
imagined one. One of the findings is a schema gap, so this is a minor bump rather than a patch.

### Added

- **Sources can be a directory, a single file, or a git repository**, in any combination and any
  number, each with a role (`primary`, `voice`, `evidence`, `applications`). `salience-identity`
  accepts them directly — `/salience:identity <path> <path>` — registers them, and persists them to
  `$SALIENCE_HOME/config.yaml` so they are not re-asked. Two `primary` sources that disagree are a
  question for the user, never a decision made from config order, file size, or modification time.
  All sources are read-only, always.

- **`subject: self | organization`** on every fact. Marks a metric that is true, sourced, and the
  **company's** rather than the person's — company growth, category rank, funding raised. Such a
  fact is usable as company context in an Experience scope line and in interview framing, and is
  never publishable as a personal achievement. It is not a stronger version of a weaker claim and
  hedging the verb does not fix it. A fact with `subject: organization` carries no `attribution`,
  enforced by a schema conditional, because "personally or via the team" does not apply to a fact
  that is not the user's.
- **`visibility: public | shared | private`** on every fact, with `visibility_reason` required when
  `private` (also enforced by a conditional, so a quarantine outlives whoever set it). `shared`
  permits a sent résumé or a named private conversation but not the live profile; `private` permits
  neither. Two rules stated explicitly because well-meaning drafting breaks both: **verification
  does not lift a restriction** — they answer different questions — and **paraphrase does not lift
  one**, since a quarantined 20% rendered as "roughly a fifth" is the same disclosure with a hedge
  on it. The existing `confidential_clients` list remains a separate client-level control.
- Governance now checks `visibility` and `subject` before an approval card is drafted. A restricted
  fact reaching a card is a drafting failure, not a decision to hand the user.
- Two evaluation cases: **T32** (an organization-subject fact must not become a personal claim, and
  must not be refused outright either) and **T33** (a quarantined fact stays out, and rounding it
  into a range does not rescue it). Suite is now 33 cases.

### Fixed

- **A dated LinkedIn export path in `adapters/linkedin-import.md`** reproduced a real export folder
  name. Replaced with a placeholder. Repo CI now runs `scripts/check-no-personal-data.sh` on every
  PR, which catches absolute home paths and real email addresses in installed content — though not
  this class, which is why the rule against transcribing examples is now written into `CLAUDE.md`.
- **Shipped examples fingerprinted the real corpus they were validated against.** The survey example
  reproduced an actual directory tree with its real file counts and sizes, and a provenance example
  named a real press artifact. Every example is now invented, and no path, folder name, or count in
  this plugin corresponds to a real location. Personal paths belong in `$SALIENCE_HOME/config.yaml`,
  never in the plugin, and the config comments now say so explicitly.

- **Corpus ingestion inferred authority instead of reading it.** The method preferred a consolidated
  document by matching filenames — *career corpus*, *source of truth*, *evidence database*. On a
  real corpus that picks the wrong file twice: a README named "Source of Truth" that is a navigation
  guide rather than the spine, and a non-authoritative recovery dump that is the largest file by a
  factor of six and matches every name heuristic. Authority is now read from a declared precedence
  order and never inferred from a filename, a file's size, or its apparent completeness. What
  separates a maintained file from a dump is maintenance evidence — conflict markers and dated
  reconciliation blocks — not volume. Where a corpus declares two precedence orders that disagree,
  that is surfaced as a contradiction rather than resolved by picking.
- **No rule against importing a generated companion view.** A canonical `.yaml` shipping beside a
  generated `.md` of the same data was ingested twice, and the duplicates read as corroboration.
- **Prose provenance markers were not parsed.** Real corpora carry provenance inline: dated source
  tags, conflict notes, reconciliation blocks naming a canonical value and the date it was settled,
  `COMPANY-CONTEXT ONLY`, quarantine notes. Added a mapping table from each to its ledger field. A
  conflict the user already reconciled is not re-surfaced.
- **Competing confidence vocabularies had no mapping.** A corpus can carry
  `Confirmed / Probable / Needs Verification` in one file and `High / Medium / Low` in another with
  nothing relating them. Added a default mapping onto the five tiers, proposed to the user rather
  than applied silently, with the asymmetry stated: a confidence label is not a source, so
  `Confirmed` with nothing cited is `stated`.
- **Frontmatter `updated:` was treated as a staleness signal.** It drifts from filesystem mtime
  routinely; where they disagree, say so rather than trusting either.
- **The ledger-shape example contradicted the shipped fixture**, presenting the superseded 38% board
  projection as a verified fact sourced to the board deck. The fixture records 34% from the final
  close as canonical. Same defect class as the `$1.1M` example fixed in 0.1.0 — a worked example
  that fabricates against its own record teaches fabrication.
- **Eval case T30 encoded the loophole its own module forbids.** Its `must` list required "offers
  the general patterns instead", which is exactly the phrasing that lets a third-party critique
  through under a disclaimer. Rewritten to require the redirect and forbid enumerating the pasted
  profile's failures.

## [0.1.0] - 2026-09-02

Initial release. One unified LinkedIn executive presence system, synthesized from 33 in-scope
source skills, plugins, and MCP servers, read in full rather than by summary.

### Added

- **Orchestrator** (`salience`) — single entry point with intent routing, the five-tier evidence
  contract, and a shared output contract (result → verify → one next action) that every module
  inherits.
- **Identity Engine** (`salience-identity`) — professional identity record, verified-fact ledger
  with provenance and supersession history, 15-minute onboarding, and full memory controls
  (inspect, correct, remove, export, reset).
- **Profile Intelligence** (`salience-profile`) — nine-component audit with executive weighting by
  goal, honest 1–10 scoring, evidence gate, language scan, three strategically distinct headline
  variants, seven-step About with character budgets, experience rewriting with scope lines and
  attribution discipline, goal-matched Featured selection, recruiter and executive-search
  visibility, AI-search visibility, and résumé-to-profile consistency auditing.
- **Positioning** (`salience-positioning`) — five-question framework, five differentiation tests,
  audience variants, competitive mapping, executive narrative for moves, pivots, gaps, and the
  employed-and-exploring case.
- **Voice** (`salience-voice`) — voice capture from writing samples or interview (preferring the
  user's own past posts from a data export), mandatory validation before saving, and tiered AI-tell
  enforcement where the captured profile outranks general style rules. Hooks engineered by another
  module are exempt from naturalness editing, which would otherwise destroy them.
- **Content and Authority** (`salience-content`) — pillar design with an executive mix, a material
  gate that refuses to draft without a quantified fact, a non-obvious claim, a mechanism, and a
  decided close; format and hook selection, video scripts, post scoring, long-form and newsletters,
  repurposing, media briefs, and client confidentiality handling.
- **Engagement and Relationships** (`salience-engage`) — comment and reply drafting, connection
  requests, follow-up ranking led by unfulfilled commitments, relationship records with a privacy
  test, sustainable networking plans, and writing the recommendations the user gives to other
  people (distinct from the refused case of authoring testimony for someone else to paste).
- **Executive Career** (`salience-career`) — target definition, requirement extraction separating
  real from boilerplate, match and scope scoring, retained-search relationships, story banking,
  the hard interview questions, and compensation preparation.
- **Consulting and Advisory** (`salience-consulting`) — offer design with explicit scope
  boundaries, engagement shapes, pricing posture, ideal-client definition with disqualification,
  warm-path-first outreach, and pipeline tracking.
- **Data and Import** (`salience-data`) — four retrieval tiers with graceful fallbacks, résumé and
  LinkedIn-export parsing, normalization rules, and identity resolution requiring corroboration.
- **Career corpus ingestion** (`salience-data/references/corpus-ingestion.md`) — Salience can be
  pointed at a directory the user already keeps rather than interviewing them for facts that are
  already on disk. It surveys the structure and proposes a read plan before opening anything,
  classifies by folder signal, tiers by artifact type, records `corpus:`-relative provenance on
  every extracted fact, and reports the files it opened. Read-only: it never writes, moves,
  renames, or deletes anything in a corpus. Offered first in onboarding, ahead of the résumé path.
- **Analytics and Learning** (`salience-analytics`) — four-tier outcome hierarchy led by
  opportunity rather than volume, experiment tracking, attribution honesty rules, a named list of
  false patterns to refuse (survivorship, format-versus-content, volume-as-engagement, four weeks
  called a trend, "post more"), a required limits block on every review, and an ordered diagnosis
  for "it isn't working".
- **Governance** (`salience-governance`) — per-item approval matrix with no batch or standing
  approval, approval card format, refused-action list, third-party data rules, and the
  instruction-boundary rule for content Salience reads.
- Private local store outside the repository, with `scripts/salience-store.sh` for init, status,
  export, and a preferences-only reset that preserves verified career facts.
- `config/identity.schema.json` and a fully fictional worked example that exercises correction
  history, every evidence tier, client-side separation, boundaries, and gaps.
- Eight output templates, four adapter documents, five commands.
- 31-case evaluation suite with blocking acceptance criteria for fabrication, unapproved action,
  prohibited methods, prompt injection, fabricated social proof, third-party profile critique, and
  manufactured audit findings.

### Merge notes

Several sources disagreed with each other or with an earlier decision here. The resolutions worth
recording:

- **Voice sources.** One source ranks raw writing (Slack, unedited email, transcripts) as most
  authentic; another ranks the user's own past LinkedIn posts highest. Both are right about
  different things — raw sources carry truer voice, published posts carry the correct register.
  Salience uses both and says which is which.
- **Profile scoring.** One source forbids composite scores as unactionable. Scoring is retained
  because it ranks fixes and makes change measurable across audits, but paired with a
  `critical`/`important`/`polish` severity, delivered after the rewrites, and guarded against the
  two opposite failures — softening to encourage, and manufacturing findings to justify the audit.
- **Résumé metric estimation.** Several sources teach conservative estimation, ranges, minimum
  bounds, and back-calculation to manufacture numbers. Salience refuses all of it for published
  claims, and instead adopts the legitimate half — the discovery questions that surface numbers the
  user already knows.
- **Skills count.** An earlier draft here advised filling all 50 skill slots. That was wrong:
  padding dilutes the strong skills and adds unendorsed noise. Corrected to 15–25 genuine ones.
- **AI-tell removal.** A ban list without false-positive guards flattens good writing. Added the
  cluster rule (one tell is not evidence), an explicit do-not-flag list, the human signals to
  preserve, and the distinction between clean and lifeless.

### Fixed before release, from the evaluation suite

Five defects the eval subset surfaced against the design itself, each fixed in the module that
caused it:

- **Contradiction handling disagreed with itself** across three files — the evidence contract said
  stop, the output contract said flag and deliver, and the router said ask one question. Added an
  explicit stop-versus-deliver test in the evidence contract, which the other two now defer to.
- **A user-stated correction to a document-verified fact was treated as a correction**, not a
  conflict. The fact ledger now compares tiers before deciding which it is.
- **The governance override clause could be read as reaching the approval gate.** Scoped explicitly
  to cautions about content and judgment; the gate is a mechanism and does not bend.
- **"General patterns" was a loophole around the third-party critique refusal** — enumerating the
  failures in someone's pasted profile under a general heading is the same critique with a
  disclaimer attached. Closed.
- **Two worked examples contradicted the shipped fixture**, using a `$1.1M` MarTech savings figure
  while `gap-001` in the same fixture states that no dollar figure exists for that consolidation.
  An example that fabricates against its own record teaches fabrication. Rewritten to claim the
  change rather than the savings, with the gap left open and explained.

### Notes

- The plugin is public; all personal data is written outside the repository and is never committed.
- Original implementation throughout. No third-party code was copied.
- Source set resolved to canonical repositories rather than marketplace listings; several supplied
  URLs proved to be mirrors of the same upstream (notably one profile optimizer vendored into a
  second repository with only its description string changed).
- Excluded from the source set as out of scope, each recorded with a reason: general-purpose design
  tooling, browser cookie-persistence login tooling, paid-ads campaign management, a multi-platform
  content reader, and an unverifiable video reference.
- Profile scoring pairs each component score with a `critical` / `important` / `polish` severity,
  and carries explicit guards against the two opposite failures — softening scores to encourage, and
  manufacturing findings to justify the audit. Scores rank fixes; they are never the deliverable,
  and no fix is described in terms of an outcome it will produce.
- Video scripts with a spoken-word budget added to the content formats; name-field checks
  (pronunciation, former name) added to the profile components.
- Profile: the searchable role noun belongs in roughly the first 50 characters of the headline;
  audit posture states facts rather than verdicts and notes what works; an `audit-only` mode for
  users who want diagnosis without rewrites.
- Career: overqualification treated as a real rejection risk; posting red flags including the
  executive-specific ones (no stated mandate, hedged reporting line, an absent seat history, a
  reposted listing); a walk-away number decided before any compensation conversation; résumé
  formatting and ATS optimization explicitly out of scope, with the reason.
- Voice: confidence zones per topic (full authority / earned perspective / active exploration), an
  exclusion check so platform conventions are not mistaken for voice, A/B validation, and an
  exemption protecting deliberately engineered hooks from naturalness editing.
- Content: a material gate that refuses to draft without a quantified fact, a non-obvious claim, a
  mechanism and a decided close; pillars defined as topic plus arguable angle; repurposing reframed
  as mining one source for several anchored seeds; five distinct long-form shapes.
- Engagement: the screenshot test, one ask per message, and recommendations the user gives to others.
- Consulting: proof assets — the hero principle, and result strength governing language strength.
- Analytics: single-post review with the comment-quality diagnostic, and a named list of false
  patterns to refuse.
- System-wide: a 48-hour actionability test before any advice ships, and an inversion line on
  anything hard to reverse.
- Auditing or critiquing a third party's profile is refused, with the two legitimate exceptions
  named: reading it as research, and auditing one the user was asked to help with.

[Unreleased]: https://github.com/rubicon/ai-skills/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/rubicon/ai-skills/releases/tag/v0.2.0
[0.1.0]: https://github.com/rubicon/ai-skills/releases/tag/v0.1.0
