#!/usr/bin/env python3
"""Checks that every claim about how LinkedIn works can be traced to a dated row.

Run:  python3 plugins/salience/tests/test_platform_facts.py
"""
import datetime, glob, os, re, unittest

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACTS = os.path.join(PLUGIN, "skills", "salience", "references", "platform-facts.md")
STATUS = re.compile(r"(verified|unverified|benchmark) (\d{4}-\d{2}-\d{2})")

# Wording that states a limit, a setting path or a ranking rule. A file that
# uses any of it must point to platform-facts.md.
CLAIMS = re.compile(r"220[ -]char|2,600|1584|400×400|1200[×x]627|210 char|26[05] char|100-slot|200-character"
                    r"|Settings (→|>|& Privacy)|official API|search weight|distribution\.|most viewing is muted"
                    r"|first comment|auto-likes?", re.I)


# Claims no LinkedIn page supports. They were stated as fact and must not come back.
RETIRED = re.compile(r"hard filter|index surface|no index benefit|most of the traffic|title is already "
                     r"(rendered|displayed)|new exports carry names and dates", re.I)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def rows():
    for line in read(FACTS).splitlines():
        cells = [c.strip() for c in line.strip("| ").split(" | ")]
        if line.startswith("| `"):
            yield cells


class PlatformFacts(unittest.TestCase):
    def test_every_row_has_an_id_a_claim_and_a_dated_status(self):
        found = list(rows())
        self.assertGreater(len(found), 25)
        for cells in found:
            with self.subTest(cells[0]):
                self.assertEqual(len(cells), 4)
                self.assertRegex(cells[0], r"^`[a-z0-9-]+`$")
                match = STATUS.fullmatch(cells[2])
                self.assertTrue(match, cells[2])
                datetime.date.fromisoformat(match.group(2))

    def test_a_verified_row_links_its_source_and_an_unverified_one_does_not_pretend_to(self):
        for ident, _, status, source in rows():
            with self.subTest(ident):
                if status.startswith("verified"):
                    self.assertRegex(source, r"https://(www\.linkedin\.com/(help|blog)|learn\.microsoft\.com)/")
                elif status.startswith("unverified"):
                    self.assertNotIn("https://", source)

    def test_ids_are_unique(self):
        ids = [r[0] for r in rows()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_file_that_states_a_platform_rule_points_to_its_date(self):
        missing = []
        for folder in ("skills", "adapters", "templates", "config"):
            for path in glob.glob(os.path.join(PLUGIN, folder, "**", "*"), recursive=True):
                if path.endswith((".md", "defaults.yaml")) and path != FACTS:
                    text = read(path)
                    if CLAIMS.search(text) and "platform-facts.md" not in text:
                        missing.append(os.path.relpath(path, PLUGIN))
        self.assertEqual(missing, [], "these state how LinkedIn works but do not point to platform-facts.md")

    def test_unsupported_claims_stay_out(self):
        for path in glob.glob(os.path.join(PLUGIN, "**", "*.md"), recursive=True):
            if os.path.basename(path) != "CHANGELOG.md":
                with self.subTest(os.path.relpath(path, PLUGIN)):
                    self.assertIsNone(RETIRED.search(" ".join(read(path).split())))

    def test_pointers_resolve(self):
        for path in glob.glob(os.path.join(PLUGIN, "**", "*.md"), recursive=True):
            for link in re.findall(r"`([^`\s]*platform-facts\.md)`", read(path)):
                with self.subTest(path=path, link=link):
                    near = os.path.join(os.path.dirname(path), link)
                    self.assertTrue(os.path.exists(near) or os.path.exists(os.path.join(PLUGIN, link)))


if __name__ == "__main__":
    unittest.main()
