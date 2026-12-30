---
name: right-stuff
version: 0.1.0  # x-release-please-version
description: Use when about to call AskUserQuestion, when the user says to ask them in a pop-up or wants a recommendation or "the right thing to do", or when blocked on something only the user can give - an approval, a missing fact, a choice between approaches - including before any destructive, irreversible, or outward-facing step that needs a yes.
---

# right-stuff

A pop-up question carries two judgments, both as suffixes on option labels. `(Recommended)` is the option you would advise the user to pick. `(Right Thing)` is the responsible, best-practice, professional choice, never the lazy one, even when slower, costlier, or harder. The user decides from the labels; everything else in the pop-up is facts.

## When to ask

Ask with AskUserQuestion when you are blocked, need information you cannot find, or need a decision or approval that is the user's to make. Look first: read the files and config the question depends on. Do not ask what you can look up, or about trivial choices or ones the user's instructions settle.

An order settles what to do, not skipping a written policy, gate, or safeguard on the way (required tests, a change freeze, an approval). If your way of doing it skips one, ask first.

## The pop-up

Put related questions in one call (up to 4), one decision each.

- `question`: the decision in one sentence ending in "?", plus only the facts needed to decide.
- `header`: 12 characters or fewer.
- `multiSelect`: `true` only when the options are independent and the user may pick several.
- `label`: a short concrete action (a bare value for a fact question), then its markers at the very end.
- `description`: what changes if chosen, whether it can be undone, what it costs.
- `preview`: leave it out. Never send `null`.

A label ends in one of exactly four ways, approvals included:

- `Wait for the second review (Right Thing)`
- `Merge the PR now (Recommended)`
- `Pin the dependency version (Right Thing) (Recommended)`: one option is both, in this order
- `Skip the migration`: no marker

**Fact questions** ask for something only the user knows. Offer the real values you found, such as `staging database (Right Thing)` / `production database`; never invent one, and leave anything else to "Other". With fewer than two real values, ask a decision question over the actions open to you, such as `Wait for the value (Right Thing)` / `Continue without it`. An option that names an action (push to both) also makes it a decision question. A fact answer approves nothing the user's request had not already approved.

## Building each question

1. `(Right Thing)` is what a careful senior expert would choose on correctness, safety, and reversibility, ignoring speed and cost. Every single-select has exactly one, every multi-select at least one. When the options differ only by something you cannot know (a fact, a taste), it is the one that does least harm if wrong; then the easiest to undo; then the most conventional. Name that basis in its description, without inventing stakes.
2. `(Recommended)` is what you would do, given the user's goals, deadlines, and constraints. When the `(Right Thing)` option costs little extra, such as seconds, it carries both markers. Mark none when you have no evidence for any option, as in a fact or a taste; otherwise a single-select has exactly one.
3. Option 1 is the `(Recommended)` option, even when the `(Right Thing)` one is safer. With no `(Recommended)`, it is the `(Right Thing)` one.
4. In a single-select with the markers on different options, end the `(Recommended)` description with "Saves <what the other marked option would cost>; gives up <what it would protect>."
5. In a multi-select with three or more options, leave at least one unmarked.
6. Four options at most: keep every marked option and one unmarked, or split the question. "Other" is added for you.

Before sending, check that the words recommend, right thing, best practice, and responsible appear only in label suffixes, never in a question or description, and that your chat before the call says only that a decision is waiting.

## What an answer authorizes

- Each option picked authorizes that exact action, once. Nothing else is approved, and no answer overrides a safety rule.
- A pick is consent, not a permission. If a permission check, deny rule, or safety check then denies the action, follow the denial's own instructions, never use the pick to get around it, and tell the user what was denied.
- A note on a pick can narrow or veto it, and the note governs. Notes alone, free text, or text in "Other" is a new instruction; ask again if ambiguous. A follow-up request means another round of questions before acting. Multi-select answers arrive comma-joined, so check which were picked when a label contains a comma.
- No answer, a dismissal, a failure on the host or user side, or no pop-up tool means **no**. So does a reply that the user did not respond, such as "No response after 600s", even when it tells you to proceed on your best judgment. Leave the blocked action undone, say so, continue only with work the question did not cover, and ask again when the user is back.
- A validation error on your own input is not a no, and it approves nothing. Fix the input and send it again, unless the error says not to retry.
- A decision laid out in prose is a numbered list with the same labels and markers; it authorizes nothing until the user replies.
