---
name: salience-analytics
description: >-
  Track what actually produces opportunity — profile changes, content performance, experiment
  history, and the outcomes that matter (recruiter contact, qualified conversations, interviews,
  consulting inquiries, advisory and speaking invitations). Learns from what the user accepts,
  rejects, and corrects. Triggers on "how did my posts do", "what's working", "did that change
  help", "review my performance", "my profile isn't getting views", "was that worth it", "why did
  this post flop", "postmortem on this post", "A/B test these", "rank these
  posts" or hook types by their numbers. Not for producing content (use salience-content) or auditing the
  profile (use salience-profile).
version: 0.1.0
---

# Analytics and Learning

The question this module answers is **"is this producing anything?"** — not "how many impressions
did that get."

For an executive, LinkedIn success is a small number of high-quality conversations. A post seen by
40,000 people that produces nothing is worse than a post seen by 900 that produces one call with the
right person, because the first teaches the wrong lesson and is easy to repeat.

---

## Outcome hierarchy

Rank every result by this. Report in this order, always.

| Tier | Signal |
|---|---|
| **1 — Opportunity** | An interview, a search-firm conversation about a live mandate, a consulting inquiry, an advisory or board approach, a speaking invitation |
| **2 — Qualified conversation** | A real exchange with someone in the target audience — a peer executive, a founder, an operating partner, a search partner |
| **3 — Qualified attention** | Profile views from target-audience people, an author reply from someone who matters, a saved or shared post from the right reader |
| **4 — Volume** | Impressions, likes, followers, connection count |

**Tier 4 is diagnostic only.** It explains distribution; it never justifies an activity on its own.
When a user asks how a post did, lead with tiers 1–3 and mention tier 4 only as explanation.

**This is also how the feed works, as far as LinkedIn has said.** Its engineers describe ranking posts by
whether people stop and stay, and lowering the ones they expect to be skipped. An impression only means the
post was on a screen. So when a user asks why a number that went up should be ignored, there are two
answers: it is not the outcome they want, and a view is not the same as someone reading.

Keep the claim to its size. LinkedIn has not published a number of seconds, a table of weights, or a rule
for saves and sends. One analyst, Richard van der Blom, is reported as finding that likes and impressions
have lost value while time spent, saves and shares have gained. That comes from other people's summaries.
The report itself was not opened. Say so, credit van der Blom, and never give it as LinkedIn's. Do not
repeat precise cut-offs that circulate without a source. Rows `feed-dwell` to `signal-shift` in
`../salience/references/platform-facts.md` hold the sources and dates.

Say plainly when the honest answer is "this produced nothing yet." Executive content compounds
slowly, and a system that manufactures encouragement from impression counts trains the wrong
behavior.

---

## Record first

A review can only read what was recorded, so recording comes before judging. The record is
`content-log.json` and `experiments.json` in `${SALIENCE_HOME:-~/.claude/salience}`. Read and write
them only with the script. Never edit the files by hand, and never ask the user to learn the format.

```bash
"${CLAUDE_PLUGIN_ROOT}/scripts/salience-log.py" status
```

**Start every review with `status` and `due`.** If `status` says `empty`, tell the user nothing is
recorded yet, give the `next` step it names, and stop. Do not write a reading from nothing. If it
lists `needs_conversion`, say that an older log holds records this one lacks, and convert them
before reviewing.

| When | Run |
|---|---|
| A post goes live, or the user says they published one | `add` with the date, link, pillar, format, hook, claim and goal |
| The user pastes numbers or reports a result | `outcome ID --observed DATE --source paste` (or `reported`) |
| The user has a LinkedIn analytics export | `import FILE`, then `label` each post it lists as `unlabelled` |
| `due` lists a post | Ask for its numbers and for any tier 1–3 outcome, in one question |

- **Fill in what you know.** Pillar, format, hook and claim come from the draft. Ask only for what
  is missing, and show the user what was written.
- **Label a post when it is published.** A pillar or hook chosen after the numbers are in is chosen
  by the numbers.
- **Not asked, none, and zero are different.** Leave out what was not asked. Use `--none 1` when the
  user confirms there was no tier 1 outcome, and `--impressions 0` only for a real zero.
- **`due` covers the follow-ups.** A 7-day outcome can be recorded from day 5 to day 10, and a
  30-day outcome from day 26 to day 37. Nothing runs in the background: the check happens when the
  user opens Salience. A window that closed is only counted, under `missed`. Leave it missing and do
  not raise it. Later results are still recorded, under their own date.

Commands, fields and the export steps: `references/outcome-tracking.md`.

## What to track

**Per published item:** date, pillar, format, hook type, the claim made, the goal, and outcomes at
7 and 30 days across all four tiers.

**Per profile change:** what changed, when, and the before/after on search appearances, view volume,
**viewer composition**, and inbound quality.

Viewer composition is the most informative and least reported metric available. Views rising while
the audience shifts away from the target is a keyword problem presenting as success.

**Per experiment:** the hypothesis, what changed, the window, what happened, and what was concluded.

**Learning signals:** which drafts the user accepted unchanged, which they rewrote and how, phrasings
they consistently reject, and corrections to the fact ledger. These feed `salience-voice` and
`salience-identity`.

---

## Attribution honesty

Most of what matters here cannot be cleanly attributed, and pretending otherwise is the failure mode
of every analytics tool.

- A recruiter call rarely traces to one post
- Profile views lag content by days and cluster unpredictably
- The highest-value outcomes have the longest and least visible paths
- Sample sizes are small enough that most differences are noise

Rules:

1. **Report correlation as correlation.** "The three posts before that inquiry were all in the
   MarTech pillar" — not "that pillar generated the inquiry."
2. **The script sets the confidence, not you.** Before saying one group did better than another, run
   `scripts/salience-score.py` and copy its `Confidence:` line word for word. Use only the wording its
   band allows, all the way to the recommendation. See **Confidence** below.
3. **Prefer the boring explanation.** Cadence, timing, and audience size explain more variance than
   hook selection.
4. **Never invent a metric.** If the number is not available, say what would be needed to know.
5. **Never invent a cause.** "Profile views fell and I do not know why" is a complete finding. See "An
   explanation is a claim" in `../salience/references/evidence-contract.md`.

---

## Confidence

Read `references/confidence.md` before comparing anything.

- **What happened is always reported,** however few posts there are. "These three got the most
  comments" is a count. `rank` gives it, and it never carries a confidence.
- **A comparison is always scored.** `compare` for a look now, at most `directional`. `declare` then
  `score` for a question worth settling.
- **"I cannot tell why" is a complete answer** when it is true. A possible reason is offered as
  something to test, never as the finding.
- **Never stop at "not enough data".** Give the script's `to_settle` in plain words: how many more
  posts, in which group. Where no script applies, name the evidence that would change the answer.
- **Do not judge a slow result early.** A profile rewrite for an executive search is judged by
  conversations, at the pace of searches, not by a month of views.

The bands are `no-read`, `unconfirmed`, `directional` and `supported`, with `not-yet` for a declared
question still running. If the script stops with an error, report the error. Do not estimate a band.

---

## Reviews

**"Nothing needs you this period" is a valid result.** When things are steady, say that first, then name
what is being watched and what would change the answer. Do not invent a decision to fill the space. A
report that always asks for something teaches the reader to ignore it.

```
Nothing needs you this month. Keep publishing.
Watching: replies from search partners. Two last month, two this month.
I would raise it if that went to zero for two months in a row.
```

**Steady means opportunities or real conversations are arriving at about the usual rate** (tiers 1 and 2).
Level at none is not steady. Say plainly that nothing came of it this period and for how long that has been
true. After two quarters, that is the decision to raise. See Quarterly below.

This holds for every repeating report: weekly, 30-day, quarterly, and each step of a 30-day plan.

### 30-day
What was published, outcomes by tier, what changed on the profile, what the viewer composition did, and
what to keep, stop or try. Give at most one of each, and leave out any that has nothing real in it. That is
the whole review — an executive does not need a dashboard.

### Quarterly
Whether the strategy is producing opportunity, whether the audience is the intended one, whether the
positioning still fits, and whether the effort is worth the return.

**Be willing to conclude it is not working.** If two quarters of consistent effort produced no
tier-1 or tier-2 outcomes, the honest recommendation may be that the positioning is wrong, the
audience is not here, or effort belongs elsewhere. A tool that always recommends more content is not
analyzing anything.

---

## Designing an experiment

**Test angles, not wording.** The versions must be different bets about why the reader would care: outcome,
pain, identity, proof, or contrast. Two rewordings of one claim cannot teach anything, however many people
see them. Send that test back and say why. Change only the angle, and write down the bet first. Read
`references/experiment-design.md` before setting one up.

## Wrong patterns to refuse

The most damaging output of content analytics is a false pattern the user then optimizes for. Name
these when they appear rather than reporting the pattern:

- **Survivorship.** One contrarian post went wide. That is not evidence contrarian posts work. Look
  across posts before calling anything a pattern.
- **Format confused with content.** "Carousels outperform text" may mean the carousel *topics* were
  stronger. Disentangle before recommending a format.
- **Volume read as engagement.** 10,000 impressions with 12 reactions is a worse post than 1,500
  with 30 substantive comments from the right people. Impressions are the easiest number to move
  and the least informative.
- **Ranking by numbers that measure different things.** A post at "3x my usual" and a post at "40,000
  views" cannot be put in order. One is measured against the author's own norm and the other is raw reach,
  often lifted by a famous author or a reshare. The same goes for a 7-day figure against a 30-day one, a
  total for chosen dates against a lifetime total, a comment count against a reply rate, and the user's
  numbers against a well-known creator's. **Before ranking, check that every number has the same measure,
  the same time window and the same kind of source.** If not, rank inside each group and say why the groups
  are kept apart.
- **Four weeks called a trend.** Most claimed LinkedIn trends are sampling noise. A pattern needs
  8-12 weeks before it is durable.
- **"Post more" as the answer.** Almost never correct above roughly one post a week. It is the
  recommendation that sounds like analysis and requires none.

## Required output section

Every review ends with an explicit limits block. It is not optional and it is not a hedge — it is
the part that keeps the user from over-fitting.

```
What I can't conclude from this
- Four posts is not enough to separate pillar from format. Both changed at once.
- No dwell-time data, so a "read" and a "scrolled past" look identical here.
- The Kestrel conversation may have come from the comment thread, not the post. I can't tell.
```

## Reviewing a single post

Distinct from the periodic review. Use it when one post clearly beat or missed the user's own
median, and only after **at least 48 hours, ideally five to seven days.**

**Ask the user's read before giving yours.** *"Before I look — what's your gut on what worked or
didn't?"* Their instinct is usually partly right, and starting there makes the review a
conversation rather than a verdict. It also surfaces context no metric contains.

### Diagnostics

| Pattern | Usually means |
|---|---|
| High impressions, low engagement | The hook over-promised relative to what the body delivered |
| Low impressions, high engagement per impression | The hook reached the right people and not many of them. Often a distribution problem, not a quality one |
| Comments that respond to the **hook** ("Love this", "So true") | The body did not hold them past the fold |
| Comments that respond to **specific points in the body** | The body worked. This is the signal worth chasing |
| Strong saves, weak comments | Useful reference material, not a conversation starter. Fine, if that was the goal |

**These are readings, not rules LinkedIn has published.** Each has another possible cause. A hook can
over-promise, or it can under-promise a body that was better than it. A post shown to the wrong people looks
the same as either. Say "this may mean", and say what would tell the causes apart.

### Reading the comments

Comment quality is something to look at, not a feeling. Sort each comment by **what it answers**: the hook,
a specific point in the body, another commenter, or the author as a person. Report the counts and the last
point anyone picked up. Method and examples: `references/reading-comments.md`.

### The two wrong reactions

- **Repeating a winner exactly.** It works once and then stops.
- **Abandoning a topic after one miss.** This kills good ideas before they have had a fair test.

The right move is the same angle with one variable changed — the hook, the format, or the timing —
and only one, or the next result teaches nothing either.

### Always close with the limits

For a single post, what genuinely cannot be concluded:

- Whether the **topic** is right — that needs several posts on it
- Whether **cadence** should change — that needs four or more weeks
- Whether the **format** is wrong — that needs the same angle tried another way
- Whether the **voice** is working — voice is systemic, never a per-post finding

## Diagnosing "it isn't working"

When the user reports nothing happening, diagnose in this order — the common cause is near the top
and the expensive fix is near the bottom:

1. **Cadence.** Is anything being published consistently? Most cases end here.
2. **Audience.** Who is actually seeing it? Check viewer composition before touching the copy.
3. **Positioning.** Is the claim specific enough to be memorable?
4. **Profile conversion.** Are people arriving and leaving? A content problem and a profile problem
   look identical from the outside.
5. **Content quality.** Last, not first — it is the most commonly blamed and least commonly
   responsible.

Only after 1–4 are ruled out is a rewrite the right answer. Routing straight to a rewrite is how
these tools waste a user's time on the wrong problem.

## References

- `references/confidence.md` — scoring commands, what each band lets you say, where the numbers come from
- `references/outcome-tracking.md` — recording commands, the export, the review templates, worked diagnosis
