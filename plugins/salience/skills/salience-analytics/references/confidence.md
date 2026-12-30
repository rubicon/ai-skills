# Confidence

How sure a comparison can be is worked out by `scripts/salience-score.py` from the recorded numbers.
Salience writes the words around it and cannot change it. `SCORE` below stands for
`"${CLAUDE_PLUGIN_ROOT}/scripts/salience-score.py"`.

## The three questions, and the command for each

| Question | Command | Confidence |
|---|---|---|
| Which posts did best? | `SCORE rank` | None, ever |
| Did long posts beat carousels? Was June better than May? | `SCORE compare` | At most `directional` |
| Is it really true that long posts do better for me? | `SCORE declare`, then `SCORE score` later | Up to `supported` |

```bash
SCORE rank --metric impressions --window d7
SCORE compare posts --metric impressions --window d7 --by format --groups long-post carousel \
    --from 2026-03-01 --to 2026-06-30
SCORE compare periods --metric comments --window d7 \
    --first 2026-05-01 2026-05-31 --second 2026-06-01 2026-06-30
SCORE declare long-posts-reach --hypothesis "Long posts get more impressions than carousels" \
    posts --metric impressions --window d7 --by format --groups long-post carousel \
    --from 2026-07-01 --to 2026-12-31
SCORE score long-posts-reach
SCORE declare angle-test --hypothesis "Opening on the outcome gets more replies" \
    experiment --surface outreach --metric reply --groups outcome proof --to 2026-12-31
```

**A ranking has no confidence.** The top five were picked because they did best, so of course they
look different from the rest. That is true of pure noise. List them and stop there. If something they
share looks like a reason, declare it and test it on posts not yet published.

**Declare before looking.** A comparison thought of after seeing the numbers fits those numbers.
`declare` fixes the groups, the metric and the dates first, and cannot be edited. The script
takes today's date from the computer, so a declaration cannot be back-dated and the wait cannot be skipped. Do not run
`compare` on a declared question while it is running. `score` gives no result until the last outcome
is due. If the user declares many questions at once, say that about one in twenty will look true by
luck.

## Patterns in the user's best and worst posts

```bash
SCORE patterns --window d30 --by hook_type
```

This scores each post as reactions plus three times comments, then counts each label in the best tenth,
the worst tenth, and every post. Run it for `hook_type`, `format` and `pillar`.

- **Always give all three counts.** "8 of your 10 best posts open on a number" means nothing if 80 of all
  100 do. A label is marked `pattern` only when it is on at least three of the best posts, more common there
  than overall, and no more common than usual among the worst.
- **Look at the worst tenth as well.** What fails is as useful as what works, and it is easier to forget.
- **A pattern is an idea to test.** The posts were picked by their result, so there is no band and no
  confidence line. Use it to shape a draft, and `declare` it to find out whether it holds.
- **Under 100 posts there is no pattern.** The best tenth of 12 posts is one post. The script says how many
  it has. Use `rank` to see what did well, and do not describe a trait they share as a pattern.
- **Posts need both numbers.** LinkedIn's Excel export gives one engagement total, so those posts are left
  out until reactions and comments are pasted.

The weight of three is a judgment: a comment takes more effort than a reaction. The 100 and the three are
judgments too. All of them are in `config/calibration.json`.

## Bands, and the words each one allows

| Band | It means | Write | Never write |
|---|---|---|---|
| `no-read` | Too few results, or all the same | What happened, as counts. "I cannot tell yet" | Better, worse, works, seems to |
| `unconfirmed` | No clear difference | "No clear difference so far" | "They are the same", or a lean either way |
| `directional` | A difference that may not last | "In these posts, long ones did better. Worth testing" | "Long posts work", "post more of these", will, proves |
| `supported` | A question asked in advance, enough results, and a clear difference | "Long posts did better, and it held up on a test set in advance" | Caused, because, always |
| `not-yet` | A declared test still running | The date it will be ready | Any early reading |

1. **Copy the `line` field word for word** next to every scored finding.
2. **The band holds for the whole answer.** A `directional` finding cannot turn into a firm
   recommendation two paragraphs later. Keep, stop and try items carry the band of what they rest on.
3. **Say what would settle it.** Whenever the band is not `supported`, give the `to_settle` answer in
   plain words: how many more, in which group. "Not enough data" alone leaves the user stuck.
   When there are already enough and every result is the same, such as no replies to either version, more
   will not help. Say that, and suggest a bigger change.
4. **Report what was left out.** `left_out` counts posts with no outcome or no label. When it is large
   beside the groups, say so first.
5. **Say how the numbers were got** when some were typed in (`T0`) and some exported (`T1`).
6. **It is never a cause.** The test says a difference is unlikely to be luck. It does not say why.
   "p = 0.03" is not a 97% chance that the idea is right.

## What the script does

It takes the difference between the two group averages, then deals the same results into two groups of
the same sizes in every possible way, and counts how often the gap is at least as big. That share is
`p`. No bell curve is assumed, which matters because post reach is lopsided. When there are more than
200,000 ways, it draws 19,999 at random from a fixed seed, so the answer repeats, and uses
(hits + 1) / (draws + 1), so `p` is never zero
([Phipson and Smyth, 2010](https://arxiv.org/abs/1603.05766)).

It assumes the results are separate from each other. Posts close together, or a week when the user was
in the news, break that. Name such things when you know of them. When `age_days` differs a lot between
the groups, one had longer to collect views, so say that too.

## Where the group sizes come from

They are in `config/calibration.json`, per surface, and the tests recompute them. Below the first
number there is no reading. From the second, a declared test can be `supported`.

| Surface | Any read | `supported` | Why |
|---|---|---|---|
| Posts | 4 each | 26 each | With 3 and 3 there are only 20 ways to deal the results, so `p` cannot go below 0.10. With 4 and 4 it can reach 0.029. 26 each gives an 80% chance of finding a gap of 0.8 standard deviations, which is conventionally called large. A medium gap (0.5) takes 64 |
| Outreach messages | 50 each | 200 each | A reply is yes or no, so each message says little. 200 each gives an 80% chance of telling a 10% reply rate from 20%. 50 each only finds something like 10% against 33% |
| Profile, by week | 4 each | Never | A week's views depend on the week before and nothing is held constant, so this stops at `directional` |

The 80% figures use the standard two-group sample-size formulas at the usual 0.05 level. The choice of
80%, 0.05 and "large" are conventions, not facts about LinkedIn. The outreach numbers match the 50 and
200 in the testing guide this check was modelled on, which gives no source. The calculation is the
reason they are used.

Most people publishing once a week will not reach 26 of each kind in a year. That is the honest state
of the evidence, and it is why observations are always given and firm conclusions are rare.

## Give slow outcomes time

Some results cannot be judged early however many numbers there are. Do not judge a profile rewrite made
for an executive search by a month of views. Its result is conversations with search firms, and those
arrive at the pace of searches. Say what outcome would count, and when it is fair to look.
