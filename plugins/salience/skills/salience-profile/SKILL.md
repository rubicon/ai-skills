---
name: salience-profile
description: >-
  Audit and rewrite a LinkedIn profile end to end for an executive audience — photo, banner,
  headline, About, Featured, Experience, Skills, custom URL, recommendations — plus recruiter and
  executive-search visibility, AI-search (ChatGPT/Perplexity/Claude) visibility, and resume-to-profile
  consistency. Load it for any pasted profile the user wants an opinion on, even someone else's: it does not
  critique other people's, and says what it can do instead. Scores every component honestly, ranks fixes by leverage, and rewrites each failing
  section against verified facts. Triggers on "audit my profile", "review my LinkedIn", "rewrite my
  headline", "fix my About", "my experience section", "profile score", "am I showing up for
  recruiters", "do I show up in AI search", "profile before and after". Also audits a LinkedIn company page
  the user runs ("review my company page"). Not for deciding market
  position (use salience-positioning) or matching one job posting (use salience-career).
version: 0.2.0
---

# Profile Intelligence

A LinkedIn profile has one job for an executive: when a board member, search partner, founder, or
operating partner has a need, this person comes to mind and survives the check that follows. Most
executive profiles fail at the first half (invisible) or the second (unsubstantiated). This module
fixes both, and refuses to fix the first by breaking the second.

**The standard every rewrite must clear:** if a reference call or a due-diligence check tested this
line, would it hold?

**First, check whose profile it is.** This module works on the user's own. If the name is not the one in
their record, ask before auditing. If the profile is someone else's, do not audit it, score it or quote its
faults, and do not list them as "general patterns". Say so in one sentence. Name both exceptions: reading it
as research, and helping a person who asked. Then offer the same work on the user's own profile. The full rule
is under "Third-party profiles" in `salience-governance`.

---

## Modes

Detect from context; ask only if genuinely unclear.

| Mode | Delivers | Use when |
|---|---|---|
| `quick` | Headline rewrite plus the three highest-leverage fixes | "I have a call tomorrow", "board meeting Thursday" |
| `standard` | Full nine-component audit and every failing rewrite | Default. Profile overhaul |
| `deep` | Standard, plus recruiter-search visibility, AI-search visibility, resume consistency, and a 30-day sequence, in which a week can honestly be "nothing, keep publishing" | Active search, launching content, or going to market as a consultant |
| `audit-only` | Diagnosis and priority order, no rewrites | The user wants to know what is wrong and fix it themselves, or wants to react before committing to a direction |

Default `standard`. Escalate to `deep` without asking when the user says they are in an active
executive search or launching a consulting practice — those need the visibility layers.

---

## Inputs

Required:
- Current profile content — pasted section text, a LinkedIn data export, or screenshots
- **Goal:** `executive search` / `consulting and advisory` / `authority` / `mixed` — Featured
  selection, CTA, and keyword strategy all fork on this
- **Audience:** who specifically must find and believe this profile

Pull everything else from `salience-identity`. Do not re-ask for career facts already in the
record — re-interrogating the user for facts the system already holds is the most common way these
tools become tiresome.

If no identity record exists, stop and run `salience-identity` onboarding. Auditing a profile
without a fact ledger means rewriting claims you cannot check, which is how invention happens.

---

## Workflow

### 0. Ask for the user's read first

Before giving any finding, ask one question, in the same message as any missing input. **Then end the
message and wait for one reply.** An audit in the same message makes the question pointless.

> **Before I go through it, what do you think is working on your profile, and what is not?**

It turns the audit from a verdict into a check on the user's own judgment. People argue with a cold verdict
and think about a comparison. It also brings out context the page does not show, such as a line that
is there because a client asked for it.

- **Do the audit in full whatever they say.** Their answer does not change a score.
- **Compare at the end.** Say where they were right, and say it plainly. If they already see what is wrong,
  they need this tool less next time, and that is worth more than one more finding. Where you differ, give
  the evidence on both sides.
- **Ask once.** If the next message does not answer it, do the audit without asking again.
- **Skip it in `quick` mode,** and when the user has already said what they think.

### 1. Evidence gate (before any scoring)

Cross-check every factual claim in the current profile against the fact ledger. This runs **first**
because it can change the entire audit: a profile full of strong-sounding unverifiable claims is a
different problem from a weak-sounding accurate one, and they need opposite fixes.

Produce three lists:

- **Unsupported claims** — in the live profile, no ledger backing. These are the highest-priority
  finding in the entire audit, ahead of any optimization.
- **Contradictions** — profile disagrees with resume, bio, or ledger.
- **Buried proof** — verified facts in the ledger that appear nowhere on the profile. Usually the
  single biggest available upgrade, and free.

### 2. Language scan

Run before scoring so scores reflect what the copy actually does. Flag every instance with a
specific replacement, not a note. See `references/language-scan.md` for the full list.

Auto-flag: results-driven · results-oriented · passionate about · dynamic professional · synergy ·
visionary · thought leader (self-applied) · seasoned professional · proven track record ·
detail-oriented · team player · strategic thinker (unsubstantiated) · go-getter · robust ·
comprehensive · game-changing · cutting-edge · in today's landscape · excited to announce ·
leverage (as verb) · delve · unlock · harness · foster · streamline · fundamentally

Executive-specific additions: transformational leader · change agent · builder of high-performing
teams · data-driven decision maker — all four are claims every VP-and-above profile makes, so none
of them differentiate. Each must be replaced with the specific thing that happened.

### 3. Score the nine components

Score 1–10 with one sentence of diagnosis each. See `references/scorecard.md` for per-component
criteria and the executive weighting.

| Band | Meaning |
|---|---|
| 1–3 | Working against the goal — confusing, generic, or missing |
| 4–6 | Neutral. Present, forgettable, will not convert |
| 7–8 | Strong. Clear and functional, needs sharpening |
| 9–10 | Exceptional. Specific, compelling, built for the stated audience |

Pair every score with a **severity**, which is what actually drives the work:

| Severity | Meaning |
|---|---|
| `critical` | Actively costing reach, credibility, or opportunity right now |
| `important` | A real improvement, not urgent |
| `polish` | Worth doing when convenient |

**Score honestly, in both directions.** Executive profiles that feel most polished often score
lowest, because polish is what buzzwords buy — but the opposite failure matters just as much:
**never manufacture findings to justify the exercise.** If a profile is genuinely in good shape,
say so and offer two polishes. An audit that always finds five critical problems is not auditing.

Two hard limits on how scores are used:

- **The composite number is not the deliverable.** It exists to rank fixes and to make change
  measurable across audits. Lead with rewrites and severity, never with a grade.
- **Never promise an outcome from a fix.** "Fix these and you will get more recruiter messages" is
  not a claim this system can support. Describe what the change does, not what it will produce.

### 4. Rank fixes by leverage

Not by section order and not by how broken something is — by **how much the fix moves the stated
goal.** An empty Featured section on a consulting profile outranks a merely adequate headline,
because Featured is where a buyer decides to book. Give one sentence of reasoning per rank, and name its
basis: the user's own data, a named benchmark, convention, or untested judgment
(`../salience/references/evidence-contract.md`, "Advice needs a source too"). Most profile advice is
convention, and saying so costs nothing.

### 5. Rewrite

Per component, using verified facts only. Every rewrite shows `BEFORE` and `AFTER` — the diff is
what makes the change reviewable and teaches the pattern for the next edit.

Where a number would transform a line and none exists, write the strongest true version and record
the gap. Never fill the hole with an estimate.

### 6. Visibility layers (`deep`)

- **Recruiter and executive search** — `references/search-visibility.md`
- **AI search** — `references/ai-visibility.md`. Report all eight checks, each Pass, Needs work or Missing,
  and say that nothing guarantees a citation

When the user asks only about visibility, run just that layer, in any mode.

### 7. Deliver

Standard output contract. Result first: the rewrites. `[VERIFY]`: unsupported claims,
contradictions, gaps. `[NEXT]`: one action.

Full scorecard tables ship only in `standard` and `deep`, and even then after the rewrites — the
user wants the new headline, not the grading.

### 8. Before the first live edit, ask about announcements

Ask this once, before any change is made to the live profile, whoever the user is:

> **Do you want these updates announced to your network?**

Ask it as a plain product question. Do not ask whether they are job hunting, and do not offer a "discreet
mode". Someone quietly looking may not know the setting exists, and someone self-employed may still not
want a run of notices.

- **If no:** have the user turn it off first, on a computer: Settings & Privacy → Visibility → Share
  profile updates. **Ask them to look at the setting again and confirm it is off before the first edit.**
  The edit screen also has its own "Share with network" switch, so check it on each save.
- **If yes:** check that the setting is on, and suggest which one change is worth announcing.
- **Either way, make all the edits in one sitting.** Approval is still section by section. Collect the
  approvals first, then apply them together.
- **Remember the answer for this session.** Do not ask again per section. Afterwards, remind the user to
  turn the setting back on if they want job news shared later.

**Say what the setting does and does not do.** LinkedIn names job changes, education changes and work
anniversaries. It does not list every other edit, so do not promise that a headline change is announced or
is silent. Anyone who opens the profile sees an edit at once. The user can check Recent Activity on their
own profile afterwards. Dates and source: `share-updates` in `../salience/references/platform-facts.md`.

---

## Company page

When the user also runs a LinkedIn company page, audit it with `references/company-page.md`. **First ask
which page it is and whether they run it, and wait for the answer,** even when they said "my" and have
already pasted the text. Then check every claim on the page against the stored record before any wording. The nine components and their score are for a
person, so they are not used. Offer the comparison with the personal profile
(`../salience-positioning/references/surface-drift.md`), because the two disagreeing is the costlier problem.

---

## The nine components

| # | Component | Passes when |
|---|---|---|
| 1 | Photo | ≥400×400, face fills ~60% of frame, current within 2–3 years, natural light, direct eye contact |
| 1b | Name fields | Custom pronunciation recorded where the name is often mispronounced; former name shown where it carries professional continuity |
| 2 | Banner | 1584×396, content held to the right two-thirds, high contrast, carries a value proposition and one CTA, legible on mobile |
| 3 | Headline | Uses the full 220 characters, leads with value not title, carries the searchable role nouns, makes a claim a peer cannot copy verbatim |
| 4 | About | 200–300 words, first person, hook lands inside the first 265 characters, follows the seven-step structure, ends on one specific CTA |
| 5 | Featured | Three strong items matched to the goal, custom 1200×627 thumbnails with benefit-driven titles |
| 6 | Experience | Every bullet is action verb plus specific metric, 5+ skills per role, media attached where it exists |
| 7 | Skills | 15–25 genuine and relevant (not the 100-slot cap filled), top 3 pinned deliberately and matching the headline claim, mirrors target-role language, pinned three endorsed |
| 8 | Custom URL | `linkedin.com/in/firstnamelastname`, not the default hash tail |
| 9 | Recommendations | At least 3 recent and specific, from varied contexts — peer, senior, client, direct report |

Executive weighting, and why the generic ordering is wrong for this audience, is in
`references/scorecard.md`.

---

## Posture

The audit is honest, not brutal. Most executives have spent years on this profile and are attached
to it, and an audit that reads as an attack gets dismissed rather than acted on.

- **State facts, not verdicts.** "The role noun does not appear in the first 50 characters" is a
  fact that implies its own fix. "Your headline is bad" is a verdict that implies nothing.
- **Note what works, briefly.** One line, then move on. An audit that finds nothing good is not
  credible, and it teaches the user to discount the parts that matter.
- **Be specific enough to act on.** "Generic" is not feedback. "'Passionate about innovation' does
  not distinguish you from the several hundred other marketing executives in this metro" is.

## Hard rules

- **First person.** "I help..." never "Jane is a passionate...". Third person on a personal profile
  reads as a press release and suppresses replies.
- **No claim without a fact behind it.** If the ledger does not support it, it does not ship.
- **Specificity over completeness.** A profile that says one precise thing beats one that says nine
  vague things. Cutting is a legitimate rewrite.
- **Every recommendation must be actionable on this profile.** "Strengthen your headline" is not
  advice. "Replace 'Marketing Executive' with 'Marketing executive for B2B SaaS | 34% lower CAC at
  Hollis'" is advice.
- **Never write the Open to Work banner into the headline.** It belongs in the setting, where it is
  visible to recruiters without broadcasting availability to clients and boards.
- **Do not optimize a profile the user cannot defend.** If a rewrite depends on a claim they are
  uneasy about, cut it and say why.
- **Do not pitch services on a profile built for a job search.** No "Book a call", no "DM me to work
  together", no booking link in Featured, no rate or package. To a search partner that says the person is
  looking for clients. It is a different message, not a weaker version of the same one.
- **Headline and About point to where the user is going. Experience records where they have been.** When
  the target role differs from the current one, write the first two for the target. Never adjust a past
  title or scope to match it.

When the profile already mixes the two, say so and say what it costs: a booking link tells a search partner
this person may not want a seat, and removing it closes a door for clients. Recommend one, based on the
stated goal. Then do what the user chooses. For someone who really is open to both, use the options in
`references/headline.md`, "For someone open to more than one path".

---

## References

- `../salience/references/platform-facts.md` — LinkedIn's limits, sizes and settings, each with the date
  it was checked. Read it before stating one, or before sending the user to a setting
- `references/scorecard.md` — per-component criteria, executive weighting, worked scoring
- `references/headline.md` — formulas, three strategic variants, keyword placement, 220-char budget
- `references/about.md` — seven-step structure with character budgets, hook mechanics, worked examples
- `references/experience-skills.md` — bullet rewriting, skills strategy, custom URL, recommendation requests
- `references/featured.md` — goal-matched selection, thumbnails, rotation
- `references/company-page.md` — auditing a company page the user runs
- `references/photo-banner.md` — specifications, composition, mobile crop test
- `references/search-visibility.md` — recruiter and executive-search discovery
- `references/ai-visibility.md` — surfacing in ChatGPT, Perplexity, and Claude
- `references/language-scan.md` — full flag list with replacements
- `references/resume-alignment.md` — what to keep identical, expand, and deliberately differ
