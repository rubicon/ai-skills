# Measurement

Two jobs: check that conversions are counted properly, then check what they turned into. LinkedIn's rules
below are dated in `../../salience/references/platform-facts.md`, "Ads".

## Conversion tracking audit

Ask for the list of conversions with their type, source, window, attribution setting, last-seen date, and
count for the period. Work down the list and stop at a failure that makes the counts unusable.

| Check | Problem | What to do |
|---|---|---|
| **Is it alive?** | No conversion seen in weeks while clicks continue | Test it on the live page before anything else |
| **Is it a real result?** | A page view or a button click counted beside a form or a sale | Report the real ones only. Keep the rest for diagnosis |
| **Is it counted once?** | The same action arrives from the browser tag and from the server | Both must carry the same event ID. LinkedIn then drops the server copy. Without matching IDs, one lead is two |
| **Is it on the right campaigns?** | A conversion attached to nothing, or to everything | List campaigns that spend with no conversion attached. They will always look like waste |
| **What window?** | The default is long, and counts people who only saw the ad | Split clicks from views. A view-only conversion shows the ad was on a screen, not that it worked |
| **Which campaign gets credit?** | One setting credits every ad set the person touched | Then ad set totals add up to more than the real number. Use the account total |
| **Does it match reality?** | LinkedIn says 60, the form tool says 41 | Compare one closed month. State the gap. Do not explain it away |

A window or credit setting that changed part way through a period makes before and after incomparable. Ask.

**The result is one of three:** counts can be trusted · counts can be trusted with a stated correction ·
counts cannot be trusted, so nothing after this is reliable until it is fixed.

## Cost per lead against CRM results

LinkedIn reports a lead the moment a form is sent. The business is paid when a deal closes. This joins the
two, and it is the most valuable file in the module.

**Need:** spend and leads by campaign from LinkedIn, and counts by campaign from the CRM for each stage,
such as qualified, opportunity and won, for leads **created** in the same dates. How the CRM knows the
campaign matters: ask whether it is a hidden field, a tracking link, or typed by hand.

1. **Match first.** What share of LinkedIn's leads appear in the CRM? Report it before anything else. If a
   third are missing, the finding is the missing third, not the cost per lead.
2. **Keep only leads old enough to have finished.** Set the younger ones aside and say how many.
3. **Work out cost per lead, per qualified lead, per opportunity, and per win,** for each campaign. Give the
   count beside every one, and the range when the count is small.
4. **Compare the share that qualifies, then the cost.** The share usually shows a difference first, because it
   uses every lead. The cheapest campaign per lead is often not the cheapest per qualified lead. Lead with
   that reversal only when the two cost ranges do not overlap.
5. **Give the reason a lead was rejected** where the CRM has it: wrong company size, student, competitor,
   no reply. That goes back to targeting or to the form.

```
Spend $24,000, June to August. Leads in LinkedIn 118, found in the CRM 109 (92%).
A sale takes about 90 days and this was run in December, so every lead is old enough to judge.

              Leads in CRM   Cost/lead   Qualified   Cost/qualified   Opportunities
Benchmark report      82        $146           9           $1,333               1
Product walkthrough   27        $444          14             $857               5

The report's leads cost a third as much and qualify far less often: 9 of 82 against 14 of 27. Chance
alone would almost never do that.

Cost per qualified lead leans the other way, but it could be $700 to $2,900 for the report and $510 to
$1,570 for the walkthrough. Those overlap, so the order is not settled. Settling it takes about eight times
as many qualified leads at this gap. One against five opportunities is too few to read.

Do not move budget to the report because its leads are cheap. Do not move it all to the walkthrough yet.
```

**If the CRM file is not available,** say that lead quality is unknown. "The leads are weak" is then a
hypothesis, and a cheaper cost per lead is not yet good news.

**Sending stages back to LinkedIn** can help it find similar people. Recommend it only when stages are
recorded the same way every time. It sends customer data to a third party, so it is the user's decision,
with whoever looks after privacy.
