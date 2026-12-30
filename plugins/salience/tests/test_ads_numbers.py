#!/usr/bin/env python3
"""Recomputes the numbers the ads module tells people to rely on.

Run:  python3 plugins/salience/tests/test_ads_numbers.py
"""
import math, os, re, unittest

ADS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "salience-ads")


def read(*parts):
    with open(os.path.join(ADS, *parts), encoding="utf-8") as fh:
        return fh.read()


def at_most(count, mean):
    """Chance of seeing `count` or fewer when `mean` are expected (Poisson)."""
    return sum(math.exp(-mean) * mean ** i / math.factorial(i) for i in range(count + 1))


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

    def test_the_scaling_example_adds_up(self):
        self.assertEqual((6000 / 24, (6000 - 4000) / (24 - 20)), (250, 500))
        self.assertIn("the average is $250 and the extra ones cost $500", read("references", "scaling-and-digest.md"))


if __name__ == "__main__":
    unittest.main()
