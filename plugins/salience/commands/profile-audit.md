---
description: Audit and rewrite a LinkedIn profile against verified facts
---

Arguments: `$ARGUMENTS` — optionally the goal (`executive search`, `consulting`, `authority`) and
the mode (`quick`, `standard`, `deep`). Infer from context when absent.

Load the `salience-profile` skill.

Check whose profile it is before anything else. If the name is not the one in the user's record, ask. If it is
someone else's, do not critique it: follow "First, check whose profile it is" in that skill.

Required before scoring: the goal, the audience, and the current profile content (pasted sections,
a LinkedIn export, or screenshots). Pull everything else from the identity record — do not re-ask
for career facts already stored.

If no identity record exists, stop and run `salience-identity` onboarding first. Auditing without a
fact ledger means rewriting claims you cannot check.

First ask for the user's own read and wait for one reply. Skip this in `quick`, or if they already gave it.

Then run in order: evidence gate → language scan → score the nine components → rank by leverage →
rewrite → visibility layers if `deep` → deliver.

Rewrites come before the scorecard in the output.
