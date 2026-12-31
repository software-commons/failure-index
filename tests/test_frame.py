"""Discovery and comparison only. No live access or external code."""

import io
import tarfile
import unittest
from unittest.mock import patch

from research import frame


def sample(extra=None):
    buf = io.BytesIO()
    files = []
    with tarfile.open(mode="w:bz2", fileobj=buf) as archive:
        for name in ["src/t/one.pl", "src/notes", "other/t/two.pl"]:
            entry = tarfile.TarInfo(name)
            data = name.encode()
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
            if name.startswith("src/"):
                files.append(dict(path=name[4:], size=len(data), sha256=frame.digest(data)))
        if extra:
            archive.addfile(extra)
    data = buf.getvalue()
    return dict(files=files, prefix="src/", size=len(data), sha256=frame.digest(data)), data


class InventoryTests(unittest.TestCase):
    def test_fixed_population(self):
        result = frame.inspect([], None)
        self.assertEqual(result["months"], [f"2022-{m:02d}" for m in range(1, 13)])
        self.assertEqual(len(set(result["paths"])), 41)
        self.assertEqual(sum(p.endswith(".pl") for p in result["paths"]), 36)
        self.assertIn("t/cp_history_files", result["paths"])
        self.assertIsNone(result["compared"])
        self.assertFalse(result["admitted"])

    def test_manifest_change(self):
        with patch.object(frame.Path, "read_bytes", return_value=b"{}"):
            with self.assertRaises(ValueError):
                frame.inspect([], None)

    def test_slots_are_distinct(self):
        f = frame.frame()
        f["monthly_reports"][0]["page_sha256"] = frame.digest(b"one")
        with patch.object(frame, "frame", return_value=f):
            for month, data, match in [
                ("2022-01", b"one", True),
                ("2022-02", b"one", False),
                ("2022-01", b"one\n", False),
            ]:
                result = frame.inspect([month], io.BytesIO(data))
                self.assertIs(result["matches"], match)
                self.assertFalse(result["admitted"])

    def test_do_not_consume_input_on_usage_error(self):
        for args in [["2022-1"], ["2023-01"], ["archive", "archive"], ["--help"]]:
            with self.assertRaises(ValueError):
                frame.inspect(args, None)

    def test_page_limits(self):
        for size in [0, frame.PAGE_LIMIT + 1]:
            with self.assertRaises(ValueError):
                frame.inspect(["2022-12"], io.BytesIO(b"x" * size))
        self.assertFalse(frame.inspect(["2022-12"], io.BytesIO(b"x" * frame.PAGE_LIMIT))["matches"])

    def test_directory_scope(self):
        plan, data = sample()
        self.assertEqual(frame.recovery(plan, data), {"files": 2, "scripts": 1})

    def test_check_whole_input_before_parsing(self):
        plan, data = sample()
        with patch.object(frame.tarfile, "open", side_effect=AssertionError):
            for bad in [data[:-1], data + b"x", b"x" + data[1:]]:
                with self.assertRaises(ValueError):
                    frame.recovery(plan, bad)

    def test_members_and_lengths_must_match(self):
        plan, data = sample()
        a, b = plan["files"]
        for files in [[a], [a, b, a], [a, dict(b, size=0)], [a, dict(b, sha256="a" * 64)]]:
            with self.assertRaises(ValueError):
                frame.recovery(dict(plan, files=files), data)

    def test_duplicate_member_or_link(self):
        link = tarfile.TarInfo("src/extra")
        link.type = tarfile.SYMTYPE
        link.linkname = "notes"
        for extra in [tarfile.TarInfo("src/notes"), link]:
            plan, data = sample(extra)
            with self.assertRaises(ValueError):
                frame.recovery(plan, data)
