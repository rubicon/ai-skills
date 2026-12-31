#!/usr/bin/env python3
"""Tests for the analytics store and salience-log.py. Real files, no mocks.

Run:  python3 plugins/salience/tests/test_salience_log.py

Every script runs as `python3 -S -E`, so a dependency on an installed package
fails here. All records are invented.
"""
import json, os, shlex, stat, subprocess, sys, tempfile, unittest, zipfile
from xml.sax.saxutils import escape

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts")
LOG = os.path.join(SCRIPTS, "salience-log.py")
RUN_ON = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_on.py")
STORE_SH = os.path.join(SCRIPTS, "salience-store.sh")
STUB = "# Salience content-log.yaml\n# Private. Never commit this file.\n"


class StoreCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.home = os.path.join(tmp.name, "store")
        self.env = dict(os.environ, SALIENCE_HOME=self.home)

    def path(self, name):
        return os.path.join(self.home, name)

    def raw(self, *args, on=None):
        script = [RUN_ON, on, LOG] if on else [LOG]
        return subprocess.run([sys.executable, "-S", "-E", *script, *args],
                              capture_output=True, text=True, env=self.env)

    def log(self, *args, on=None):
        r = self.raw(*args, on=on)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        return json.loads(r.stdout)

    def fails(self, *args, on=None):
        r = self.raw(*args, on=on)
        self.assertNotEqual(r.returncode, 0, r.stdout)
        self.assertNotIn("Traceback", r.stderr)
        return r.stderr

    def store(self, *args, **kw):
        return subprocess.run(["bash", STORE_SH, *args], capture_output=True, text=True,
                              env=self.env, **kw)

    def read(self, name="content-log.json"):
        with open(self.path(name), encoding="utf-8") as fh:
            return json.load(fh)

    def write(self, name, text):
        os.makedirs(self.home, exist_ok=True)
        with open(self.path(name), "w", encoding="utf-8") as fh:
            fh.write(text)

    def posts(self):
        return self.read()["records"]


class Recording(StoreCase):
    def test_publishing_a_post_writes_a_record(self):
        out = self.log("add", "--date", "2026-03-02", "--pillar", "measurement",
                       "--format", "long-post", "--hook", "specific-number",
                       "--claim", "fact-001", "--goal", "search partners", "--note", "first",
                       "--url", "https://www.linkedin.com/feed/update/urn:li:activity:700/")
        self.assertEqual(out["id"], "post-2026-03-02")
        rec = self.posts()[0]
        self.assertEqual(rec["pillar"], "measurement")
        self.assertEqual(rec["hook_type"], "specific-number")
        self.assertEqual(rec["outcomes"], {"d7": None, "d30": None, "other": []})
        self.assertEqual(self.read()["schema_version"], 1)

    def test_two_posts_on_one_day_get_distinct_ids(self):
        self.log("add", "--date", "2026-03-02")
        self.assertEqual(self.log("add", "--date", "2026-03-02")["id"], "post-2026-03-02-2")

    def test_the_same_post_url_is_not_recorded_twice(self):
        self.log("add", "--date", "2026-03-02", "--url", "https://www.linkedin.com/posts/x-activity-700-ab")
        err = self.fails("add", "--date", "2026-03-02", "--url",
                         "https://www.linkedin.com/feed/update/urn:li:activity:700/?utm=1")
        self.assertIn("post-2026-03-02", err)

    def test_unicode_quotes_and_newlines_survive(self):
        text = 'Said "no".\nThen: café — 数字 {a: 1}'
        self.log("add", "--date", "2026-03-02", "--note", text)
        self.assertEqual(self.posts()[0]["note"], text)

    def test_store_file_is_private(self):
        self.log("add", "--date", "2026-03-02")
        self.assertEqual(stat.S_IMODE(os.stat(self.path("content-log.json")).st_mode), 0o600)

    def test_a_bad_date_is_refused(self):
        self.assertIn("date", self.fails("add", "--date", "2026-02-30"))

    def test_remove_deletes_the_record(self):
        self.log("add", "--date", "2026-03-02")
        self.log("remove", "post-2026-03-02")
        self.assertEqual(self.posts(), [])
        self.assertIn("no record", self.fails("remove", "post-2026-03-02"))

    def test_labels_can_be_added_later_and_carry_their_date(self):
        self.log("add", "--date", "2026-03-02")
        self.assertIsNone(self.posts()[0]["labelled_on"])
        self.log("label", "post-2026-03-02", "--pillar", "measurement", on="2026-03-20")
        rec = self.posts()[0]
        self.assertEqual((rec["pillar"], rec["labelled_on"]), ("measurement", "2026-03-20"))

    def test_labels_given_at_recording_are_dated_that_day(self):
        self.log("add", "--date", "2026-03-02", "--pillar", "ai", on="2026-03-03")
        self.assertEqual(self.posts()[0]["labelled_on"], "2026-03-03")

    def test_the_caller_cannot_choose_todays_date(self):
        self.log("add", "--date", "2026-03-02")
        for command in (["add", "--date", "2026-03-02"], ["label", "post-2026-03-02", "--pillar", "ai"], ["due"]):
            with self.subTest(command[0]):
                self.assertIn("--today", self.fails(*command, "--today", "2026-03-01"))

    def test_a_date_that_has_not_happened_is_refused(self):
        self.assertIn("future", self.fails("add", "--date", "2026-03-03", on="2026-03-02"))
        self.log("add", "--date", "2026-03-02", on="2026-03-02")
        self.assertIn("future", self.fails("outcome", "post-2026-03-02", "--observed", "2027-03-09",
                                           "--comments", "1", on="2026-03-09"))
        self.log("experiment", "add", "--id", "e", "--hypothesis", "H", "--started", "2026-03-01", on="2026-03-09")
        self.assertIn("future", self.fails("experiment", "observe", "e", "--date", "2026-03-10", "--group", "A",
                                           "--metric", "reply", "--value", "1", on="2026-03-09"))


class Outcomes(StoreCase):
    def setUp(self):
        super().setUp()
        self.log("add", "--date", "2026-03-02")
        self.id = "post-2026-03-02"

    def outcome(self, observed, *args):
        return self.log("outcome", self.id, "--observed", observed, *args)

    def test_reading_is_filed_by_its_age(self):
        cases = [("2026-03-06", "other"), ("2026-03-07", "d7"), ("2026-03-12", "d7"),
                 ("2026-03-13", "other"), ("2026-03-27", "other"), ("2026-03-28", "d30"),
                 ("2026-04-08", "d30"), ("2026-04-09", "other")]
        for observed, window in cases:
            with self.subTest(observed=observed):
                self.assertEqual(self.outcome(observed, "--impressions", "10", "--replace")["window"], window)

    def test_seven_and_thirty_day_outcomes_stay_separate(self):
        self.outcome("2026-03-09", "--impressions", "4200", "--reactions", "61")
        self.outcome("2026-04-01", "--impressions", "5100")
        out = self.posts()[0]["outcomes"]
        self.assertEqual(out["d7"]["tier4"], {"impressions": 4200, "reactions": 61})
        self.assertEqual(out["d30"]["tier4"], {"impressions": 5100})

    def test_zero_none_and_missing_are_three_different_things(self):
        self.outcome("2026-03-09", "--comments", "0", "--none", "1", "--tier2", "A peer CMO wrote back")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual(d7["tier4"]["comments"], 0)
        self.assertNotIn("impressions", d7["tier4"])
        self.assertEqual(d7["tier1"], [])
        self.assertEqual(d7["tier2"], ["A peer CMO wrote back"])
        self.assertIsNone(d7["tier3"])

    def test_source_is_recorded(self):
        self.outcome("2026-03-09", "--impressions", "5", "--source", "paste")
        self.assertEqual(self.posts()[0]["outcomes"]["d7"]["sources"], ["paste"])

    def test_a_second_report_adds_to_the_window(self):
        self.outcome("2026-03-09", "--impressions", "4200", "--source", "paste")
        self.outcome("2026-03-10", "--tier1", "An intro to a live search", "--source", "reported")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual(d7["tier4"], {"impressions": 4200})
        self.assertEqual(d7["tier1"], ["An intro to a live search"])
        self.assertEqual(d7["sources"], ["paste", "reported"])

    def test_a_number_is_not_overwritten_silently(self):
        self.outcome("2026-03-09", "--impressions", "4200")
        before = self.posts()
        err = self.fails("outcome", self.id, "--observed", "2026-03-09", "--impressions", "42")
        self.assertIn("4200", err)
        self.assertEqual(self.posts(), before)
        self.outcome("2026-03-09", "--impressions", "42", "--replace")
        self.assertEqual(self.posts()[0]["outcomes"]["d7"]["tier4"]["impressions"], 42)

    def test_growth_inside_a_window_keeps_the_first_reading_and_the_rest_of_the_report(self):
        self.outcome("2026-03-08", "--impressions", "100")
        out = self.outcome("2026-03-11", "--impressions", "140", "--tier1", "An interview")
        self.assertEqual(out["kept"], {"impressions": "2026-03-08"})
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual((d7["observed"], d7["tier4"], d7["tier1"]),
                         ("2026-03-08", {"impressions": 100}, ["An interview"]))

    def test_a_number_added_on_a_later_day_keeps_its_own_day(self):
        self.outcome("2026-03-08", "--impressions", "100")
        self.outcome("2026-03-11", "--comments", "9")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual((d7["observed"], d7["tier4"]), ("2026-03-08", {"impressions": 100, "comments": 9}))
        self.assertEqual(d7["observed_on"], {"comments": "2026-03-11"})

    def test_a_conflict_is_judged_by_the_day_of_the_number_itself(self):
        self.outcome("2026-03-08", "--impressions", "100")
        self.outcome("2026-03-11", "--comments", "9")
        self.assertIn("comments is 9", self.fails("outcome", self.id, "--observed", "2026-03-11", "--comments", "4"))
        self.assertEqual(self.outcome("2026-03-08", "--comments", "4")["kept"], {"comments": "2026-03-11"})

    def test_a_number_seen_again_unchanged_keeps_its_first_day(self):
        self.outcome("2026-03-08", "--impressions", "100")
        self.outcome("2026-03-11", "--impressions", "100")
        self.assertNotIn("observed_on", self.posts()[0]["outcomes"]["d7"])

    def test_replacing_one_number_moves_only_its_own_day(self):
        self.outcome("2026-03-08", "--impressions", "100", "--comments", "9")
        self.outcome("2026-03-11", "--comments", "12", "--replace")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual((d7["observed"], d7["observed_on"]), ("2026-03-08", {"comments": "2026-03-11"}))

    def test_replacing_every_number_moves_the_whole_outcome(self):
        self.outcome("2026-03-08", "--impressions", "100", "--comments", "9")
        self.outcome("2026-03-11", "--impressions", "140", "--comments", "12", "--replace")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual(d7["observed"], "2026-03-11")
        self.assertNotIn("observed_on", d7)

    def test_a_correction_for_the_first_day_clears_the_later_one(self):
        self.outcome("2026-03-08", "--impressions", "100")
        self.outcome("2026-03-11", "--comments", "9")
        self.outcome("2026-03-08", "--comments", "7", "--replace")
        self.assertNotIn("observed_on", self.posts()[0]["outcomes"]["d7"])

    def test_none_does_not_erase_a_recorded_outcome(self):
        self.outcome("2026-03-09", "--tier1", "An interview")
        self.assertIn("tier 1", self.fails("outcome", self.id, "--observed", "2026-03-10", "--none", "1"))

    def test_replace_corrects_an_outcome_written_as_text(self):
        self.outcome("2026-03-09", "--tier1", "An interview", "--tier2", "A call")
        self.outcome("2026-03-09", "--none", "1", "--replace")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual((d7["tier1"], d7["tier2"]), ([], ["A call"]))

    def test_late_outcomes_are_kept(self):
        self.outcome("2026-06-20", "--tier1", "Advisory approach")
        self.assertEqual(self.posts()[0]["outcomes"]["other"][0]["observed"], "2026-06-20")

    def test_refusals(self):
        self.assertIn("nothing to record", self.fails("outcome", self.id, "--observed", "2026-03-09"))
        self.assertIn("before", self.fails("outcome", self.id, "--observed", "2026-03-01", "--comments", "1"))
        self.assertIn("negative", self.fails("outcome", self.id, "--observed", "2026-03-09", "--comments", "-1"))
        self.assertIn("no record", self.fails("outcome", "post-x", "--observed", "2026-03-09", "--comments", "1"))


class FollowUps(StoreCase):
    def test_due_lists_open_windows_and_counts_missed_ones(self):
        self.log("add", "--date", "2026-03-02")
        self.assertEqual(self.log("due", on="2026-03-05")["due"], [])
        self.assertEqual(self.log("due", on="2026-03-09")["due"],
                         [{"id": "post-2026-03-02", "window": "d7", "closes": "2026-03-12"}])
        self.assertEqual(self.log("due", on="2026-03-13"), {"due": [], "missed": 1})

    def test_old_posts_do_not_make_the_answer_longer(self):
        self.log("import", self.old_posts(60), "--as-of", "2026-05-31")
        self.assertEqual(self.log("due", on="2026-06-30"), {"due": [], "missed": 120})

    def old_posts(self, count):
        path = os.path.join(self.root, "posts.csv")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("Post link,Created date,Impressions\n")
            fh.writelines(f"{URL}{n},2026-01-05,{n}\n" for n in range(count))
        return path

    def test_a_recorded_window_is_not_due(self):
        self.log("add", "--date", "2026-03-02")
        self.log("outcome", "post-2026-03-02", "--observed", "2026-03-08", "--impressions", "9")
        self.assertEqual(self.log("due", on="2026-03-09"), {"due": [], "missed": 0})

    def test_due_writes_nothing(self):
        self.log("due", on="2026-03-09")
        self.assertFalse(os.path.exists(self.home))


def xlsx(path, sheets):
    """Write a small workbook with shared strings, as spreadsheet tools do."""
    strings, index = [], {}

    def cell(ref, value):
        if isinstance(value, (int, float)):
            return f'<c r="{ref}"><v>{value}</v></c>'
        if value not in index:
            index[value] = len(strings)
            strings.append(value)
        return f'<c r="{ref}" t="s"><v>{index[value]}</v></c>'

    main = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(path, "w") as z:
        names, rels = "", ""
        for i, (name, rows) in enumerate(sheets.items(), 1):
            body = ""
            for r, row in enumerate(rows, 1):
                cells = "".join(cell(f"{chr(65 + c)}{r}", v) for c, v in enumerate(row) if v is not None)
                body += f'<row r="{r}">{cells}</row>'
            z.writestr(f"xl/worksheets/sheet{i}.xml", f"<worksheet {main}><sheetData>{body}</sheetData></worksheet>")
            names += f'<sheet name="{escape(name)}" sheetId="{i}" r:id="rId{i}"/>'
            rels += f'<Relationship Id="rId{i}" Target="worksheets/sheet{i}.xml"/>'
        z.writestr("xl/workbook.xml", f'<workbook {main} xmlns:r="{rel}"><sheets>{names}</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + rels + "</Relationships>")
        z.writestr("xl/sharedStrings.xml", f"<sst {main}>"
                   + "".join(f"<si><t>{escape(s)}</t></si>" for s in strings) + "</sst>")


URL = "https://www.linkedin.com/feed/update/urn:li:activity:"


class Import(StoreCase):
    def workbook(self, name="Content_2026-03-01_2026-03-31_MorganReyes.xlsx", date="3/2/2026"):
        path = os.path.join(self.root, name)
        xlsx(path, {
            "ENGAGEMENT": [["Date", "Impressions", "Engagements"], ["3/2/2026", 50, 2]],
            "TOP POSTS": [
                ["Maximum of 50 posts available to include in this list"], [],
                ["Post URL", "Post publish date", "Engagements", None,
                 "Post URL", "Post publish date", "Impressions"],
                [URL + "701", date, 88, None, URL + "702", "3/24/2026", 9100],
                [URL + "702", "3/24/2026", 12, None, URL + "701", date, 4100],
                [URL + "703", "2/10/2026", 5, None, URL + "703", "2/10/2026", 300]]})
        return path

    def test_one_step_import_records_every_post(self):
        out = self.log("import", self.workbook())
        self.assertEqual((out["created"], out["updated"]), (2, 0))
        first, second = self.posts()
        self.assertEqual(first["date"], "2026-03-02")
        d30 = first["outcomes"]["d30"]
        self.assertEqual(d30["tier4"], {"engagements": 88, "impressions": 4100})
        self.assertEqual((d30["observed"], d30["sources"]), ("2026-03-31", ["linkedin-export"]))
        self.assertEqual(second["outcomes"]["d7"]["tier4"]["impressions"], 9100)

    def test_a_post_older_than_the_export_range_is_skipped_as_partial(self):
        out = self.log("import", self.workbook())
        self.assertEqual(len(out["skipped"]), 1)
        self.assertIn("703", out["skipped"][0]["url"])
        self.assertIn("partial", out["skipped"][0]["reason"])

    def test_importing_twice_changes_nothing(self):
        path = self.workbook()
        self.log("import", path)
        before = self.read()
        again = self.log("import", path)
        self.assertEqual((again["created"], again["updated"], again["conflicts"]), (0, 0, []))
        self.assertEqual(self.read(), before)

    def test_import_matches_a_post_already_recorded(self):
        self.log("add", "--date", "2026-03-02", "--pillar", "measurement",
                 "--url", "https://www.linkedin.com/posts/morganreyes_x-activity-701-Ab1c")
        out = self.log("import", self.workbook())
        self.assertEqual((out["created"], out["updated"]), (1, 1))
        rec = self.posts()[0]
        self.assertEqual((rec["pillar"], rec["outcomes"]["d30"]["tier4"]["impressions"]), ("measurement", 4100))

    def test_a_conflicting_number_is_reported_and_kept(self):
        self.log("add", "--date", "2026-03-02", "--url", URL + "701")
        self.log("outcome", "post-2026-03-02", "--observed", "2026-03-31", "--impressions", "4000")
        out = self.log("import", self.workbook())
        self.assertEqual(out["conflicts"], [{"id": "post-2026-03-02", "window": "d30", "metric": "impressions",
                                             "recorded": 4000, "export": 4100}])
        self.assertEqual(self.posts()[0]["outcomes"]["d30"]["tier4"], {"impressions": 4000, "engagements": 88})

    def test_growth_between_two_imports_is_not_a_conflict(self):
        table = "Post link,Created date,Impressions\n" + URL + "801,2026-03-02,%d\n"
        self.log("import", self.csv(table % 100), "--as-of", "2026-03-08")
        out = self.log("import", self.csv(table % 140), "--as-of", "2026-03-11")
        self.assertEqual((out["conflicts"], out["updated"]), ([], 0))
        self.assertEqual(out["kept"], [{"id": "post-2026-03-02", "window": "d7", "numbers": {"impressions": "2026-03-08"}}])
        self.assertEqual(self.posts()[0]["outcomes"]["d7"]["tier4"], {"impressions": 100})

    def test_a_number_the_first_import_lacked_keeps_the_later_day(self):
        self.log("import", self.csv(f"Post link,Created date,Impressions,Comments\n{URL}801,2026-03-02,100,-\n"),
                 "--as-of", "2026-03-08")
        self.log("import", self.csv(f"Post link,Created date,Impressions,Comments\n{URL}801,2026-03-02,140,9\n"),
                 "--as-of", "2026-03-11")
        d7 = self.posts()[0]["outcomes"]["d7"]
        self.assertEqual((d7["observed"], d7["tier4"], d7["observed_on"]),
                         ("2026-03-08", {"impressions": 100, "comments": 9}, {"comments": "2026-03-11"}))

    def test_a_workbook_with_no_dates_in_its_name_needs_them_given(self):
        path = self.workbook("analytics.xlsx")
        self.assertIn("--from", self.fails("import", path))
        self.assertEqual(self.log("import", path, "--from", "2026-03-01", "--as-of", "2026-03-31")["created"], 2)

    def test_excel_serial_dates_are_read(self):
        out = self.log("import", self.workbook(date=46083))  # 2 March 2026
        self.assertEqual(out["created"], 2)
        self.assertEqual(self.posts()[0]["date"], "2026-03-02")

    def test_a_day_first_date_that_cannot_be_month_first_stops_the_import(self):
        err = self.fails("import", self.workbook(date="24/3/2026"))
        self.assertIn("24/3/2026", err)
        self.assertFalse(os.path.exists(self.path("content-log.json")))

    def csv(self, text):
        path = os.path.join(self.root, "posts.csv")
        with open(path, "w", encoding="utf-8-sig") as fh:
            fh.write(text)
        return path

    def test_csv_table_is_read_with_lifetime_totals(self):
        path = self.csv('Post link,Created date,Impressions,Members reached,Reactions,Comments,Reposts,Saves,Sends on LinkedIn\n'
                        f'{URL}801,2026-03-02,"4,100",3000,61,9,2,0,\n')
        self.assertIn("--as-of", self.fails("import", path))
        self.log("import", path, "--as-of", "2026-03-31")
        self.assertEqual(self.posts()[0]["outcomes"]["d30"]["tier4"],
                         {"impressions": 4100, "members_reached": 3000, "reactions": 61,
                          "comments": 9, "reposts": 2, "saves": 0})

    def test_a_dash_means_the_number_was_not_available(self):
        path = self.csv("Post link,Created date,Impressions,Comments,Saves,Reposts\n"
                        f"{URL}801,2026-03-02,4100,-,\u2013,\u2014\n{URL}802,2026-03-03,-,-,-,-\n")
        out = self.log("import", path, "--as-of", "2026-03-31")
        self.assertEqual((out["created"], out["skipped"][0]["reason"]), (1, "no numbers in the export"))
        self.assertEqual(self.posts()[0]["outcomes"]["d30"]["tier4"], {"impressions": 4100})

    def test_other_text_in_a_number_cell_still_stops_the_import(self):
        self.assertIn("n/a", self.fails("import", self.csv(
            f"Post link,Created date,Impressions\n{URL}801,2026-03-02,n/a\n"), "--as-of", "2026-03-31"))

    def test_an_export_that_ends_in_the_future_is_refused(self):
        self.assertIn("future", self.fails("import", self.workbook(), on="2026-03-30"))

    def test_a_row_without_numbers_is_skipped_and_reported(self):
        out = self.log("import", self.csv(f"Post link,Created date,Impressions\n{URL}801,2026-03-02,\n"
                                          f"{URL}802,2026-03-03,7\n"), "--as-of", "2026-03-31")
        self.assertEqual((out["created"], out["skipped"][0]["reason"]), (1, "no numbers in the export"))

    def test_an_unknown_layout_fails_and_names_what_it_saw(self):
        err = self.fails("import", self.csv("Alpha,Beta\n1,2\n"), "--as-of", "2026-03-31")
        self.assertIn("Alpha", err)
        self.assertFalse(os.path.exists(self.path("content-log.json")))

    def test_a_file_that_is_not_a_workbook_fails_plainly(self):
        path = os.path.join(self.root, "broken.xlsx")
        with open(path, "w") as fh:
            fh.write("not a zip")
        self.assertIn("workbook", self.fails("import", path, "--from", "2026-03-01", "--as-of", "2026-03-31"))


class Experiments(StoreCase):
    def test_an_experiment_keeps_aggregates_narrative_and_observations(self):
        self.log("experiment", "add", "--id", "exp-1", "--hypothesis", "H", "--changed", "Headline v2 to v3",
                 "--started", "2026-06-01", "--window-days", "30", "--baseline", "views=61",
                 "--baseline", "target_share=0.18")
        self.log("experiment", "result", "exp-1", "--result", "views=94", "--conclusion", "Up", "--note", "No control")
        self.log("experiment", "observe", "exp-1", "--date", "2026-06-08", "--group", "after",
                 "--metric", "views", "--value", "23")
        rec = self.read("experiments.json")["records"][0]
        self.assertEqual(rec["baseline"], {"views": 61, "target_share": 0.18})
        self.assertEqual((rec["result"], rec["conclusion"]), ({"views": 94}, "Up"))
        self.assertEqual(rec["observations"],
                         [{"date": "2026-06-08", "group": "after", "metric": "views", "value": 23}])

    def test_aggregates_are_not_expanded_into_observations(self):
        self.log("experiment", "add", "--id", "exp-1", "--hypothesis", "H", "--started", "2026-06-01",
                 "--baseline", "views=61")
        self.assertEqual(self.read("experiments.json")["records"][0]["observations"], [])

    def test_refusals(self):
        self.log("experiment", "add", "--id", "exp-1", "--hypothesis", "H", "--started", "2026-06-01")
        self.assertIn("exists", self.fails("experiment", "add", "--id", "exp-1", "--hypothesis", "H",
                                           "--started", "2026-06-01"))
        self.assertIn("number", self.fails("experiment", "result", "exp-1", "--result", "views=nan"))


class Visibility(StoreCase):
    def test_an_empty_log_says_it_is_empty_and_what_to_do(self):
        out = self.log("status")
        self.assertTrue(out["empty"])
        self.assertIn("import", out["next"])

    def test_status_counts_what_is_recorded(self):
        self.log("add", "--date", "2026-03-02", "--pillar", "ai", "--format", "text", "--hook", "number")
        self.log("add", "--date", "2026-03-03")
        self.log("outcome", "post-2026-03-02", "--observed", "2026-03-09", "--impressions", "5")
        out = self.log("status")
        self.assertFalse(out["empty"])
        self.assertEqual((out["posts"], out["unlabelled"], out["with_d7"], out["with_d30"]), (2, 1, 1, 0))
        self.assertEqual((out["first"], out["last"]), ("2026-03-02", "2026-03-03"))

    def test_show_prints_records(self):
        self.log("add", "--date", "2026-03-02")
        self.assertEqual(self.log("show")[0]["id"], "post-2026-03-02")


class ExistingInstalls(StoreCase):
    LEGACY = STUB + "- id: post-1\n  date: 2026-01-05\n"

    def test_an_empty_stub_holds_nothing(self):
        self.write("content-log.yaml", STUB)
        out = self.log("status")
        self.assertEqual((out["empty"], out["needs_conversion"]), (True, []))

    def test_a_populated_yaml_log_is_reported_even_beside_a_json_store(self):
        self.write("content-log.yaml", self.LEGACY)
        self.log("add", "--date", "2026-03-02")
        out = self.log("status")
        self.assertEqual(out["needs_conversion"], ["content-log.yaml"])
        self.assertFalse(out["empty"])

    def test_a_populated_yaml_log_alone_is_not_called_empty(self):
        self.write("content-log.yaml", self.LEGACY)
        out = self.log("status")
        self.assertFalse(out["empty"])
        self.assertIn("content-log.yaml", out["next"])

    def test_converted_file_is_renamed_not_deleted(self):
        self.write("content-log.yaml", self.LEGACY)
        self.log("converted", "content-log.yaml")
        with open(self.path("content-log.yaml.converted"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), self.LEGACY)
        self.assertEqual(self.log("status")["needs_conversion"], [])

    def test_converted_never_overwrites_an_earlier_copy(self):
        self.write("content-log.yaml.converted", "old")
        self.write("content-log.yaml", self.LEGACY)
        self.assertIn("exists", self.fails("converted", "content-log.yaml"))
        self.assertTrue(os.path.exists(self.path("content-log.yaml")))


class Safety(StoreCase):
    def damaged(self, change):
        self.log("add", "--date", "2026-03-02")
        doc = self.read()
        change(doc)
        self.write("content-log.json", json.dumps(doc))
        with open(self.path("content-log.json")) as fh:
            before = fh.read()
        err = self.fails("add", "--date", "2026-03-05")
        with open(self.path("content-log.json")) as fh:
            self.assertEqual(fh.read(), before)
        return err

    def test_an_invalid_store_is_refused_and_left_alone(self):
        def rec(key, value):
            return lambda d: d["records"][0].__setitem__(key, value)
        cases = {
            "schema_version": lambda d: d.__setitem__("schema_version", 2),
            "duplicate": lambda d: d["records"].append(dict(d["records"][0])),
            "unknown": rec("likes", 4),
            "missing": lambda d: d["records"][0].pop("outcomes"),
            "date": rec("date", "03/02/2026"),
            "pillar": rec("pillar", 7),
            "labelled_on": rec("format", "text"),
        }
        for word, change in cases.items():
            with self.subTest(word):
                self.assertIn(word, self.damaged(change))
                os.remove(self.path("content-log.json"))

    def test_a_reading_in_the_wrong_window_is_refused(self):
        def change(d):
            d["records"][0]["outcomes"]["d7"] = {
                "observed": "2026-04-01", "sources": ["paste"], "tier1": None, "tier2": None,
                "tier3": None, "tier4": {"impressions": 1}}
        self.assertIn("d7", self.damaged(change))

    def test_a_number_dated_outside_its_window_or_for_no_number_is_refused(self):
        for metric, date in (("impressions", "2026-04-01"), ("comments", "2026-03-10")):
            def change(d):
                d["records"][0]["outcomes"]["d7"] = {
                    "observed": "2026-03-09", "observed_on": {metric: date}, "sources": ["paste"], "tier1": None,
                    "tier2": None, "tier3": None, "tier4": {"impressions": 1}}
            with self.subTest(metric):
                self.assertIn(metric, self.damaged(change))
                os.remove(self.path("content-log.json"))

    def test_true_is_not_a_count(self):
        def change(d):
            d["records"][0]["outcomes"]["d7"] = {
                "observed": "2026-03-09", "sources": ["paste"], "tier1": None, "tier2": None,
                "tier3": None, "tier4": {"impressions": True}}
        self.assertIn("impressions", self.damaged(change))

    def test_text_that_is_not_json_is_refused(self):
        self.write("content-log.json", "{")
        self.assertIn("content-log.json", self.fails("status"))

    @unittest.skipIf(os.geteuid() == 0, "root ignores directory permissions")
    def test_a_failed_write_leaves_the_store_intact(self):
        self.log("add", "--date", "2026-03-02")
        before = self.read()
        os.chmod(self.home, 0o500)
        try:
            self.fails("add", "--date", "2026-03-05")
        finally:
            os.chmod(self.home, 0o700)
        self.assertEqual(self.read(), before)
        self.assertEqual([n for n in os.listdir(self.home) if n.endswith(".tmp")], [])

    def test_parallel_writers_lose_nothing(self):
        self.log("status")
        jobs = [subprocess.Popen([sys.executable, "-S", "-E", LOG, "add", "--date", f"2026-03-{d:02d}"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=self.env)
                for d in range(1, 13)]
        for j in jobs:
            self.assertEqual(j.communicate()[1], b"")
            self.assertEqual(j.returncode, 0)
        self.assertEqual(len(self.posts()), 12)


class StoreScript(StoreCase):
    def test_init_creates_the_json_store_and_leaves_an_old_stub(self):
        self.write("content-log.yaml", STUB)
        r = self.store("init")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertEqual(self.read(), {"schema_version": 1, "records": []})
        self.assertEqual(self.read("experiments.json")["records"], [])
        with open(self.path("content-log.yaml")) as fh:
            self.assertEqual(fh.read(), STUB)
        self.assertFalse(os.path.exists(self.path("experiments.yaml")))
        self.assertTrue(os.path.exists(self.path("identity.yaml")))

    def test_init_twice_keeps_records(self):
        self.store("init")
        self.log("add", "--date", "2026-03-02")
        self.store("init")
        self.assertEqual(len(self.posts()), 1)

    def test_status_shows_record_counts_on_this_platform(self):
        self.store("init")
        self.log("add", "--date", "2026-03-02")
        r = self.store("status")
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        self.assertRegex(r.stdout, r"content-log\.json\s+\d+\s+\d{4}-\d\d-\d\d \d\d:\d\d")
        self.assertIn("1 post", r.stdout)

    def test_status_says_when_the_log_is_empty(self):
        self.store("init")
        self.assertIn("0 posts", self.store("status").stdout)

    def test_status_reports_a_yaml_log_that_needs_conversion(self):
        self.store("init")
        self.write("content-log.yaml", ExistingInstalls.LEGACY)
        self.assertIn("content-log.yaml", self.store("status").stdout)

    def test_reset_clears_experiments_and_keeps_the_content_log(self):
        self.store("init")
        self.log("add", "--date", "2026-03-02")
        self.log("experiment", "add", "--id", "exp-1", "--hypothesis", "H", "--started", "2026-06-01")
        r = self.store("reset", input="reset\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.read("experiments.json")["records"], [])
        self.assertEqual(len(self.posts()), 1)
        kept = [n for n in os.listdir(self.home) if n.startswith("experiments.json.pre-reset-")]
        self.assertEqual(len(kept), 1)


class Documentation(StoreCase):
    def test_the_documented_commands_run_as_written(self):
        guide = os.path.join(os.path.dirname(SCRIPTS), "skills", "salience-analytics",
                             "references", "outcome-tracking.md")
        with open(guide, encoding="utf-8") as fh:
            lines = fh.read().replace("\\\n", " ").splitlines()
        commands = [shlex.split(line)[1:] for line in lines if line.startswith("LOG ")]
        ran = [c for c in commands if c[0] in ("add", "outcome", "experiment")]
        self.assertEqual(len(ran), 6)
        for command in ran:
            with self.subTest(command=command):
                self.log(*command)


if __name__ == "__main__":
    unittest.main()
