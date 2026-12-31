---
name: salience-ads
description: >-
  Read LinkedIn Ads exports and say what is working, what is wasted, and what to change — account triage,
  conversion tracking, wasted spend, audience and demographics, frequency, creative fatigue, bids and
  budgets, lead forms, cost per lead against CRM results, scaling, and a weekly digest. Works from files the
  user downloads from Campaign Manager and their CRM. Triggers on "audit my LinkedIn ads", "why is my CPL so
  high", "where is my ad budget going", "are these leads any good", "should I scale this campaign", "is
  this ad worn out", "is my conversion tracking right", "weekly ads report", "Campaign Manager export", and any
  question about moving budget between campaigns, or request to pause an ad or change its budget. Not
  for organic posts (use salience-content) or how posts performed (use salience-analytics).
version: 0.1.0
---

# LinkedIn Ads

This module answers one question for whoever owns the budget: **what is this money producing, and what
should change?** It reads exports, does the sums, and recommends. It never touches the ad account.

The rule that governs it is the one behind the rest of Salience. **What the platform reports about itself
is a claim, and what happened afterwards is the evidence.** LinkedIn counts a lead. The CRM knows whether
it was one.

---

## Rules

1. **Use only numbers that are in the files.** If a figure is missing, say what is missing and what it
   blocks. Never fill it in from a benchmark or from memory.
2. **Calculate with code, not by eye.** Read the export with a short script, keep the row counts, and show
   the formula for any number that drives a decision. Check that the parts add up to the account total
   before using them. If they do not, say so.
3. **Ask for the smallest set of files** that answers the question. Have the user delete names, emails and
   phone numbers from a CRM file first. Counts by campaign and stage are enough. If personal data arrives
   anyway, do not repeat it or save it.
4. **Give a cause only with evidence.** Cost per lead rose 40% and the cause is unknown is a real finding.
   List possible causes as things to check.
5. **Small counts get a range.** See "How many is enough" below. When a count is too small to act on, say
   how many more would settle it. Any cost per lead or per qualified lead from fewer than 50 is given with its
   range, in the reply itself.
6. **Do not judge leads younger than the sales cycle.** Ask how long a deal takes. Leads newer than that
   have no opportunity rate yet.
7. **"Nothing needs changing" is a valid answer.** Say it, and say what is being watched.
8. **Compare like with like.** Same objective, same dates, same conversion window, same currency.
9. **Say what advice rests on.** LinkedIn's own rules are dated in the facts file. Everything else in this
   module is common practice or judgment, and the user's own numbers outrank it.

---

## What to ask for

On a computer, in Campaign Manager, choose the dates and click Export. Performance and Demographics are
separate files. What LinkedIn calls each level changes, so match on the names in the file, not the names
here. Steps, limits and dates checked: `../salience/references/platform-facts.md`, "Ads".

| Question | Files |
|---|---|
| What is wrong with this account? | Performance by ad set, last 90 days, by month · the list of conversions with their settings |
| Where is the waste? | Performance by ad set and by ad · Demographics |
| Are the leads real? | Leads by campaign · CRM counts by campaign and stage, same dates |
| Is the creative tired? | Performance by ad, by day or month |
| Can I spend more? | Performance by ad set by month · audience sizes · current budgets and bids |

Also ask for three facts no file has: **what a good lead is worth or the most they would pay for one, how
long a sale takes, and who they want to reach.** Without the first there is no way to call spend wasted.

---

## Order of work

For an account not seen before, or "what is wrong with my ads", go in this order and stop at the first
broken step. Each one makes the later ones unreliable.

1. **Measurement.** Are conversions counted once, and do they mean something? If not, no cost per lead
   below this line can be trusted. Fix it first.
2. **Spend.** Where did the money go, and what came back?
3. **Targeting.** Did it reach the intended people?
4. **Creative.** Only when the first three hold. It is the first thing people change and seldom the cause.

For a specific question, go straight to its row.

| Job | Reference |
|---|---|
| Account triage | This page, then the reference for the first broken step |
| Conversion tracking · cost per lead against CRM results | `references/measurement.md` |
| Wasted spend · demographics leaks · bids and budgets · audience · frequency | `references/spend-and-audience.md` |
| Creative fatigue · lead forms | `references/creative-and-forms.md` |
| Scaling plan · weekly digest | `references/scaling-and-digest.md` |

---

## How many is enough

Leads are few, so chance moves them a lot. If a campaign has produced this many, the true rate behind it
could be anywhere in the range (95%):

| Leads counted | Could really be |
|---|---|
| 3 | 0.6 to 8.8 |
| 5 | 1.6 to 11.7 |
| 10 | 4.8 to 18.4 |
| 20 | 12.2 to 30.9 |
| 30 | 20.2 to 42.8 |
| 50 | 37.1 to 65.9 |

So 5 leads for $1,000 is a cost per lead of $200, and also anywhere from about $85 to $625. Do not rank two
campaigns whose ranges overlap.

**No leads at all:** if a campaign has spent **three times** the most the user would pay for a lead and has
none, its true cost is very likely above that limit. Chance alone would do this about 1 time in 20. Before
that point, it is too early to call.

These are the standard ranges for counting rare events, and a test in the plugin recomputes them. They
cover chance only. They do not cover broken tracking or a bad week.

---

## Delivering it

1. **The one thing that matters,** with its amount in money. Or: nothing needs changing. When CRM counts
   are in hand, open with the share of leads that qualifies, as counts ("9 of 82 against 14 of 27"), and put
   cost second.
2. **The change to make,** ready to approve: which campaign, from what to what, what it saves or risks, and
   what result would mean undoing it.
3. **`[VERIFY]`** — broken or missing data, ranges, leads too young to judge, and causes not known.
4. **`[NEXT]`** — one, or none.

Tables on request.

## Changing a live campaign

Reading and recommending need no approval. **Salience does not change the ad account.** Pausing, starting,
editing a budget, a bid, targeting, or an ad is a step the user takes, or one that goes through
`salience-governance` as a single approval for a single change. The card gives the campaign, the old and new
value, and about how much it adds to a 31-day month. Never batch them, and never enter payment details.
Advertising spend is money, so an unclear yes is a no.

## References

- `references/measurement.md` — counting conversions once, windows, and leads against CRM results
- `references/spend-and-audience.md` — waste, who saw the ads, bids, audience size, frequency
- `references/creative-and-forms.md` — tired ads, and lead forms against landing pages
- `references/scaling-and-digest.md` — where to add money, and the weekly note
