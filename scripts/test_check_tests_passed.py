#!/usr/bin/env python3
"""Tests for check-tests-passed.py. Run: python3 scripts/test_check_tests_passed.py"""
import json, os, subprocess, sys, tempfile, unittest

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

    def test_the_jobs_required_by_name_are_not_expected(self):
        _, out, _ = check({"widget-tests": "success", "gadget-tests": "success"})
        self.assertNotIn("validate-skills", out)

    def test_no_needs_at_all_fails(self):
        self.assertEqual(check({})[0], 1)

    def test_a_workflow_with_no_jobs_section_fails(self):
        self.assertEqual(check({}, "name: CI\n")[0], 1)

    def test_this_repository_lists_every_test_job(self):
        with open(CI) as fh:
            line = next(l for l in fh if l.strip().startswith("needs: ["))
        names = [n.strip() for n in line.split("[", 1)[1].split("]")[0].split(",")]
        with open(CI) as fh:
            rc, out, err = check({n: "success" for n in names}, fh.read())
        self.assertEqual(rc, 0, out + err)


if __name__ == "__main__":
    unittest.main()
