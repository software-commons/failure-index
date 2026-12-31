"""Exercise the offline client's decisions and preserve its reader traces."""

from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from commons_engine import DataError, digest, encode, parse
from examples import attempt


class AttemptTests(unittest.TestCase):
    def setUp(self):
        self.data = parse(attempt.SAMPLE.read_bytes())
        self.event = self.data["outcomes"][0]
        self.data["replay"] = None

    def assess(self, expected, duplicate, *operations):
        raw = encode(self.data)
        report = attempt.reconstruct(raw)
        self.assertEqual(report["request_sha256"], digest(raw))
        self.assertEqual(report["request"], self.data)
        self.assertEqual(report["outcome"]["state"], expected)
        self.assertEqual(report["duplicate"]["state"], duplicate)
        self.assertFalse(report["qualified"])
        for key in ("cause", "duplicate_observed", "incidence"):
            self.assertEqual(report[key], "unknown")
        self.assertEqual([check["operation"] for check in report["checks"]], list(operations))
        for check in report["checks"]:
            result = check["result"]
            self.assertEqual(result["input_sha256"], digest(encode(check["inputs"])))
            self.assertIsNone(result["identity"]["approval"])
            self.assertEqual(check["fixture_sha256"], attempt.PINS[check["operation"]])
            self.assertTrue(result["trace"])
        return report

    def test_late_rejection_is_classifiable_but_cannot_supply_commit(self):
        self.event["result"] = "rejected"
        review = self.assess("rejected", "inapplicable", "distinguish-timeout")
        self.assertIs(review["checks"][0]["result"]["value"], True)
        self.data["outcomes"] = []
        self.assess("unknown", "withheld")

    def test_matching_is_exact_and_order_independent(self):
        other = [dict(self.event, operation="POST-42", result="rejected"),
                 dict(self.event, attempt="write-8", result="rejected")]
        self.data["outcomes"] = other
        self.assertEqual(self.assess("unknown", "withheld")["excluded_outcomes"], [0, 1])
        other.append(self.event)
        for indexes in [[0, 1], [1, 2]]:
            answer = self.assess("committed", "possible", "distinguish-timeout", "duplicate-possible")
            self.assertEqual(answer["excluded_outcomes"], indexes)
            other.reverse()
        other.append(dict(self.event))
        self.assess("ambiguous", "withheld")
        other.append(dict(self.event, tick=10, result="rejected"))
        self.assess("conflicting", "withheld")
        other.reverse()
        self.assess("conflicting", "withheld")

    def test_deadline_and_reply_loss_are_independent(self):
        self.data["deadline"] = "conflict"
        self.assess("withheld", "withheld", "distinguish-timeout")
        self.data["deadline"] = "premise"
        self.event["tick"] = 8
        self.assess("outside-window", "withheld", "distinguish-timeout")
        self.event["tick"] = 9
        for reply, expected in [("unknown", "unknown"), ("received", "inapplicable"),
                                ("conflicting", "conflicting")]:
            self.data["reply"] = reply
            self.assess("committed", expected, "distinguish-timeout")

    def test_missing_or_unrelated_retry(self):
        for changes, expected in [({"operation": None}, "unknown"),
                                  ({"operation": "post-43"}, "inapplicable"),
                                  ({"delay": None}, "unknown"), ({"key": "unknown"}, "unknown"),
                                  ({"key": "conflicting"}, "conflicting")]:
            with patch.dict(self.data["retry"], changes):
                self.assess("committed", expected, "distinguish-timeout")
        self.data["retry"] = None
        self.assess("committed", "unasked", "distinguish-timeout")

    def test_expiry_and_decisive_conflicts(self):
        for key in ("same", "absent", "different"):
            for delay in (0, 59, 60):
                self.data["retry"].update(key=key, delay=delay, retention="premise")
                expected = "condition-failed" if key == "same" and delay < 60 else "possible"
                self.assess("committed", expected, "distinguish-timeout", "duplicate-possible")
                self.data["retry"]["retention"] = "conflict"
                review = self.assess("committed", "withheld", "distinguish-timeout", "duplicate-possible")
                result = review["checks"][-1]["result"]
                self.assertIs(result["value"], None if key == "same" else True)
                self.assertEqual(result["status"], "conflicting")
                self.assertEqual(result["unknown"], [{"id": "conflict", "field": "retention"}])

    def test_alternative_never_changes_retry(self):
        self.data = parse(attempt.SAMPLE.read_bytes())
        self.data["outcomes"] = []
        for changes, expected in [({}, "condition-failed"), ({"lastRetained": 38}, "fits"),
                                  ({"through": 34}, "condition-failed"),
                                  ({"through": 35, "continuous": False}, "condition-failed"),
                                  ({"through": 35, "state": "s3"}, "condition-failed"),
                                  ({"firstRetained": "conflict"}, "withheld")]:
            with patch.dict(self.data["replay"], changes):
                report = self.assess("unknown", "withheld", "recover-checkpoint", "replay-range")
                self.assertEqual(report["replay"]["state"], expected)

    def test_strict_input_and_fixture_checks(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":1.2}', b'\xff', b"x" * (attempt.LIMIT + 1)):
            with self.assertRaises(DataError):
                attempt.reconstruct(raw)
        for obj, changes in [(self.data, dict(qualified=True)), (self.data, dict(outcomes=[self.event]*33)),
                             (self.event, dict(tick=False)), (self.event, dict(tick=-1)),
                             (self.event, dict(attempt="")), (self.event, dict(result="lost")),
                             (self.data, dict(reply=None)), (self.data["retry"], dict(delay=10**9)),
                             (self.data["retry"], dict(key=True)), (self.data, dict(replay={}))]:
            with patch.dict(obj, changes), self.assertRaises(DataError):
                attempt.reconstruct(encode(self.data))
        for name in ("distinguish-timeout", "duplicate-possible", "recover-checkpoint", "replay-range"):
            with patch.dict(attempt.PINS, {name: "0" * 64}), self.assertRaises(DataError):
                attempt.reconstruct(attempt.SAMPLE.read_bytes())

    def test_cli(self):
        def cli(raw):
            return subprocess.run([sys.executable, "-B", "-m", "examples.attempt", "--json", "-"],
                                  cwd=Path(__file__).resolve().parents[1],
                                  input=raw, capture_output=True, timeout=10)

        raw = attempt.SAMPLE.read_bytes()
        result = cli(raw)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, encode(attempt.reconstruct(raw)))
        self.assertEqual(cli(raw).stdout, result.stdout)
        bad = cli(b"{}")
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(bad.stdout, b"")
