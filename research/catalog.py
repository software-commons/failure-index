"""Screen a local inventory of incident and fault-study leads. No evidence admission."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import re
import sys

from commons_engine import VERSION, digest, encode, parse

SCHEMA = "failure-catalog/1"
LIMIT = 1024 * 1024
SOURCE = {"id", "revision", "sha256", "published", "withdrawn"}
LEAD = {"id", "source", "revision", "locator", "found", "kind", "unit", "mode",
        "branch", "context", "aspect", "question", "answer"}
ANSWERS = ("yes", "no", "unknown", "untested", "inapplicable")
GROUP = ("kind", "unit", "mode", "branch")
QUESTION = ("context", "aspect", "question")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value, pattern, name):
    require(type(value) is str and re.fullmatch(pattern, value), "Invalid " + name)


def day(value):
    text(value, "[0-9]{4}-[0-9]{2}-[0-9]{2}", "calendar day")
    date.fromisoformat(value)


def validate(packet):
    require(type(packet) is dict and set(packet) == {"schema", "synthetic", "cutoff", "sources", "leads"},
            "Expected schema, synthetic, cutoff, sources and leads")
    require(packet["schema"] == SCHEMA and type(packet["synthetic"]) is bool,
            "Expected failure-catalog/1 and a Boolean synthetic flag")
    day(packet["cutoff"])
    for name, fields in (("sources", SOURCE), ("leads", LEAD)):
        rows = packet[name]
        require(type(rows) is list and len(rows) <= 1024, "Expected up to 1024 " + name)
        for row in rows:
            require(type(row) is dict and set(row) == fields, "Unexpected fields in " + name)
            text(row["id"], "[0-9a-f]{32}", "ID")
            require(type(row["revision"]) is int and 1 <= row["revision"] <= 999999,
                    "Expected a positive source revision up to 999999")
    sources = {}
    for row in packet["sources"]:
        ref = row["id"], row["revision"]
        require(ref not in sources, "Repeated source revision")
        sources[ref] = row
        if row["sha256"] is not None:
            text(row["sha256"], "[0-9a-f]{64}", "source digest")
        for key in ("published", "withdrawn"):
            if row[key] is not None:
                day(row[key])
        if row["published"] and row["withdrawn"]:
            require(row["published"] <= row["withdrawn"], "Withdrawal before publication")
    seen = set()
    for row in packet["leads"]:
        require(row["id"] not in seen, "Repeated lead ID")
        seen.add(row["id"])
        text(row["source"], "[0-9a-f]{32}", "source ID")
        require((row["source"], row["revision"]) in sources, "Missing source revision")
        day(row["found"])
        if row["unit"] is not None:
            text(row["unit"], "[0-9a-f]{32}", "original unit ID")
        for key in ("locator", "mode", "branch", "context", "question"):
            text(row[key], "[a-z0-9][a-z0-9.-]{0,63}", key)
        require(row["kind"] in ("incident", "experiment"), "Invalid unit kind")
        require(row["aspect"] in ("cause", "effect", "recovery"), "Invalid aspect")
        require(row["answer"] in ANSWERS, "Invalid answer")
    return sources


def holds(row, source, cutoff):
    if row["found"] > cutoff:
        yield "later-discovery"
    if source["published"] is None:
        yield "undated"
    elif source["published"] > cutoff:
        yield "later-edition"
    if source["withdrawn"] and source["withdrawn"] <= cutoff:
        yield "withdrawn"
    if source["sha256"] is None:
        yield "missing-digest"
    if row["unit"] is None:
        yield "unlinked"


def screen(packet, expected=None):
    """Keep positions, including minority positions, within the exact question."""
    require(VERSION == "1.1.1", "Use Commons Engine 1.1.1")
    sources = validate(packet)
    leads = sorted(packet["leads"], key=lambda row: row["id"])
    normalized = dict(packet, sources=[sources[ref] for ref in sorted(sources)], leads=leads)
    raw = encode(normalized)
    require(len(raw) <= LIMIT, "Normalized packet exceeds 1 MiB")
    pin = digest(raw)
    require(expected is None or expected == pin, "Inventory digest mismatch")

    held = {}
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in leads:
        reasons = list(holds(row, sources[row["source"], row["revision"]], packet["cutoff"]))
        if reasons:
            held[row["id"]] = reasons
        else:
            unit = tuple(row[k] for k in GROUP)
            question = tuple(row[k] for k in QUESTION)
            groups[unit][question][row["answer"]].append(row["id"])

    inventory = []
    conflicts = 0
    for key, questions in sorted(groups.items()):
        positions = []
        for scope, answers in sorted(questions.items()):
            opposed = "yes" in answers and "no" in answers
            conflicts += opposed
            positions.append(dict(zip(QUESTION, scope), positions=dict(answers), opposed=opposed))
        inventory.append(dict(zip(GROUP, key), questions=positions))
    counts = dict(sources=len(sources), leads=len(leads), held=len(held),
                  grouped=len(leads) - len(held), groups=len(inventory),
                  by_kind=dict(Counter(key[0] for key in groups)), opposed_questions=conflicts)
    return dict(schema=SCHEMA, synthetic=packet["synthetic"], cutoff=packet["cutoff"],
                input_sha256=pin, counts=counts, held=held, groups=inventory,
                qualification=None, published=False)


def example():
    """Return invented metadata only. The source pins identify dummy tokens."""
    def identifier(i):
        return f"{i:032x}"

    def source(i):
        return dict(id=identifier(i), revision=1, published="2000-01-04", withdrawn=None,
                    sha256=digest(encode(["fictional", i])))

    sources = [source(i) for i in (1, 2, 3, 4)]
    sources[-1]["withdrawn"] = "2000-01-06"

    def lead(i, document, answer, **changes):
        row = dict(id=identifier(i), source=identifier(document), revision=1, locator="section-2",
                   found="2000-01-04", kind="incident", unit=identifier(100), mode="missing-reply",
                   branch="retry", context="one-worker", aspect="effect", question="duplicate",
                   answer=answer)
        return dict(row, **changes)

    leads = [
        lead(10, 1, "yes"), lead(11, 2, "yes"), lead(12, 3, "no"),
        lead(13, 3, "unknown", aspect="cause", question="interrupted-link"),
        lead(14, 3, "untested", branch="replay", aspect="recovery", question="restored"),
        lead(15, 2, "no", kind="experiment"),
        lead(16, 4, "inapplicable", unit=None),
        lead(17, 1, "no", found="2000-01-07", context="two-workers"),
    ]
    return dict(schema=SCHEMA, synthetic=True, cutoff="2000-01-06", sources=sources, leads=leads)


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choice = cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("file", type=Path, nargs="?")
    choice.add_argument("--example", action="count", help="emit the fictional input packet")
    cli.add_argument("--expect", action="append", help="require the previously recorded normalized input SHA-256")
    args = cli.parse_args()
    try:
        if args.example:
            require(args.example == 1, "Supply --example only once")
            require(args.expect is None, "--expect requires an input file")
            output = example()
        else:
            require(args.expect is None or len(args.expect) == 1, "Supply --expect only once")
            require(args.file.is_file(), "Supply a regular file")
            with args.file.open("rb") as stream:
                raw = stream.read(LIMIT + 1)
            require(len(raw) <= LIMIT, "Input exceeds 1 MiB")
            output = screen(parse(raw), args.expect[0] if args.expect else None)
    except (OSError, ValueError) as exc:
        cli.error(str(exc))
    sys.stdout.buffer.write(encode(output))


if __name__ == "__main__":
    main()
