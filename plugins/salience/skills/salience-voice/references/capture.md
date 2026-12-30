# Capturing a Voice

How to build the voice record. Read this before capturing or rebuilding a profile. The schema and a
worked example are in `voice-profile.md`.

## Samples

Enough genuine writing to see a pattern. Three or four substantial pieces works; 10-20 short posts
works better. A pattern in one sample is a coincidence.

Three source families. Use as many as exist, and record which supplied what — full ranking in
`voice-profile.md`.

**Recorded speech is the truest source, and executives have the most of it.** Panels, podcasts,
conference talks, all-hands recordings. Unedited, carrying real cadence and the words the person
reaches for under mild pressure, and a senior executive usually has far more of it in public than
they have writing. Sixty to ninety minutes of transcript is a strong corpus on its own. Rank it
**above** published writing for cadence and vocabulary, **below** it for register and formatting —
nobody speaks in paragraphs.

**Raw writing gives the voice under mild pressure.** Slack, unedited peer email, anything written
while annoyed or convinced.

**Published writing gives the destination register.** The user's own posts, ideally `Shares.csv`
from a data export — free, large, zero-effort.

A voice built only from polished writing is flatter than the person; only from Slack, too loose to
publish; only from transcripts, lost on where the paragraphs go.

**Exclude replies, reshares, quote-posts, and comments on other people's work.** They carry the
other person's frame and half their vocabulary, and they drag the profile toward whoever the user
was answering. Original posts only.

**Poor sources:** anything ghostwritten · press releases · copy already AI-assisted · anything
committee-edited · a résumé

**Minimum gate: roughly 500 words.** Below that, stop and ask for more rather than extracting a
profile that is really a guess:

> "That's too little to find a reliable pattern. Two or three more — old emails, Slack, a
> transcript — and the messier the better."

## Exclusion check

Before extracting, identify what in the samples is **not** the person:

- Platform conventions mistaken for voice — LinkedIn's one-line paragraphs, hashtag habits, the
  short-line cadence the format encourages
- Quoted or borrowed phrasing from someone else
- Unusually formal registers — a legal disclaimer, a press release, board minutes
- Typos and autocorrect artifacts

This step matters most with LinkedIn samples specifically. Extract voice from a feed without it and
you encode LinkedIn's house style as if it were the person's.

Ask directly: *"Send me three or four things you wrote yourself — a memo, a long email, a post you
liked. Unpolished is better than polished."*

If the user has nothing written, capture voice by interview instead: ask four questions they care
about and transcribe how they answer. Speech is closer to real voice than most business writing.

## What to extract

Write to `${SALIENCE_HOME:-~/.claude/salience}/voice.yaml`:

- **Sentence rhythm** — average length, variance, whether they use fragments
- **Opening habits** — how they start: claim, question, story, concession
- **Signature constructions** — patterns that recur across samples
- **Vocabulary** — words they reach for, and the register they hold
- **Argument shape** — do they lead with the conclusion or build to it
- **Concession behavior** — how they handle the counterargument
- **Humor** — present or not, and what kind. Dry, self-deprecating, none
- **Hedging tolerance** — how much qualification is natural to them
- **Formatting** — lists vs. prose, paragraph length, emphasis habits
- **Anti-patterns** — things they visibly never do

Anti-patterns matter as much as patterns. A person who never uses exclamation points and never
opens with a question has told you two firm rules.

## Record absence, with counts

An anti-pattern is only worth having if it was measured. "You have not used 'leverage' once across
eleven samples" constrains generation. "Avoids corporate jargon" is a guess wearing a finding's
clothes.

Count the candidate across the sample set and record the denominator in `absence_signals` —
`{pattern: "em dash", observed: 0, samples: 40}`.

This is what makes the AI-tell pass safe. With counts, Salience says *"you have not used this once
in forty posts"* — a fact about this person — rather than *"this reads as machine-written"*, which
is a rule about writing in general and is wrong often enough to matter. It protects in the other
direction too: a construction the user demonstrably **does** use is then defended by evidence
rather than by judgment.

**Do not assert an absence you have not counted.** Where the samples are too few to count against,
say the profile is thin on that point rather than stating a negative you cannot support.

## Stated preference outranks sample evidence

Two kinds of statement go into a voice profile, and they are not the same kind of thing:

- **Sample evidence describes what the voice is.** Absence counts live here. "No em dashes in 40
  samples" is a finding.
- **A stated preference declares what the voice should be.** "I never use hashtags" is an
  instruction, not a report. It is a boundary, the same shape as `boundaries.will_not_claim` in the
  identity record.

**Where they disagree, the stated preference governs — and the evidence is recorded, not
discarded.** One stray hashtag from 2019 does not overturn an instruction. Say the disagreement out
loud rather than silently picking a side:

> "You said you never use hashtags. I found two, both from 2019. I have recorded the preference as
>  the rule and kept the count — tell me if those old posts are actually the truer signal."

Silently siding with the evidence argues with the user about their own intent. Silently siding with
the preference enshrines whatever they happened to say that day. Naming the conflict costs one
sentence and is right in both directions.

## Tier the record

Salience tiers every career fact and then stores the voice profile as an untiered blob. A voice
built from forty real posts and a voice built from four interview answers are not the same object,
and every downstream draft inherits the difference unmarked.

| Tier | Source | Handling |
|---|---|---|
| `verified` | Ten or more genuine samples, with counts computed | Use directly |
| `stated` | Declared preferences, few or no samples | Use, and name which rules rest on preference alone |
| `provisional` | Interview-derived, no written samples | Use, and say so the first time each session that it drives a draft |

A `provisional` profile carries its own replacement prompt: *"This was built from what you told me,
not from what you wrote. Send me four real samples when you have them and I will rebuild it."*

## Confidence zones

A flat voice profile makes a person sound equally certain about everything, which is the fastest way
to sound fake. Map expertise into three registers and record which topics sit where:

| Zone | When | Sounds like |
|---|---|---|
| **Full authority** | Genuine expertise, years of evidence | No hedging. "This is what happens when you..." |
| **Earned perspective** | Real experience, not mastery | "In my experience..." / "Every time I've seen this..." |
| **Active exploration** | Learning it now, in public | "I'm testing..." / "What I'm seeing so far..." |

For an executive this is the difference between credible and grandiose. Writing about a core
discipline in exploration voice reads as falsely modest; writing about something genuinely new in
full-authority voice is the single most damaging voice error available, because the audience most
likely to notice is the audience being targeted.

Record the zone per topic. `salience-content` reads it when choosing how to pitch a claim.

## Validate before saving

Write the same short passage twice — once in the captured voice, once deliberately off it — and
show both:

```
This sounds like you:
  "The measurement layer broke before the marketing did. Everyone argued about creative for
   two quarters."

This doesn't:
  "In today's evolving landscape, it's crucial to leverage data-driven insights to unlock
   marketing potential."
```

Then ask: *"Does the first one sound like you when you're not overthinking it? What's off?"*

The contrast is what makes the test work. Shown alone, almost any competent passage reads as
plausible; shown against a wrong version, people identify the mismatch immediately.

**Source every anti-pattern to evidence.** "You never used 'leverage' across eleven samples" is a
finding. "Avoid corporate jargon" is a guess wearing a finding's clothes.

An unvalidated voice profile is a guess that will silently distort every future output. If the user
says it is close but off, ask what specifically is off — that answer is usually the most valuable
line in the whole profile.

## Refine, and show your work

One validation round is not enough to converge, and the most useful thing a round produces is not
the corrected sentence — it is the corrected rule.

Run **at least five rounds**. Each round, draft three short samples on topics drawn from the user's
own material, and **name the profile lines that produced each one** — `From: openings.habits "flat
assertion" · argument.shape "conclusion first" · humor "dry, one line"`. Worked example in
`voice-profile.md`.

Naming the source lines makes the profile auditable. A user who dislikes a sentence can see it came
from `hedging: low` and fix the rule, instead of fixing the sentence and meeting the same problem
again next week.

Five rounds is a floor, not a target. Keep going while corrections are still changing rules; stop
when they are only changing wording.

## Check your own work first

Before showing the profile, answer these honestly. The same evidence discipline that governs career
facts governs voice extraction:

- Are the signature phrases actually **in** the samples, or did I infer them from tone?
- Does the anti-pattern list name specific words, or vague categories?
- Do the two validation passages differ in a way a reader would actually notice?
- Are the confidence zones mapped to named topics, or generic?
- Could someone else write in this voice from this document without asking a follow-up question?

Flag the gaps rather than papering over them: *"The anti-pattern list only has two entries, which
isn't enough to constrain anything. Send me two more samples or tell me three phrases you'd never
use."*
