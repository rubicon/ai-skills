#!/usr/bin/env python3
"""Recomputes the numbers the ads module tells people to rely on.

Run:  python3 plugins/salience/tests/test_ads_numbers.py
"""
import datetime, math, os, re, unittest

SKILLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills")
ADS = os.path.join(SKILLS, "salience-ads")


def read(*parts):
    with open(os.path.join(ADS, *parts), encoding="utf-8") as fh:
        return fh.read()


def at_most(count, mean):
    """Chance of seeing `count` or fewer when `mean` are expected (Poisson)."""
    return sum(math.exp(-mean) * mean ** i / math.factorial(i) for i in range(count + 1))


def limits(count):
    """The 95% range for a count, the same way the table in SKILL.md is made."""
    def solve(too_low, low, high):
        for _ in range(100):
            middle = (low + high) / 2
            low, high = (middle, high) if too_low(middle) else (low, middle)
        return low
    return (solve(lambda m: 1 - at_most(count - 1, m) < .025, 0, count),
            solve(lambda m: at_most(count, m) > .025, count, 5 * count + 20))


class AdsNumbers(unittest.TestCase):
    def test_lead_ranges_are_exact_95_percent_limits(self):
        table = re.findall(r"^\| (\d+) \| ([\d.]+) to ([\d.]+) \|$", read("SKILL.md"), re.M)
        self.assertEqual(len(table), 6)
        for count, low, high in table:
            with self.subTest(count):
                # At each limit, a result this far out has a 2.5% chance. The table rounds to one decimal.
                count, low, high = int(count), float(low), float(high)
                self.assertGreaterEqual(1 - at_most(count - 1, low + .05), .025)
                self.assertLessEqual(1 - at_most(count - 1, low - .05), .025)
                self.assertLessEqual(at_most(count, high + .05), .025)
                self.assertGreaterEqual(at_most(count, high - .05), .025)

    def test_the_cost_range_in_the_example_follows_from_the_table(self):
        self.assertIn("from about $85 to $625", read("SKILL.md"))
        self.assertAlmostEqual(1000 / 11.7, 85, delta=1)
        self.assertAlmostEqual(1000 / 1.6, 625, delta=1)

    def test_three_times_the_limit_with_no_leads_is_a_one_in_twenty_event(self):
        self.assertAlmostEqual(at_most(0, 3), 1 / 20, delta=.001)

    def test_the_crm_example_adds_up(self):
        text = read("references", "measurement.md")
        rows = re.findall(r"^\w[\w ]+?\s{2,}(\d+)\s+\$(\d+)\s+(\d+)\s+\$([\d,]+)\s+(\d+)$", text, re.M)
        self.assertEqual(len(rows), 2)
        spend = 0
        for leads, per_lead, qualified, per_qualified, _ in rows:
            cost = int(leads) * int(per_lead)
            spend += cost
            self.assertAlmostEqual(cost / int(qualified), int(per_qualified.replace(",", "")), delta=8)
        self.assertAlmostEqual(spend, 24000, delta=60)
        self.assertEqual(sum(int(r[0]) for r in rows), 109)

    def test_the_crm_example_gives_the_ranges_and_does_not_rank_what_overlaps(self):
        text = " ".join(read("references", "measurement.md").split())
        spans = []
        for count, cost in ((9, 82 * 146), (14, 27 * 444)):
            low, high = limits(count)
            spans.append((cost / high, cost / low))
        self.assertLess(spans[0][0], spans[1][1])  # the two ranges overlap
        self.assertIn("$700 to $2,900", text)
        self.assertIn("$510 to $1,570", text)
        for (low, high), (said_low, said_high) in zip(spans, ((700, 2900), (510, 1570))):
            self.assertAlmostEqual(low, said_low, delta=10)
            self.assertAlmostEqual(high, said_high, delta=10)
        self.assertIn("overlap, so the order is not settled", text)
        self.assertNotIn("costs more per qualified lead", text)

    def test_the_share_that_qualifies_is_a_clear_difference(self):
        # 23 of 109 qualified. Chance of a split at least as uneven as 14 of the walkthrough's 27.
        ways = [math.comb(23, k) * math.comb(86, 27 - k) for k in range(24)]
        self.assertLess(sum(w for w in ways if w <= ways[14]) / math.comb(109, 27), .001)
        self.assertIn("9 of 82 against 14 of 27", read("references", "measurement.md"))

    def test_eight_times_the_leads_would_settle_the_order(self):
        self.assertLess(limits(8 * 9)[1], limits(8 * 14)[0])
        self.assertGreater(limits(7 * 9)[1], limits(7 * 14)[0])
        self.assertIn("about eight times as many", " ".join(read("references", "measurement.md").split()))

    def test_the_scaling_example_says_its_two_counts_cannot_be_told_apart(self):
        self.assertGreater(limits(20)[1], limits(24)[0])
        self.assertIn("20 and 24 are too close to call", " ".join(
            read("references", "scaling-and-digest.md").split()))

    def test_the_approval_card_costs_a_31_day_month(self):
        with open(os.path.join(SKILLS, "salience-governance", "references", "approval-matrix.md"),
                  encoding="utf-8") as fh:
            card = fh.read()
        old, new, extra = (int(re.search(rf"^{name}\s+(?:about )?\$([\d,]+)", card, re.M).group(1).replace(",", ""))
                           for name in ("From", "To", "Adds"))
        self.assertEqual(extra, 31 * (new - old))

    def test_the_approval_card_can_answer_its_own_undo_rule(self):
        with open(os.path.join(SKILLS, "salience-governance", "references", "approval-matrix.md"),
                  encoding="utf-8") as fh:
            card = " ".join(fh.read().split("Ready to change - budget")[1].split("```")[0].split())
        budget = int(re.search(r"To \$(\d+) a day", card).group(1))
        start = datetime.datetime.strptime(re.search(r"Starts (\d+ \w+)", card).group(1) + " 2026", "%d %B %Y")
        found = re.search(r"Look again (\d+ \w+), after (\d+) days and about \$([\d,]+)", card)
        self.assertTrue(found, card)
        look = datetime.datetime.strptime(found.group(1) + " 2026", "%d %B %Y")
        days, spend = int(found.group(2)), int(found.group(3).replace(",", ""))
        self.assertEqual(((look - start).days, days * budget), (days, spend))
        fewer, cost, expected = map(int, re.search(
            r"fewer than (\d+) new qualified leads .*? \$(\d+) each, about (\d+) are expected", card).groups())
        self.assertEqual(expected, spend // cost)
        self.assertLess(at_most(fewer - 1, spend / cost), .05)  # seldom trips when nothing is wrong
        self.assertGreater(at_most(fewer - 1, spend / (3 * cost)), .7)  # and mostly does when cost triples

    def test_an_ads_request_does_not_need_onboarding(self):
        with open(os.path.join(SKILLS, "salience", "SKILL.md"), encoding="utf-8") as fh:
            first_run = fh.read().split("## First run")[1].split("---")[0]
        self.assertIn("salience-ads", first_run)

    def test_the_scaling_example_adds_up(self):
        self.assertEqual((6000 / 24, (6000 - 4000) / (24 - 20)), (250, 500))
        self.assertIn("the average is $250 and the extra ones cost $500", read("references", "scaling-and-digest.md"))


if __name__ == "__main__":
    unittest.main()
