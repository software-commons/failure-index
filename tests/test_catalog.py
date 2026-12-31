"""Synthetic checks of candidate grouping and source boundaries."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from commons_engine import encode, parse
from research import catalog


class CatalogTests(unittest.TestCase):
    def test_two_reports_cannot_outvote_one(self):
        packet = catalog.example()
        result = catalog.screen(packet)
        self.assertEqual(result["counts"], dict(sources=4, leads=8, grouped=6, held=2, groups=3,
                                               by_kind={"experiment": 1, "incident": 2},
                                               opposed_questions=1))
        self.assertEqual(result["held"], {f"{16:032x}": ["withdrawn", "unlinked"],
                                          f"{17:032x}": ["later-discovery"]})
        questions = result["groups"][2]["questions"]
        self.assertEqual(questions[0]["positions"], {"unknown": [f"{13:032x}"]})
        self.assertEqual(questions[1]["positions"], {"yes": [f"{10:032x}", f"{11:032x}"],
                                                     "no": [f"{12:032x}"]})
        self.assertTrue(questions[1]["opposed"])
        self.assertFalse(result["published"])
        self.assertIsNone(result["qualification"])

    def test_distinct_units_and_distinct_questions(self):
        packet = catalog.example()
        first, other = packet["leads"][0], packet["leads"][2]
        alternatives = dict(kind="experiment", unit="b" * 32, mode="late", branch="defer",
                            context="two-workers", aspect="recovery", question="repaired")
        for mask in range(128):
            changes = {field: value for bit, (field, value) in enumerate(alternatives.items())
                       if mask & (1 << bit)}
            counts = catalog.screen(dict(packet, leads=[first, dict(other, **changes)]))["counts"]
            self.assertEqual(counts["groups"], 2 if mask & 15 else 1)
            self.assertEqual(counts["opposed_questions"], int(mask == 0))

    def test_all_positions_preserved(self):
        packet = catalog.example()
        first, second = packet["leads"][:2]
        answers = ("yes", "no", "unknown", "inapplicable", "untested")
        for a, b in product(answers, repeat=2):
            source = dict(packet, leads=[dict(first, answer=a), dict(second, answer=b)])
            row = catalog.screen(source)["groups"][0]["questions"][0]
            self.assertEqual(row["opposed"], {a, b} == {"yes", "no"})
            self.assertIn(first["id"], row["positions"][a])
            self.assertIn(second["id"], row["positions"][b])

    def test_cutoff_combinations(self):
        packet = catalog.example()
        days = ("2000-01-05", "2000-01-06", "2000-01-07")
        for found, published, withdrawn, linked, pinned in product(
                days, (*days, None), (*days, None), (True, False), (True, False)):
            source = dict(packet["sources"][0], published=published, withdrawn=withdrawn)
            lead = dict(packet["leads"][0], found=found)
            if not linked:
                lead["unit"] = None
            if not pinned:
                source["sha256"] = None
            trial = dict(packet, sources=[source], leads=[lead])
            if published and withdrawn and published > withdrawn:
                with self.assertRaises(ValueError):
                    catalog.screen(trial)
                continue
            expected = {"later-discovery": found == days[2], "undated": published is None,
                        "later-edition": published == days[2], "withdrawn": withdrawn in days[:2],
                        "unlinked": not linked, "missing-digest": not pinned}
            result = catalog.screen(trial)
            self.assertEqual(set(result["held"].get(lead["id"], [])),
                             {reason for reason, present in expected.items() if present})
            self.assertEqual(result["counts"]["groups"], int(not any(expected.values())))

    def test_withdrawal_is_revision_specific(self):
        packet = catalog.example()
        base = packet["sources"][0]
        packet["sources"] = [dict(base, withdrawn=packet["cutoff"]),
                             dict(base, revision=2, sha256="b" * 64)]
        original = packet["leads"][0]
        next_lead = dict(original, id="d" * 32, revision=2, answer="no")
        packet["leads"] = [original, next_lead]
        today = catalog.screen(packet)
        self.assertEqual(today["held"], {original["id"]: ["withdrawn"]})
        self.assertEqual(today["groups"][0]["questions"][0]["positions"], {"no": [next_lead["id"]]})
        before = catalog.screen(dict(packet, cutoff="2000-01-05"))
        self.assertEqual(before["counts"]["opposed_questions"], 1)
        self.assertNotEqual(today["input_sha256"], before["input_sha256"])

    def test_replay_pin_includes_held_leads_and_unused_sources(self):
        packet = catalog.example()
        saved = deepcopy(packet)
        report = catalog.screen(packet)
        pin = report["input_sha256"]
        self.assertEqual(packet, saved)
        packet["leads"].reverse()
        packet["sources"].reverse()
        self.assertEqual(report, catalog.screen(packet, pin))
        for trial in (dict(saved, synthetic=False), dict(saved, cutoff="2000-01-07"),
                      dict(saved, leads=saved["leads"][:-1]),
                      dict(saved, sources=saved["sources"] + [dict(saved["sources"][0], revision=2)])):
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                catalog.screen(trial, pin)
        saved["leads"][0]["answer"] = "unknown"
        self.assertEqual(report, catalog.screen(packet))

    def test_validation(self):
        packet = catalog.example()
        leads, sources = packet["leads"], packet["sources"]
        bad = [None, dict(packet, schema="other"), dict(packet, synthetic=1), dict(packet, cutoff="2000-02-30"),
               dict(packet, leads=leads * 2), dict(packet, sources=sources * 2), dict(packet, sources=[]),
               dict(packet, sources=sources * 257), dict(packet, leads=leads * 129)]
        for edits in (dict(revision=True), dict(id="x"), dict(found="20000106"), dict(branch=""),
                      dict(extra=True), dict(answer=False), dict(kind="other"), dict(revision=2),
                      dict(context=["all"]), dict(aspect="rate"), dict(unit=""), dict(locator="a/b")):
            bad.append(dict(packet, leads=[dict(leads[0], **edits)]))
        for edits in (dict(sha256="abc"), dict(id="A" * 32), dict(published=False), dict(revision=True)):
            bad.append(dict(packet, sources=[dict(sources[0], **edits), *sources[1:]]))
        for data in bad:
            with self.assertRaises(ValueError):
                catalog.screen(data)
        with patch.object(catalog, "VERSION", "2.0"), self.assertRaises(ValueError):
            catalog.screen(packet)

    def test_cli_rejects_repeated_options(self):
        cmd = [sys.executable, "-B", "-m", "research.catalog"]
        packet = catalog.example()
        pin = catalog.screen(packet)["input_sha256"]
        wrong = "0" * 64
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.json"
            path.write_bytes(encode(packet))
            for flags in (["--example", "--example"],
                          ["--expect", wrong, path, "--expect=" + pin],
                          [path, "--expect", pin, "--expect", wrong],
                          [path, "--expect", pin, "--expect", pin]):
                with self.subTest(flags=flags):
                    result = subprocess.run([*cmd, *flags], capture_output=True, timeout=30)
                    self.assertEqual((result.returncode, result.stdout), (2, b""))
                    self.assertIn(b"only once", result.stderr)

    def test_cli(self):
        cmd = [sys.executable, "-B", "-m", "research.catalog"]
        sample = subprocess.check_output([*cmd, "--example"], timeout=30)
        self.assertEqual(parse(sample), catalog.example())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.json"
            path.write_bytes(sample)
            expected = catalog.screen(catalog.example())
            self.assertEqual(subprocess.check_output([*cmd, path, "--expect", expected["input_sha256"]],
                                                     timeout=30), encode(expected))
            self.assertEqual(path.read_bytes(), sample)
            for raw, flags in ((sample, ["--expect", "0" * 64]), (b" " * (1024 * 1024 + 1), []),
                               (b'{"a":0,"a":1}', []), (b"[" * 2000 + b"]" * 2000, [])):
                path.write_bytes(raw)
                r = subprocess.run([*cmd, path, *flags], capture_output=True, timeout=30)
                self.assertEqual((r.returncode, r.stdout), (2, b""))
                self.assertNotIn(b"Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
