"""Contrast assumptions without promoting fixture results to factual claims."""

from io import StringIO
from itertools import product
import unittest
from unittest.mock import patch

from commons_engine import DataError

from examples import contrasts


class Contrasts(unittest.TestCase):
    def test_questions(self):
        groups = list(contrasts.examples())
        self.assertEqual({g["operation"] for g in groups}, set(contrasts.PINS))
        expected = {
            "distinguish-timeout": "YYNNNN?",
            "duplicate-possible": "NYYN?",
            "recover-checkpoint": "YYNNN?",
            "replay-range": "NYYNYNNN?",
            "bound-incidence": "YYNNNNN?",
        }
        identities = set()
        for group in groups:
            name = group["operation"]
            rows = group["rows"]
            self.assertEqual(len(rows), len({r["label"] for r in rows}))
            for row, symbol in zip(rows, expected[name], strict=True):
                answer = row["result"]
                identities.add(answer["identity"]["dataset"])
                self.assertIsNone(answer["identity"]["approval"])
                self.assertEqual(answer["status"], "conflicting" if symbol == "?" else "unqualified")
                self.assertIs(answer["value"], {"Y": True, "N": False, "?": None}[symbol])
                self.assertTrue(answer["trace"])
        self.assertEqual(len(identities), 5)

    def test_inclusive_positions(self):
        for start, through, last in product(range(29, 33), repeat=3):
            for gap, incompatible in product((True, False), repeat=2):
                with self.subTest(start=start, through=through, last=last,
                                  gap=gap, incompatible=incompatible):
                    groups = contrasts.replay(start, through, last, gap=gap, incompatible=incompatible)
                    beginning, entire = [g["rows"][0]["result"]["value"] for g in groups]
                    can_start = start >= 30 and not gap and not incompatible
                    requested = set(range(start, through + 1))
                    retained = set(range(30, last + 1))
                    self.assertIs(beginning, can_start)
                    self.assertIs(entire, can_start and bool(requested) and requested <= retained)

    def test_withheld_is_visible(self):
        with patch("sys.stdout", new_callable=StringIO) as stream:
            for group in contrasts.examples():
                contrasts.describe(group)
            self.assertEqual(stream.getvalue().count("withheld (conflicting)"), 5)

    def test_reader_and_input_pins(self):
        with patch.object(contrasts, "VERSION", "other"):
            with self.assertRaises(DataError):
                list(contrasts.examples())
        for name in contrasts.PINS:
            with patch.dict(contrasts.PINS, {name: "f" * 64}):
                with self.assertRaises(DataError):
                    list(contrasts.examples())

    def test_synthetic_position(self):
        from argparse import ArgumentTypeError

        for text in ["", " 30", "1e5", "+3", "-1", "1000000000", "\u0663"]:
            with self.assertRaises(ArgumentTypeError):
                contrasts.position(text)
        self.assertEqual(contrasts.position("000000030"), 30)
        self.assertEqual(contrasts.position("999999999"), 999999999)
