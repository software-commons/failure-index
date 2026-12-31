"""Local synthetic probes for Failure Index f0fce23 with Commons Engine a86b40c."""
from itertools import product
import unittest

from commons_engine import digest, encode
from examples.contrasts import reader


class BoundaryTests(unittest.TestCase):
    def check(self, name, engine, inputs, expected, field):
        result = engine.run(name, **inputs)
        disputed = inputs["id"] == "conflict"
        self.assertIs(result["value"], expected)
        self.assertEqual(result["status"], "conflicting" if disputed else "unqualified")
        self.assertEqual(result["unknown"], [{"id": "conflict", "field": field}] if disputed else [])
        self.assertIsNone(result["identity"]["approval"])
        self.assertEqual(result["input_sha256"], digest(encode(inputs)))
        self.assertEqual(result["trace"][0]["identity"], result["identity"])
        self.assertIn(inputs["id"], result["trace"][0]["evidence"])

    def test_duplicate_possible(self):
        name = "duplicate-possible"
        engine = reader(name)
        choices = product(("premise", "conflict"), (False, True), (False, True), (-1, 0, 59, 60, 61))
        for record, lost, same, delay in choices:
            args = dict(id=record, replyLost=lost, delay=delay, sameKey=same)
            with self.subTest(**args):
                if not lost or delay < 0:
                    expected = False
                elif not same:
                    expected = True
                elif record == "conflict":
                    expected = None
                else:
                    expected = delay >= 60
                self.check(name, engine, args, expected, "retention")

    def test_timeout_only_distinguishes(self):
        name = "distinguish-timeout"
        engine = reader(name)
        choices = product(("premise", "conflict"), ("write-7", "write-8"),
                          (7, 8, 9), (False, True), (False, True), (False, True))
        for record, attempt, tick, timeout, committed, rejected in choices:
            args = dict(id=record, attempt=attempt, timedOut=timeout, eventTick=tick,
                        committed=committed, rejected=rejected)
            with self.subTest(**args):
                if not timeout or attempt != "write-7" or int(committed) + int(rejected) != 1:
                    expected = False
                elif record == "conflict":
                    expected = None
                else:
                    expected = tick > 8
                self.check(name, engine, args, expected, "deadline")

    def test_denominator_needs_exposure_and_distinct_counts(self):
        name = "bound-incidence"
        engine = reader(name)
        choices = product(("premise", "conflict"), ("queue-east", "queue-west"),
                          (10, 11), (16, 17), (False, True), (False, True),
                          (-1, 0, 1, 40), (-1, 0, 1, 40, 41))
        for record, cohort, start, end, distinct, complete, exposed, affected in choices:
            args = dict(id=record, cohort=cohort, start=start, end=end,
                        distinct=distinct, complete=complete, exposed=exposed, affected=affected)
            with self.subTest(**args):
                if (not complete or not distinct or exposed <= 0 or
                        (start, end) != (10, 17) or affected not in range(exposed + 1)):
                    expected = False
                elif record == "conflict":
                    expected = None
                else:
                    expected = cohort == "queue-east"
                self.check(name, engine, args, expected, "cohort")

    def test_recovery_start_vs_full_interval(self):
        start_rule = "recover-checkpoint"
        range_rule = "replay-range"
        start_engine = reader(start_rule)
        range_engine = reader(range_rule)
        points = (29, 30, 31)
        for record, continuous, state, start in product(
                ("premise", "conflict"), (False, True), ("s2", "s3"), points):
            common = dict(id=record, start=start, continuous=continuous, state=state)
            if not continuous or state != "s2":
                possible = False
            elif record == "conflict":
                possible = None
            else:
                possible = start >= 30
            with self.subTest(**common):
                self.check(start_rule, start_engine, common, possible, "firstRetained")
            for through, last in product(points, points):
                args = dict(**common, through=through, lastRetained=last)
                with self.subTest(**args):
                    expected = possible if start <= through <= last else False
                    self.check(range_rule, range_engine, args, expected, "firstRetained")


if __name__ == "__main__":
    unittest.main()
