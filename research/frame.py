"""List the FA-R1 source slots or compare one input from standard input."""

import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile


PIN = "de46d96199265d7d2493f01bccd98a76fc4dc6699d53505bfd39c209d856f054"
PAGE_LIMIT = 3_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frame():
    data = Path(__file__).with_name("frame.json").read_bytes()
    if digest(data) != PIN:
        raise ValueError("changed frame")
    return json.loads(data)


def recovery(plan, data):
    # Verify the entire archive before parsing it. Never extract into a directory.
    if len(data) != plan["size"] or digest(data) != plan["sha256"]:
        raise ValueError("archive mismatch")
    prefix = plan["prefix"]
    actual = {}
    with tarfile.open(mode="r|bz2", fileobj=io.BytesIO(data)) as tar:
        for entry in tar:
            if not entry.name.startswith(prefix) or entry.isdir():
                continue
            path = entry.name[len(prefix):]
            if not entry.isfile() or path in actual:
                raise ValueError("unexpected entry")
            with tar.extractfile(entry) as handle:
                content = handle.read()
            actual[path] = (len(content), digest(content))

    expected = {f["path"]: (f["size"], f["sha256"]) for f in plan["files"]}
    if len(expected) != len(plan["files"]) or actual != expected:
        raise ValueError("directory mismatch")
    return {"files": len(actual), "scripts": sum(p.endswith(".pl") for p in actual)}


def inspect(args, stream):
    plan = frame()
    months = {row["month"]: row["page_sha256"] for row in plan["monthly_reports"]}
    release = plan["recovery"]
    result = {"study": plan["study"], "frame_sha256": PIN, "admitted": False}
    if not args:
        return dict(result, months=sorted(months), tag=release["tag"],
                    paths=[f["path"] for f in release["files"]], compared=None)
    if len(args) != 1:
        raise ValueError("one slot at a time")
    slot = args[0]
    if slot == "archive":
        counts = recovery(release, stream.read(release["size"] + 1))
        return dict(result, compared=slot, matches=True, **counts)
    if slot not in months:
        raise ValueError("unknown slot")
    page = stream.read(PAGE_LIMIT + 1)
    if not page or len(page) > PAGE_LIMIT:
        raise ValueError("invalid page size")
    return dict(result, compared=slot, matches=digest(page) == months[slot])


def main():
    try:
        result = inspect(sys.argv[1:], sys.stdin.buffer)
    except (OSError, ValueError, EOFError, tarfile.TarError):
        print("Check the frame, input bytes and chosen slot.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 1 if result.get("matches") is False else 0


if __name__ == "__main__":
    raise SystemExit(main())
