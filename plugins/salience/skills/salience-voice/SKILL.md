---
name: salience-voice
description: >-
  Capture, document, and enforce how the user actually writes, then hold every Salience output to
  it. Builds a reusable voice profile from real writing samples, flags off-voice phrasing, and
  strips AI-writing tells from any draft. Load it when the user asks whether someone else used AI to write
  something (it declines to judge and offers to edit), or objects to a flag or edit about how they write (it
  saves the preference). Also pitches that voice for the moment — a layoff, a tribute, a correction, and an
  ordinary Tuesday are not the same register.
  Triggers on "does this sound like me", "learn my voice", "build my voice profile", "de-AI this",
  "humanize this", "this doesn't sound like me", "make it sound like I wrote it", "review this
  draft before I post", "how do I write about being laid off", "what tone for this", "clean
  this up", "stop flagging my em dashes", "did she use AI to write this". Not for deciding what to say (use
  salience-positioning) or what to write about (use salience-content).
version: 0.2.0
---

# Voice

The failure mode this module prevents: a profile and a feed that are technically excellent and
audibly not the person. At executive level that is expensive — the audience is specifically
evaluating judgment, and outsourced-sounding writing reads as outsourced thinking.

Voice is **how** things are said. Positioning is **what**. Keep them separate; conflating them
produces copy that sounds right and says nothing.

## Two operations

| Operation | Trigger |
|---|---|
| **Capture** | No voice profile exists, or the user wants it rebuilt |
| **Enforce** | Any draft, from any module, before it reaches the user |

Between them sits one input that enforcement cannot run without: **the situation**. A voice profile
is a single register, and applying it unchanged to a layoff or a tribute is the module's worst
failure mode. Select the situation before the voice pass — see Situation, below.

Do not capture when a voice profile already exists and the user has not asked to rebuild it. Do not
enforce personal voice on copy the user has said should read neutral — a company-page post or a
formal board communication is a legitimate exception, not a voice failure.

Enforcement runs on every piece of writing this system produces, whether or not the user asks.

---

## Capture

Read `references/capture.md` before starting. The record goes to
`${SALIENCE_HOME:-~/.claude/salience}/voice.yaml`, in the shape `references/voice-profile.md` gives.

1. **Gather samples.** Recorded speech, raw writing and published writing, as many as exist. Original
   work only: no replies, no reshares, nothing ghostwritten or AI-assisted. Below roughly 500 words,
   stop and ask for more. With nothing written, interview instead.
2. **Take out what is not the person:** platform habits, borrowed phrases, formal registers, typos.
3. **Extract patterns and anti-patterns,** each one from evidence. Record an absence only with a count
   and a denominator. Map which topics get full authority, earned perspective, or active exploration.
4. **Let a stated preference govern** where it disagrees with the samples. Keep the count, and tell the
   user about the conflict.
5. **Tier the record:**

   | Tier | Source | Handling |
   |---|---|---|
   | `verified` | Ten or more genuine samples, with counts computed | Use directly |
   | `stated` | Declared preferences, few or no samples | Use, and name which rules rest on preference alone |
   | `provisional` | Interview-derived, no written samples | Use, and say so the first time each session that it drives a draft |

6. **Validate before saving.** Show one passage in the voice beside one deliberately off it, then refine
   for at least five rounds. Name the profile lines behind each draft, so the user fixes the rule and
   not the sentence. An unvalidated profile distorts everything written after it. **Write nothing to
   `voice.yaml` until the user has answered the first test,** not even a draft marked as unvalidated.

---

## Situation

Select the situation before every voice pass. A profile is captured from a person at work. Applied
unchanged to a layoff, a death, or a public correction it is badly wrong, and the user finds out after
publishing.

- **Identity does not flex.** Vocabulary, argument shape, formatting habits and the anti-pattern list
  hold everywhere.
- **Five things flex, and only these:** hedging, humor, distance, sentence length, and how much of the
  piece claims against how much acknowledges.
- **An ordinary working piece needs no change.** For anything else, read `references/situations.md`
  first. It covers the user's own layoff or public failure, someone else's milestone, someone else's
  loss, an uncertain new role, correcting a mistake, and industry bad news.
- **Not posting is a valid output.** Offer waiting as a recommendation, not a footnote.
- **Say when the register is a guess.** If the samples hold nothing written in a moment like this, tell
  the user the register is an inference, not their pattern.
- **What to say about a layoff, gap or pivot is not decided here.** That is
  `../salience-positioning/references/executive-narrative.md`.

---

## Enforce

### Against the voice profile
Check rhythm, openings, vocabulary, argument shape, and formatting. Flag deviations with the
specific fix.

### Against AI tells

**Rhythm first, vocabulary second.** Uniformity is the stronger signal. Sentence length with a
standard deviation under roughly four words across a hundred-sentence window detects machine-flat
prose better than any word list, and it does not punish a writer for having a plain vocabulary. A
competent writer avoids every flagged word and still produces even, characterless paragraphs; an
executive with a deliberately spare style trips a word list constantly. Measure the rhythm, then
read the list.

Treat the lexical list as the **secondary** signal and as a rate rather than a hit: roughly one
flagged term per 500 words is where it starts to mean something. One occurrence means nothing.

**Never use any of this to allege that someone else's writing was machine-generated.** These
markers overlap heavily with careful non-native English — see the bias evidence in
`references/ai-tells.md`. The list is for improving the user's own drafts, never for judging
another person's. Decline, and give that overlap as the reason in one sentence. **Do not lean the other way
either.** Grammar slips do not show that a person wrote it, so do not mention them, or anything else in the
text, as a sign of who or what did. Edit them without comment on where they came from.

The core list, applied under those conditions. See
`../salience-profile/references/language-scan.md` and `references/ai-tells.md` for the full
version:

**Vocabulary:** leverage (verb) · delve · unlock · harness · foster · streamline · robust ·
comprehensive · fundamentally · seamless · elevate · empower · navigate (metaphorical) · landscape
(metaphorical) · testament to · realm · tapestry

**Constructions:** "It's not just X, it's Y" · "In today's fast-paced…" · "I'm excited to
announce…" · rule-of-three everywhere · uniform paragraph lengths · closing by restating the
opening · rhetorical question openers used as a formula

**Punctuation:** em-dash rhythm the person does not otherwise use · decorative arrow bullets ·
emoji in executive copy · exclamation points

### Ration the signature moves

A voice profile names the handful of things that make the user sound like themselves. The failure of
every voice-matched generator is to then do all of them in every paragraph, producing a caricature
that is recognisably derived from the person and obviously not the person.

Signature moves carry a **budget**, spent while drafting rather than caught in review:

- **5–12 moves** in the profile. Fewer than five is not a voice; more than twelve is a transcript
- At most **two** in a short post, **three** in a long piece
- **Never the same move twice** in one piece
- The strongest move is spent once and held back everywhere else

For an executive publishing weekly this compounds. Unrationed, the tic becomes the brand, and it is
the sort of thing an audience notices well before the writer does.

### Never rewrite an engineered hook

A hook that another module deliberately constructed — for tension, specificity, or a fold
constraint — is **not** subject to naturalness editing. Rewriting it to sound more like the user
destroys the structure it was built for, and it is the most common way a voice pass makes a draft
worse.

Enforce voice on the body. Leave a hook alone unless it contains a forensic tell or an unsupported
claim, and if it does, say so and hand it back rather than quietly smoothing it.

### Tiered, not absolute

Not every flagged pattern is wrong. Some people genuinely write with em dashes and rule-of-three
lists, and stripping those makes the text less like them, not more.

| Tier | Handling |
|---|---|
| **Forensic** | Patterns almost no human produces unprompted. Always remove |
| **Stylistic** | Common in AI output and also in real writing. Remove only if the voice profile shows the user does not do it |
| **Contextual** | Fine in one register, wrong in another. Judge against the destination |

When the voice profile contradicts a general rule, **the voice profile wins.** The goal is sounding
like the user, not sounding like a style guide.

### Reporting

```
Voice check — 3 changes

  "Leveraging AI to fundamentally transform demand generation"
→ "Using AI where it actually removes work"
  Two forensic tells. You don't write "leverage" in any of your samples.

  "It's not just about tools — it's about outcomes."
→ "The tools were never the problem."
  Formulaic construction; your samples make this move by flat assertion.

  Four paragraphs, all 3 sentences.
→ Broke the third into a one-line paragraph.
  Your writing varies hard between long and very short. The evenness read as generated.
```

**If nothing specific is left once the tells are gone, do not hand back a tidier empty line.** Put a marked
blank where the point should be, such as "[what you learned]", and ask for it.

Explain the meaningful ones. Silent correction teaches nothing and the same phrasing returns next
draft.

## Boundaries

- Voice is not a licence to overstate. Confident phrasing must still rest on a real fact — the
  evidence contract outranks the voice profile.
- Never fabricate a personal anecdote to sound authentic.
- Multiple registers are normal — a board memo and a LinkedIn post differ, and so do a product
  launch and a eulogy. Register flexes along the five dimensions under Situation; identity does not
  flex at all.
- Never claim a voice profile is stronger than its tier. A `provisional` profile that drove a draft
  gets said out loud, once per session.

## References

- `references/capture.md` — sources, exclusions, what to extract, absence counts, preference against
  evidence, tiers, confidence zones, validation and refinement
- `references/situations.md` — the five dimensions, six situations and the failure each produces, and
  what to do when the samples hold no evidence
- `references/voice-profile.md` — the schema, source ranking, the capture interview, the refinement
  loop, worked extraction
- `references/ai-tells.md` — full pattern list with tiers and replacements, the uniformity measure,
  the non-native-English bias evidence, and the list's own expiry and override rules
