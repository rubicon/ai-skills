#!/usr/bin/env python3
"""Fail unless every test job in a CI workflow succeeded.

Run by the tests-passed job in .github/workflows/ci.yaml, so that branch protection can require
one check that does not change when a test job is added. It also fails when the workflow has a job
that tests-passed does not wait for, so a new test job cannot be left out by accident.

Usage:  NEEDS='<toJSON(needs)>' check-tests-passed.py .github/workflows/ci.yaml
Exit:   0 = every test job succeeded, 1 = one did not, or is not waited for
"""
import json, os, re, sys

GATE = "tests-passed"
# Branch protection requires these by name, so they are not test jobs to wait for.
REQUIRED_BY_NAME = {"validate-skills", "validate-gates", "validate-policy"}


def jobs_in(text):
    """The job names in a workflow: the keys indented by two spaces under "jobs:"."""
    _, _, body = text.partition("\njobs:\n")
    return re.findall(r"^  ([\w-]+):\s*$", re.split(r"^\S", body, maxsplit=1, flags=re.M)[0], re.M)


def main(path):
    needs = json.loads(os.environ["NEEDS"])
    with open(path) as fh:
        expected = [j for j in jobs_in(fh.read()) if j != GATE and j not in REQUIRED_BY_NAME]
    problems = [f"{j}: not listed in the needs of {GATE}" for j in expected if j not in needs]
    problems += [f"{j}: {n['result']}" for j, n in needs.items() if n["result"] != "success"]
    if not expected:
        problems.append(f"no test jobs found in {path}")
    for p in problems:
        print(f"FAIL: {p}")
    if not problems:
        print(f"All {len(expected)} test jobs succeeded.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
