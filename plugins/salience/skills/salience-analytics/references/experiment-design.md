# Designing an Experiment

The angles to choose from, on one topic:

| Angle | The bet | On one topic, a tool consolidation |
|---|---|---|
| **Outcome** | They want the result | "Reporting went from three weeks to two days" |
| **Pain** | They recognize the problem | "Fourteen tools, and nobody could answer a basic question" |
| **Identity** | They see themselves | "If you inherited a stack you did not choose" |
| **Proof** | They want evidence it is real | "Here is the audit, tool by tool" |
| **Contrast** | They hold the opposite view | "The cheapest tool was the most expensive one we owned" |

1. **Offer three to five angles, then pick two to test.** More versions split the same few posts further.
2. **Check they are different bets.** If the user could believe both for the same reason, it is one angle.
   Send back a "test" of two phrasings and say why.
3. **Change the angle and hold the rest:** format, length, day, audience. Otherwise the result has two
   explanations.
4. **Write down the bet first,** including what result would change what the user does next. If no result
   would, do not run it. `salience-score.py declare` is how it is written down: it fixes the groups, the
   metric and the dates before any result exists.
5. **Every angle must be true.** The facts come from the ledger. An angle chooses which true thing leads.

## Recording it so it can be scored

| Where | How the angle is recorded | Then |
|---|---|---|
| **Outreach** | Each message is one measurement in the experiment, with the angle as its group | `declare ID --hypothesis "…" experiment --surface outreach --metric reply --groups outcome proof --to DATE` |
| **Posts** | The angle goes in the post's hook label when it is recorded: `salience-log.py add … --hook outcome` | `declare ID --hypothesis "…" posts --by hook_type --groups outcome proof --metric comments --window d7 --from DATE --to DATE` |

A post has one hook label, so during a test it holds the angle and nothing else. Label it the day it is
published. A label added after the numbers are in does not count. Posts are slow: most people will not
publish enough in a year to settle one. Say so before starting, and offer outreach when the question fits it.

A clear difference between two angles still needs enough posts to trust. A well-sized test of two
near-identical versions is still noise.
