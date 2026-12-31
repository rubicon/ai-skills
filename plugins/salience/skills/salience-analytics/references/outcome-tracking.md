# Outcome Tracking

## Recording

`LOG` below stands for `"${CLAUDE_PLUGIN_ROOT}/scripts/salience-log.py"`. It checks every record and
writes the whole file or nothing. Every command prints JSON.

### A post

```bash
LOG add --date 2026-07-14 --pillar measurement --format long-post --hook specific-number \
    --claim fact-001 --goal "search visibility with PE operating partners" --url "<post link>"
```

It returns the record's id and the two dates to come back on.

### What it produced

```bash
LOG outcome post-2026-07-14 --observed 2026-07-21 --source paste \
    --impressions 4200 --reactions 61 --comments 9 \
    --none 1 --tier2 "Priya Raman (Kestrel) commented, then messaged" --tier3 "2 saves"
LOG outcome post-2026-07-14 --observed 2026-08-13 --source reported \
    --tier1 "Kestrel intro to a CMO search at a PE-backed data company"
```

`--observed` is the day the numbers were true, not the day they were typed. The script files each
reading by its age: 5–10 days is the 7-day outcome, 26–37 days is the 30-day outcome, and anything
else is kept separately under its own date. The two are separate measurements of one post, never two
posts' worth of evidence.

Numbers it accepts: impressions, members-reached, engagements, reactions, comments, reposts, saves,
sends. Each window holds one value per number, with the day it was true. A number that was missing and is
added on a later day keeps that later day, under `observed_on`. A different number for the same day is
refused unless `--replace` is given. A number from another day in the same window is growth, not a mistake:
the one already there stays, and the answer lists it under `kept`. A date in the future is refused.

The point of the text tiers is the second command above. The impressions did nothing. One comment
thread produced the only thing that mattered, and it surfaced a month later.

### LinkedIn's export

This is a different download from the data archive that holds positions and connections. LinkedIn
documents two forms, both on a computer, from the creator analytics page
(https://www.linkedin.com/help/linkedin/answer/a704175 and
https://www.linkedin.com/help/linkedin/answer/a701208, verified 2026-12-29):

- **Export** at the top right gives an Excel file for the chosen dates.
- **Export** on the post performance table gives a CSV with each post's lifetime totals. It shows
  the five newest posts until **Load more** is clicked. LinkedIn says this table is still rolling
  out, so the user may not have it.

```bash
LOG import ~/Downloads/<file>.xlsx                       # dates read from the file name
LOG import ~/Downloads/<file>.xlsx --from 2026-07-01 --as-of 2026-07-31
LOG import ~/Downloads/<file>.csv --as-of 2026-07-31     # the day it was exported
```

- Posts are matched by link, so importing twice changes nothing. A number that disagrees with one
  recorded for the same day is listed under `conflicts` and not changed. Ask the user which is right.
- A post that grew since an earlier import in the same window keeps its first numbers and is listed under
  `kept`. Nothing is wrong and there is nothing to ask.
- A dash in a number column is read as not available, never as zero. LinkedIn documents the dash for the
  table on the page. Whether the downloaded CSV uses it too is unconfirmed.
- The Excel file counts only the chosen dates. A post published before the first day is skipped,
  because its numbers would be partial. Export a longer range to include it.
- Imported posts have no pillar, format or hook. Read each one, propose labels, and run
  `LOG label ID --pillar … --format … --hook …` once the user agrees.
- LinkedIn does not publish the column layout, so the script finds columns by their headings and
  stops with a message when it does not recognise them. If that happens, use the paste path.

### By paste

No export is needed. Ask the user to open the post's analytics and paste what it shows, then record
it with `outcome --source paste`. This is a full path, not a reduced one.

### An experiment

```bash
LOG experiment add --id exp-004 --started 2026-06-01 --window-days 30 \
    --hypothesis "Leading the headline with the CAC number raises views from search partners" \
    --changed "Headline v2 to v3" --baseline search_appearances=84 --baseline views=61
LOG experiment observe exp-004 --date 2026-06-08 --group after --metric views --value 23
LOG experiment result exp-004 --result search_appearances=79 --result views=94 \
    --conclusion "Search appearances flat, views up. The keywords did not change; who clicked did." \
    --note "One 30-day window, one change, no control. Directional only."
```

Use `observe` when single measurements exist, such as one week's views. Never split a total into
made-up measurements. Always record the limits. An experiment with no control over one month is
directional, and saying so protects the user from over-fitting to noise.

### An older YAML log

Earlier versions kept `content-log.yaml` and `experiments.yaml`. An empty one needs nothing. When
`status` lists one under `needs_conversion`, enter each record with the commands above, show the
user the count from both files, and once they agree run `LOG converted content-log.yaml`. That
renames the old file and keeps it. Do not review from a log that is only partly converted.

### Correcting and removing

`--replace` corrects numbers and tiers. `LOG remove ID` deletes a record for good, so confirm the id
with the user first. `LOG show` prints everything.

## The 30-day review

```
30 days - August

Published    4 posts, 1 article
Outcomes     1 search-firm conversation about a live CMO mandate (Kestrel)
             3 qualified conversations - 2 peer CMOs, 1 PE operating partner
             Target-profile share of profile views: 18% -> 41%
Profile      Headline v3 shipped Jun 1; About rewrite shipped Aug 12

Keep    The measurement pillar. Both tier-2 conversations came off those two posts.
Stop    Reposting the newsletter as a standalone post. Three attempts, nothing above tier 4.
Try     One leadership-pillar post. That pillar is at 0% and it's the one boards read.
```

Keep, stop and try are each optional. In a steady month, with tier 1 or 2 outcomes still arriving, the whole review can be "Nothing needs you",
the outcomes, and what is being watched.

Five lines of substance. An executive does not need a dashboard, and a dashboard invites optimizing
tier-4 numbers because they are the ones that move.

## Attribution honesty

Most of what matters cannot be cleanly attributed, and pretending otherwise is the failure mode of
every analytics tool.

1. **Report correlation as correlation.** "The three posts before that inquiry were all measurement
   pillar" — not "that pillar generated it."
2. **The script sets the confidence.** Score every comparison and keep to the wording its band allows.
   When it cannot support a conclusion, say what would. See `confidence.md`.
3. **Prefer the boring explanation.** Cadence, timing, and audience size explain more variance than
   hook selection.
4. **Never invent a metric.** If it is unavailable, say what would be needed to know it.
5. **Name the confound.** A post that outperformed the week a funding announcement dropped did not
   necessarily outperform.

## Diagnosing "it isn't working"

In order. The common cause is at the top; the expensive fix is at the bottom.

1. **Cadence** — is anything being published consistently? Most cases end here
2. **Audience** — who is actually seeing it? Check viewer composition before touching copy
3. **Positioning** — is the claim specific enough to be remembered?
4. **Profile conversion** — are people arriving and leaving? A content problem and a profile problem
   look identical from outside
5. **Content quality** — last. The most blamed and least often responsible

Routing straight to a rewrite is how these tools waste a user's time on the wrong problem.

## Concluding it is not worth it

If two quarters of consistent effort produced no tier-1 or tier-2 outcomes, say so and offer the
real options: the positioning is wrong, the audience is not on this platform, or the effort belongs
elsewhere.

A tool that always recommends more content is not analyzing anything. For some executives the honest
answer is that three deepened relationships would outperform a year of posting, and
`salience-engage` is where that work happens.
