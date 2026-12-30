#!/usr/bin/env python3
"""Tests for the statistics and salience-score.py. Real files, no mocks.

Run:  python3 plugins/salience/tests/test_salience_score.py

Expected p-values are worked out by hand in the comments or computed from
binomial coefficients, never copied from the code's own output.
"""
import json, math, os, random, re, shlex, shutil, subprocess, sys, tempfile, unittest
from statistics import NormalDist

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(PLUGIN, "scripts")
RUN_ON = os.path.join(PLUGIN, "tests", "run_on.py")
sys.dont_write_bytecode = True
sys.path.insert(0, SCRIPTS)
import salience_stats as stats


class PermutationTest(unittest.TestCase):
    def p(self, a, b, **kw):
        return stats.permutation_test(a, b, **kw)["p"]

    def test_hand_computed_cases(self):
        cases = [
            # 20 ways to split 6 values 3 and 3. Only the observed split and its mirror are this extreme.
            ([1, 2, 3], [4, 5, 6], 2 / 20),
            # 70 splits of 8 values 4 and 4, two of them this extreme.
            ([1, 2, 3, 4], [5, 6, 7, 8], 2 / 70),
            # Ties. The two zeros land together in one group in 4 + 4 of 20 splits.
            ([0, 0, 1], [1, 1, 1], 8 / 20),
            # Unequal sizes. Of the five single values, only 10 is this far from the rest.
            ([10], [1, 2, 3, 4], 1 / 5),
            # Every split has the same difference.
            ([3, 3], [3, 3], 1.0),
            # Both groups sum to 7, so the difference is 0 and every split is at least that far apart.
            ([1, 6], [5, 2], 1.0),
        ]
        for a, b, expected in cases:
            with self.subTest(a=a, b=b):
                self.assertAlmostEqual(self.p(a, b), expected, places=12)

    def test_replies_match_the_hypergeometric_distribution(self):
        # 0/1 data has a closed form: count the tables at least as uneven as this one.
        for hits_a, n_a, hits_b, n_b in ((1, 8, 6, 9), (0, 7, 3, 7), (2, 10, 2, 5)):
            hits, total = hits_a + hits_b, n_a + n_b
            gap = abs(hits_a * n_b - hits_b * n_a)
            extreme = sum(math.comb(hits, k) * math.comb(total - hits, n_a - k)
                          for k in range(max(0, n_a - total + hits), min(hits, n_a) + 1)
                          if abs(k * n_b - (hits - k) * n_a) >= gap)
            a = [1] * hits_a + [0] * (n_a - hits_a)
            b = [1] * hits_b + [0] * (n_b - hits_b)
            self.assertAlmostEqual(self.p(a, b), extreme / math.comb(total, n_a), places=12)

    def test_decimal_values_tie_exactly(self):
        # 0.1 + 0.2 and 0.3 differ in floating point and must still count as a tie.
        self.assertEqual(self.p([0.1, 0.2], [0.3, 0.0]), 1.0)

    def test_order_of_groups_and_values_does_not_matter(self):
        self.assertEqual(self.p([9, 1, 4], [2, 8]), self.p([8, 2], [4, 9, 1]))

    def test_random_draws_agree_with_the_exact_answer_and_repeat(self):
        a, b = [3, 9, 4, 12, 7, 15], [2, 5, 1, 6, 3, 8]
        exact = stats.permutation_test(a, b)
        drawn = stats.permutation_test(a, b, exact_limit=1)
        self.assertEqual((exact["method"], drawn["method"]), ("exact", "random draws"))
        self.assertAlmostEqual(exact["p"], drawn["p"], delta=0.012)
        self.assertEqual(drawn, stats.permutation_test(a, b, exact_limit=1))

    def test_random_draws_never_report_zero(self):
        out = stats.permutation_test(list(range(100, 140)), list(range(40)), draws=999)
        self.assertEqual(out["p"], 1 / 1000)

    def test_false_positives_stay_at_the_stated_rate(self):
        # Both groups come from one skewed distribution, so every hit is false.
        # With 5 and 5 there are 252 splits, so the highest reachable rate is 12/252.
        trials, expected = 24_000, 12 / 252
        rng, hits = random.Random(7), 0
        for _ in range(trials):
            values = [round(rng.lognormvariate(7, 1)) for _ in range(10)]
            hits += self.p(values[:5], values[5:]) <= .05
        self.assertAlmostEqual(hits / trials, expected, delta=4 * math.sqrt(expected * (1 - expected) / trials))


def per_group(d):
    """Posts per group for 80% power at two-sided .05, for a difference of d standard deviations."""
    z = NormalDist().inv_cdf
    return math.ceil(2 * ((z(.975) + z(.8)) / d) ** 2 + z(.975) ** 2 / 4)


def per_group_rates(p, q):
    z, m = NormalDist().inv_cdf, (p + q) / 2
    top = z(.975) * math.sqrt(2 * m * (1 - m)) + z(.8) * math.sqrt(p * (1 - p) + q * (1 - q))
    return math.ceil((top / (p - q)) ** 2)


class Calibration(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(PLUGIN, "config", "calibration.json"), encoding="utf-8") as fh:
            self.surfaces = json.load(fh)["surfaces"]

    def test_the_smallest_group_is_the_first_that_can_reach_the_threshold(self):
        self.assertGreater(2 / math.comb(6, 3), .05)
        self.assertLess(2 / math.comb(8, 4), .05)
        self.assertEqual(self.surfaces["post"]["directional_min"], 4)
        self.assertEqual(self.surfaces["profile"]["directional_min"], 4)

    def test_post_thresholds_are_the_power_calculation(self):
        self.assertEqual(self.surfaces["post"]["supported_min"], per_group(.8))
        self.assertEqual(self.surfaces["post"]["smaller_effect_min"], per_group(.5))

    def test_outreach_thresholds_are_the_power_calculation(self):
        s = self.surfaces["outreach"]
        self.assertAlmostEqual(s["supported_min"], per_group_rates(.10, .20), delta=1)
        self.assertEqual(s["smaller_effect_min"], per_group_rates(.05, .10))
        self.assertAlmostEqual(s["directional_min"], per_group_rates(.10, .33), delta=1)

    def test_profile_counts_can_never_be_supported(self):
        self.assertIsNone(self.surfaces["profile"]["supported_min"])

    def test_the_old_single_floor_is_gone(self):
        with open(os.path.join(PLUGIN, "config", "defaults.yaml"), encoding="utf-8") as fh:
            self.assertNotIn("min_samples_before_concluding", fh.read())


def day(n):
    import datetime
    return str(datetime.date(2026, 1, 1) + datetime.timedelta(days=n))


class ScoreCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.home = tmp.name, os.path.join(tmp.name, "store")
        os.makedirs(self.home)
        self.env = dict(os.environ, SALIENCE_HOME=self.home)
        self.script = os.path.join(SCRIPTS, "salience-score.py")

    def raw(self, *args, script=None, on=None):
        script = [RUN_ON, on, script or self.script] if on else [script or self.script]
        return subprocess.run([sys.executable, "-S", "-E", *script, *map(str, args)],
                              capture_output=True, text=True, env=self.env)

    def score(self, *args, on=None):
        r = self.raw(*args, on=on)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        return json.loads(r.stdout)

    def fails(self, *args, on=None):
        r = self.raw(*args, on=on)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        return r.stderr

    def save(self, name, records):
        with open(os.path.join(self.home, name), "w", encoding="utf-8") as fh:
            json.dump({"schema_version": 1, "records": records}, fh)

    def post(self, n, impressions, start=0, labelled=None, source="paste", **labels):
        reading = None if impressions is None else {
            "observed": day(start + n + 7), "sources": [source], "tier1": None, "tier2": None, "tier3": None,
            "tier4": {"impressions": impressions}}
        labels = {"pillar": "ai", "format": "text", "hook_type": "number", **labels}
        return {"id": f"post-{start + n:03d}", "date": day(start + n), "url": None, **labels,
                "labelled_on": labelled or day(start + n), "claim": None, "goal": None, "note": None,
                "outcomes": {"d7": reading, "d30": None, "other": []}}

    def contents(self):
        out = {}
        for name in os.listdir(self.home):
            with open(os.path.join(self.home, name), encoding="utf-8") as fh:
                out[name] = fh.read()
        return out

    def formats(self, a, b, **kw):
        """Posts on alternating days: format 'long' with values a, 'carousel' with values b."""
        self.save("content-log.json",
                  [self.post(2 * i, v, format="long", **kw) for i, v in enumerate(a)]
                  + [self.post(2 * i + 1, v, format="carousel", **kw) for i, v in enumerate(b)])

    BY_FORMAT = ("--metric", "impressions", "--window", "d7", "--by", "format",
                 "--groups", "long", "carousel", "--from", day(0), "--to", day(364))

    def compare(self):
        return self.score("compare", "posts", *self.BY_FORMAT)


class Bands(ScoreCase):
    def test_too_few_posts_give_no_read_but_still_report_what_happened(self):
        self.formats([900, 950, 990], [100, 110, 120])
        out = self.compare()
        self.assertEqual(out["band"], "no-read")
        self.assertNotIn("p", out)
        self.assertEqual(out["groups"]["long"]["n"], 3)
        self.assertAlmostEqual(out["groups"]["carousel"]["mean"], 110)

    def test_a_clear_gap_on_four_posts_each_is_directional_only(self):
        self.formats([900, 950, 990, 999], [100, 110, 120, 130])
        out = self.compare()
        self.assertAlmostEqual(out["p"], 2 / 70)
        self.assertEqual(out["band"], "directional")

    def test_no_clear_gap_is_unconfirmed(self):
        self.formats([100, 300, 200, 400], [150, 250, 350, 390])
        self.assertEqual(self.compare()["band"], "unconfirmed")

    def test_identical_values_and_empty_groups_give_no_read(self):
        self.formats([0] * 5, [0] * 5)
        self.assertIn("same value", self.compare()["reason"])
        self.formats([5] * 5, [])
        out = self.compare()
        self.assertEqual((out["band"], out["groups"]["carousel"]["n"]), ("no-read", 0))

    def test_the_confidence_line_names_band_statistic_and_sizes(self):
        self.formats([900, 950, 990, 999], [100, 110, 120, 130])
        line = self.compare()["line"]
        for part in ("Confidence: directional", "p = 0.029", "4 and 4", "exploratory"):
            self.assertIn(part, line)

    def test_two_runs_give_the_same_answer(self):
        rng = random.Random(3)
        self.formats([rng.randrange(9000) for _ in range(20)], [rng.randrange(9000) for _ in range(20)])
        self.assertEqual(self.compare(), self.compare())

    def test_scoring_changes_no_file(self):
        self.formats([1, 2, 3, 4], [5, 6, 7, 8])
        before = self.contents()
        self.compare()
        self.assertEqual(self.contents(), before)

    def test_changing_the_calibration_changes_the_band(self):
        self.formats([900, 950, 990, 999], [100, 110, 120, 130])
        for part in ("scripts", "config"):
            shutil.copytree(os.path.join(PLUGIN, part), os.path.join(self.root, "plugin", part))
        path = os.path.join(self.root, "plugin", "config", "calibration.json")
        with open(path) as fh:
            cal = json.load(fh)
        cal["surfaces"]["post"]["directional_min"] = 5
        with open(path, "w") as fh:
            json.dump(cal, fh)
        r = self.raw("compare", "posts", *self.BY_FORMAT,
                     script=os.path.join(self.root, "plugin", "scripts", "salience-score.py"))
        self.assertEqual(json.loads(r.stdout)["band"], "no-read")


class WhatWouldSettleIt(ScoreCase):
    def test_every_result_short_of_supported_says_what_is_needed(self):
        self.formats([900, 950, 990], [100, 110, 120])
        need = self.compare()["to_settle"]
        self.assertEqual((need["per_group_for_any_read"], need["per_group_for_supported"]), (4, 26))
        self.assertEqual(need["short_by"], {"long": 23, "carousel": 23})

    def test_enough_posts_and_no_difference_names_the_next_size(self):
        self.formats([100 + i for i in range(26)], [100 + i for i in range(26)])
        out = self.compare()
        self.assertEqual(out["band"], "unconfirmed")
        self.assertEqual(out["to_settle"]["per_group_for_smaller_difference"], 64)

    def test_enough_results_that_are_all_the_same_are_not_answered_with_more_of_them(self):
        self.formats([0] * 30, [0] * 30)
        out = self.compare()
        self.assertEqual((out["band"], out["to_settle"]["short_by"]), ("no-read", {"long": 0, "carousel": 0}))
        how = out["to_settle"]["how"]
        self.assertIn("More of the same", how)
        self.assertNotRegex(how, r"26 posts in each group|declare")

    def test_too_few_results_that_are_all_the_same_still_need_more(self):
        self.formats([0] * 10, [0] * 10)
        self.assertIn("26 posts in each group", self.compare()["to_settle"]["how"])


class WhatIsLeftOut(ScoreCase):
    def test_missing_outcomes_and_labels_are_counted_not_dropped_silently(self):
        self.save("content-log.json", [self.post(0, None, format="long"), self.post(1, 5, format=None),
                                       self.post(2, 5, format="long"), self.post(3, 5, format="video")])
        self.assertEqual(self.compare()["left_out"],
                         {"no_outcome_in_window": 1, "no_label": 1, "other_groups": 1})

    def test_a_recorded_zero_counts(self):
        self.formats([0, 0, 0, 0], [5, 6, 7, 8])
        self.assertEqual(self.compare()["groups"]["long"], {"n": 4, "mean": 0, "median": 0, "age_days": [7, 7]})

    def test_a_group_is_not_compared_with_itself(self):
        self.assertIn("different", self.fails("compare", "posts", "--metric", "impressions", "--window", "d7",
                                              "--by", "format", "--groups", "long", "long",
                                              "--from", day(0), "--to", day(9)))

    def test_data_sources_are_named(self):
        self.save("content-log.json", [self.post(0, 5, format="long"),
                                       self.post(1, 5, format="carousel", source="linkedin-export")])
        self.assertEqual(self.compare()["data_tiers"], {"T0": 1, "T1": 1})

    def test_an_unconverted_yaml_log_stops_scoring(self):
        self.formats([1] * 4, [2] * 4)
        with open(os.path.join(self.home, "content-log.yaml"), "w") as fh:
            fh.write("- id: post-1\n")
        self.assertIn("content-log.yaml", self.fails("compare", "posts", *self.BY_FORMAT))

    def test_an_empty_store_says_so(self):
        self.assertIn("no posts", self.fails("compare", "posts", *self.BY_FORMAT))


class Ranking(ScoreCase):
    def test_a_ranking_never_carries_confidence(self):
        # On pure noise the top group always looks extreme, because the outcome picked it.
        rng = random.Random(1)
        self.formats([rng.randrange(9999) for _ in range(15)], [rng.randrange(9999) for _ in range(15)])
        out = self.score("rank", "--metric", "impressions", "--window", "d7")
        self.assertEqual(set(out), {"metric", "window", "ranking", "left_out", "note"})
        self.assertEqual(set(out["ranking"][0]), {"rank", "id", "date", "pillar", "format", "hook_type", "value"})
        values = [r["value"] for r in out["ranking"]]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_ties_share_a_rank(self):
        self.formats([5, 5], [9, 1])
        out = self.score("rank", "--metric", "impressions", "--window", "d7")
        self.assertEqual([r["rank"] for r in out["ranking"]], [1, 2, 2, 4])

    def test_groups_cannot_be_chosen_by_result(self):
        self.formats([5, 5], [9, 1])
        r = self.raw("compare", "posts", "--metric", "impressions", "--window", "d7", "--by", "rank",
                     "--groups", "top", "rest", "--from", day(0), "--to", day(9))
        self.assertNotEqual(r.returncode, 0)


class Patterns(ScoreCase):
    """100 posts. Post n gets n comments and no reactions, so post 99 is best and post 0 is worst."""

    def fill(self, hook, count=100, metrics=lambda n: {"reactions": 0, "comments": n}):
        records = []
        for n in range(count):
            post = self.post(n, 1, hook_type=hook(n))
            post["outcomes"]["d7"]["tier4"] = metrics(n)
            records.append(post)
        self.save("content-log.json", records)

    def patterns(self):
        return self.score("patterns", "--window", "d7", "--by", "hook_type")

    def test_counts_are_given_for_the_top_the_bottom_and_every_post(self):
        # "number" is on all ten best posts and on 20 others. "question" is on the ten worst and 60 others.
        self.fill(lambda n: "number" if n >= 90 or n % 4 == 0 and 10 <= n < 90 else "question")
        out = self.patterns()
        self.assertEqual((out["posts"], out["top"]["n"], out["bottom"]["n"]), (100, 10, 10))
        rows = {r["value"]: r for r in out["labels"]}
        self.assertEqual(rows["number"], {"value": "number", "top": 10, "bottom": 0, "all": 30, "pattern": True})
        self.assertEqual(rows["question"], {"value": "question", "top": 0, "bottom": 10, "all": 70, "pattern": False})

    def test_a_label_as_common_everywhere_is_not_a_pattern(self):
        self.fill(lambda n: "number")
        self.assertFalse(self.patterns()["labels"][0]["pattern"])

    def test_a_label_common_at_both_ends_is_not_a_pattern(self):
        self.fill(lambda n: "story" if n >= 95 or n < 5 else "number")
        self.assertFalse({r["value"]: r for r in self.patterns()["labels"]}["story"]["pattern"])

    def test_two_top_posts_are_not_a_pattern(self):
        self.fill(lambda n: "story" if n >= 98 else "number")
        self.assertFalse({r["value"]: r for r in self.patterns()["labels"]}["story"]["pattern"])

    def test_a_comment_counts_three_times_a_reaction(self):
        # Reactions alone would put post 0 first. Three times the comments puts post 99 first.
        self.fill(lambda n: "number" if n == 99 else "story",
                  metrics=lambda n: {"reactions": 200 - 2 * n, "comments": n})
        rows = {r["value"]: r for r in self.patterns()["labels"]}
        self.assertEqual((rows["number"]["top"], rows["number"]["bottom"]), (1, 0))

    def test_fewer_than_a_hundred_posts_give_no_pattern_and_say_how_many_are_needed(self):
        self.fill(lambda n: "number", count=99)
        out = self.patterns()
        self.assertNotIn("labels", out)
        self.assertEqual((out["posts"], out["needed"]), (99, 100))

    def test_posts_without_both_numbers_or_a_label_are_left_out_and_counted(self):
        self.fill(lambda n: None if n == 0 else "number", count=102,
                  metrics=lambda n: {"comments": n} if n == 1 else {"reactions": 0, "comments": n})
        out = self.patterns()
        self.assertEqual((out["posts"], out["left_out"]), (100, {"no_reactions_or_comments": 1, "no_label": 1}))

    def test_ties_at_the_cut_are_all_kept(self):
        self.fill(lambda n: "number", metrics=lambda n: {"reactions": 0, "comments": max(0, n - 40)})
        self.assertEqual(self.patterns()["bottom"], {"n": 41, "scores": [0, 0]})

    def test_a_pattern_never_carries_confidence(self):
        self.fill(lambda n: "number")
        out = self.patterns()
        self.assertFalse({"band", "p", "line"} & set(out))
        self.assertIn("declare", out["note"])


class DeclaredTests(ScoreCase):
    def declare(self, *extra, to=day(60)):
        return ("declare", "long-beats-carousel", "--hypothesis", "Long posts reach further",
                "posts", "--metric", "impressions", "--window", "d7", "--by", "format",
                "--groups", "long", "carousel", "--from", day(0), "--to", to, *extra)

    def settled(self):
        return self.score("score", "long-beats-carousel", on=day(90))

    def test_the_caller_cannot_back_date_a_declaration_or_skip_the_wait(self):
        self.formats([900 + i for i in range(26)], [100 + i for i in range(26)])
        command = self.declare()
        self.fails(*command[:4], "--today", day(0), *command[4:])
        self.assertFalse(os.path.exists(os.path.join(self.home, "experiments.json")))
        self.score(*command, on=day(70))
        self.assertIn("--today", self.fails("score", "long-beats-carousel", "--today", day(90)))
        out = self.settled()
        self.assertEqual((out["band"], out["kind"]), ("directional", "exploratory"))

    def test_a_declared_test_on_later_posts_can_be_supported(self):
        self.score(*self.declare(), on=day(0))
        self.formats([900 + i for i in range(26)], [100 + i for i in range(26)])
        out = self.settled()
        self.assertEqual((out["band"], out["kind"]), ("supported", "declared"))
        self.assertNotIn("to_settle", out)

    def test_the_same_posts_undeclared_cannot(self):
        self.formats([900 + i for i in range(26)], [100 + i for i in range(26)])
        out = self.compare()
        self.assertEqual((out["band"], out["kind"]), ("directional", "exploratory"))
        self.assertIn("declare", out["to_settle"]["how"])

    def test_no_result_before_every_outcome_is_due(self):
        self.score(*self.declare(), on=day(0))
        self.formats([900] * 5, [100] * 5)
        out = self.score("score", "long-beats-carousel", on=day(65))
        self.assertEqual((out["band"], out["ready_on"]), ("not-yet", day(71)))
        self.assertNotIn("groups", out)

    def test_posts_published_before_the_declaration_make_it_exploratory(self):
        self.score(*self.declare(), on=day(10))
        self.formats([900 + i for i in range(26)], [100 + i for i in range(26)])
        out = self.settled()
        self.assertEqual((out["band"], out["kind"]), ("directional", "exploratory"))
        self.assertIn("before", out["exploratory_because"][0])

    def test_labels_added_after_the_numbers_make_it_exploratory(self):
        self.score(*self.declare(), on=day(0))
        self.formats([900 + i for i in range(26)], [100 + i for i in range(26)], labelled=day(80))
        out = self.settled()
        self.assertEqual(out["kind"], "exploratory")
        self.assertIn("label", out["exploratory_because"][0])

    def test_a_declaration_cannot_be_changed(self):
        self.score(*self.declare(), on=day(0))
        self.assertIn("exists", self.fails(*self.declare(to=day(90))))

    def test_periods_are_compared_by_date(self):
        self.save("content-log.json", [self.post(i, 100 + i) for i in range(5)]
                  + [self.post(i, 900 + i, start=30) for i in range(5)])
        out = self.score("compare", "periods", "--metric", "impressions", "--window", "d7",
                         "--first", day(0), day(20), "--second", day(30), day(50))
        self.assertEqual({k: g["n"] for k, g in out["groups"].items()}, {"first": 5, "second": 5})
        self.assertAlmostEqual(out["p"], 2 / 252)

    def test_overlapping_periods_are_refused(self):
        self.assertIn("overlap", self.fails("compare", "periods", "--metric", "impressions", "--window", "d7",
                                            "--first", day(0), day(20), "--second", day(20), day(50)))


class ExperimentMeasurements(ScoreCase):
    def experiment(self, a, b, metric="reply", start=1):
        obs = [{"date": day(start + i), "group": g, "metric": metric, "value": v}
               for g, values in (("A", a), ("B", b)) for i, v in enumerate(values)]
        self.save("experiments.json", [{
            "id": "exp-1", "hypothesis": "H", "changed": None, "started": day(0), "window_days": None,
            "baseline": {}, "result": {}, "conclusion": None, "note": None, "observations": obs}])

    def compare(self, surface="outreach", metric="reply"):
        return self.score("compare", "experiment", "exp-1", "--surface", surface, "--metric", metric,
                          "--groups", "A", "B")

    def test_forty_nine_messages_are_too_few_to_read(self):
        self.experiment([1] * 30 + [0] * 19, [0] * 49)
        self.assertEqual(self.compare()["band"], "no-read")

    def test_fifty_are_directional(self):
        self.experiment([1] * 20 + [0] * 30, [1] * 4 + [0] * 46)
        out = self.compare()
        self.assertEqual((out["band"], out["to_settle"]["per_group_for_supported"]), ("directional", 200))

    def test_replies_must_be_yes_or_no(self):
        self.experiment([2] * 50, [0] * 50)
        self.assertIn("0 or 1", self.fails("compare", "experiment", "exp-1", "--surface", "outreach",
                                           "--metric", "reply", "--groups", "A", "B"))

    def test_weekly_profile_counts_stop_at_directional(self):
        self.experiment(list(range(100, 130)), list(range(30)), metric="views")
        out = self.compare("profile", "views")
        self.assertEqual(out["band"], "directional")
        self.assertIsNone(out["to_settle"]["per_group_for_supported"])
        self.assertIn("week", out["to_settle"]["how"])

    def test_a_declared_outreach_test_can_be_supported(self):
        self.score("declare", "exp-2", "--hypothesis", "H", "experiment",
                   "--surface", "outreach", "--metric", "reply", "--groups", "A", "B", "--to", day(300), on=day(0))
        log = os.path.join(SCRIPTS, "salience-log.py")
        r = subprocess.run([sys.executable, log, "experiment", "observe", "exp-2", "--date", day(1),
                            "--group", "A", "--metric", "reply", "--value", "1"], capture_output=True, env=self.env)
        self.assertEqual(r.returncode, 0, r.stderr)
        with open(os.path.join(self.home, "experiments.json")) as fh:
            doc = json.load(fh)
        doc["records"][0]["observations"] = [
            {"date": day(1), "group": g, "metric": "reply", "value": v}
            for g, hits in (("A", 60), ("B", 20)) for v in [1] * hits + [0] * (200 - hits)]
        self.save("experiments.json", doc["records"])
        self.assertEqual(self.score("score", "exp-2", on=day(301))["band"], "supported")


class Scorecard(unittest.TestCase):
    """The profile scorecard is added up by hand, so its totals are checked here."""

    def setUp(self):
        with open(os.path.join(PLUGIN, "skills", "salience-profile", "references", "scorecard.md"),
                  encoding="utf-8") as fh:
            self.text = fh.read()
        weights = re.findall(r"^\| [A-Z][\w ]+ \| ×(\d) \| ×(\d) \| ×(\d) \|$", self.text, re.M)
        self.assertEqual(len(weights), 9)
        self.most = [10 * sum(map(int, column)) for column in zip(*weights)]

    def test_the_stated_maximums_follow_from_the_weights(self):
        stated = re.search(r"out of (\d+) for an executive search, (\d+) for consulting and (\d+) for authority",
                           " ".join(self.text.split()))
        self.assertEqual([int(n) for n in stated.groups()], self.most)

    def test_the_examples_use_the_right_maximum(self):
        text = " ".join(self.text.split())
        search, consulting, _ = self.most
        self.assertRegex(text, rf"executive search \d+/{search}\b")
        self.assertRegex(text, rf"\d+/{consulting} weighted for consulting")

    def test_the_diverging_example_does_diverge(self):
        raw, weighted, most = map(int, re.search(r"(\d+)/90 raw but (\d+)/(\d+) weighted",
                                                 " ".join(self.text.split())).groups())
        self.assertGreater(raw / 90 - weighted / most, .1)


class Documentation(ScoreCase):
    def test_the_documented_commands_run_as_written(self):
        guide = os.path.join(PLUGIN, "skills", "salience-analytics", "references", "confidence.md")
        with open(guide, encoding="utf-8") as fh:
            lines = fh.read().replace("\\\n", " ").splitlines()
        self.formats([1, 2, 3, 4], [5, 6, 7, 8])
        commands = [shlex.split(line)[1:] for line in lines if line.startswith("SCORE ")]
        self.assertEqual([c[0] for c in commands], ["rank", "compare", "compare", "declare", "score", "declare", "patterns"])
        for command in commands:
            with self.subTest(command=command):
                self.score(*command)


if __name__ == "__main__":
    unittest.main()
