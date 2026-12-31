#!/usr/bin/env python3
"""Tests for check-tests-passed.py. Run: python3 scripts/test_check_tests_passed.py"""
import json, os, subprocess, sys, tempfile, unittest

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "check-tests-passed.py")
CI = os.path.join(os.path.dirname(HERE), ".github", "workflows", "ci.yaml")

WORKFLOW = """name: CI
on:
  push:
    branches: [main]
jobs:
  validate-skills:
    runs-on: ubuntu-latest
  widget-tests:
    runs-on: ubuntu-latest
  gadget-tests:
    runs-on: ubuntu-latest
  tests-passed:
    needs: [widget-tests, gadget-tests]
"""


def check(needs, workflow=WORKFLOW):
    with tempfile.NamedTemporaryFile("w", suffix=".yaml") as fh:
        fh.write(workflow)
        fh.flush()
        r = subprocess.run([sys.executable, SCRIPT, fh.name], capture_output=True, text=True,
                           env={**os.environ, "NEEDS": json.dumps({k: {"result": v} for k, v in needs.items()})})
    return r.returncode, r.stdout, r.stderr


class TestsPassed(unittest.TestCase):
    def test_every_test_job_succeeded(self):
        rc, out, err = check({"widget-tests": "success", "gadget-tests": "success"})
        self.assertEqual((rc, err), (0, ""), out)

    def test_a_job_that_did_not_succeed_fails_and_is_named(self):
        for result in ("failure", "cancelled", "skipped"):
            with self.subTest(result):
                rc, out, _ = check({"widget-tests": "success", "gadget-tests": result})
                self.assertEqual(rc, 1)
                self.assertIn(f"FAIL: gadget-tests: {result}", out)
                self.assertNotIn("widget-tests", out)

    def test_a_job_missing_from_needs_fails_and_is_named(self):
        rc, out, _ = check({"widget-tests": "success"})
        self.assertEqual(rc, 1)
        self.assertIn("FAIL: gadget-tests: not listed in the needs of tests-passed", out)

    def test_a_missing_job_is_found_however_its_line_is_written(self):
        jobs = {
            "trailing comment": "  new-tests: # Linux only\n    runs-on: ubuntu-latest\n",
            "after a column-0 comment": "# Extra tests\n  new-tests:\n    runs-on: ubuntu-latest\n",
            "double-quoted": '  "new-tests":\n    runs-on: ubuntu-latest\n',
            "single-quoted": "  'new-tests':\n    runs-on: ubuntu-latest\n",
            "on one line": "  new-tests: {uses: ./.github/workflows/new.yaml}\n",
        }
        for name, job in jobs.items():
            with self.subTest(name):
                rc, out, err = check({"widget-tests": "success", "gadget-tests": "success"}, WORKFLOW + job)
                self.assertEqual((rc, err), (1, ""), out)
                self.assertIn("FAIL: new-tests: not listed in the needs of tests-passed", out)

    def test_the_jobs_required_by_name_are_not_expected(self):
        _, out, _ = check({"widget-tests": "success", "gadget-tests": "success"})
        self.assertNotIn("validate-skills", out)

    def test_no_needs_at_all_fails(self):
        self.assertEqual(check({})[0], 1)

    def test_a_workflow_with_no_jobs_section_fails(self):
        self.assertEqual(check({}, "name: CI\n")[0], 1)

    def test_this_repository_lists_every_test_job(self):
        with open(CI) as fh:
            text = fh.read()
        gate = yaml.safe_load(text)["jobs"]["tests-passed"]
        rc, out, err = check({n: "success" for n in gate["needs"]}, text)
        self.assertEqual(rc, 0, out + err)

    def test_this_repository_runs_the_job_even_when_a_test_job_failed(self):
        # Otherwise GitHub skips it after a failure, and a skipped required check counts as passed.
        with open(CI) as fh:
            self.assertEqual(yaml.safe_load(fh)["jobs"]["tests-passed"]["if"], "always()")


if __name__ == "__main__":
    unittest.main()
