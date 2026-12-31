"""Run separate synthetic failure rules against a small set of contrasts."""

import argparse
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse


FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
PINS = {
    "bound-incidence": "c4506380a0113bfaf841260f887a17f95be036b5c2676f2907cb0cf9b609ec1e",
    "distinguish-timeout": "1f687017dc7da84c1c44f9d9278b29fb34868ee34afc27a90f9b1276019758de",
    "duplicate-possible": "7c46ea0946ebebb9e34f4011b23650928282e9209d92899c66d16f6092689a9b",
    "recover-checkpoint": "89c158d750fc8b1f7803771c0e6f7c70491cbe69c438ef773971f467ccfbf604",
    "replay-range": "369de8a80ea9682819178ebd6aeebad24ca48a951f425efc9d3ab56953b9f788",
}
SCOPE = "Synthetic examples only. No incident, diagnosis, recovery instruction or rate."


def reader(name):
    if VERSION != "1.1.1":
        raise DataError("requires Commons Engine 1.1.1")
    raw = (FIXTURES / name / "knowledge.json").read_bytes()
    if digest(raw) != PINS[name]:
        raise DataError(f"changed fixture for {name}")
    return Engine(parse(raw))


def contrast(name, question, inputs, changes):
    engine = reader(name)
    initial = dict(id="premise", **inputs)
    rows = []
    for label, change in [("reference", {}), *changes]:
        args = {**initial, **change}
        result = engine.run(name, **args)
        rows.append(dict(label=label, inputs=args, result=result))
    return dict(question=question, operation=name, fixture_sha256=PINS[name], rows=rows)


def replay(start, through, last, *, gap=False, incompatible=False):
    common = dict(start=start, continuous=not gap, state="s3" if incompatible else "s2")
    interval = dict(**common, through=through, lastRetained=last)
    return [
        contrast("recover-checkpoint", "Do the start, continuity and format pass?",
                 common, []),
        contrast("replay-range", "Does the entire nonempty interval fit?",
                 interval, []),
    ]


def examples():
    yield contrast(
        "distinguish-timeout", "Is there a unique outcome for this attempt after tick 8?",
        dict(attempt="write-7", timedOut=True, eventTick=9, committed=True, rejected=False),
        [
            ("rejected instead", dict(committed=False, rejected=True)),
            ("no outcome", dict(committed=False)),
            ("both outcomes", dict(rejected=True)),
            ("different attempt", dict(attempt="write-8")),
            ("at deadline", dict(eventTick=8)),
            ("disputed deadline", dict(id="conflict")),
        ],
    )
    yield contrast(
        "duplicate-possible", "Assuming commit, is a duplicate effect possible on retry?",
        dict(replyLost=True, sameKey=True, delay=59),
        [
            ("at expiry", dict(delay=60)),
            ("no matching key", dict(sameKey=False)),
            ("no lost reply", dict(delay=60, replyLost=False)),
            ("disputed retention", dict(id="conflict")),
        ],
    )
    base = dict(start=35, continuous=True, state="s2")
    common = [
        ("first retained event", dict(start=30)),
        ("start too early", dict(start=29)),
        ("gap", dict(continuous=False)),
        ("different state format", dict(state="s3")),
        ("disputed first event", dict(id="conflict")),
    ]
    yield contrast("recover-checkpoint", "Do the start, continuity and format pass?",
                   base, common)
    yield contrast(
        "replay-range", "Does the entire nonempty interval fit?",
        dict(**base, through=38, lastRetained=37),
        [
            ("retain one more event", dict(lastRetained=38)),
            ("single event", dict(through=35, lastRetained=35)),
            ("reversed bounds", dict(through=34)),
            *[(label, dict(lastRetained=38, **changes)) for label, changes in common],
        ],
    )
    yield contrast(
        "bound-incidence", "Is the example count eligible for a denominator check?",
        dict(cohort="queue-east", start=10, end=17, exposed=40, affected=0,
             complete=True, distinct=True),
        [
            ("one affected", dict(affected=1)),
            ("no exposure", dict(exposed=0)),
            ("too many affected", dict(affected=41)),
            ("other cohort", dict(cohort="queue-west")),
            ("missing interval", dict(complete=False)),
            ("repeat counts", dict(distinct=False)),
            ("disputed cohort", dict(id="conflict")),
        ],
    )


def describe(group):
    print(f"\n{group['operation']}  {group['question']}")
    reference = group["rows"][0]["inputs"]
    for row in group["rows"]:
        result = row["result"]
        edits = [f"{k}={v}" for k, v in row["inputs"].items()
                 if row["label"] == "reference" or reference[k] != v]
        value = {True: "yes", False: "no", None: "withheld"}[result["value"]]
        print(f"  {row['label']}  {value} ({result['status']})  {', '.join(edits)}")


def position(text):
    if not (text.isascii() and text.isdecimal() and len(text) <= 9):
        raise argparse.ArgumentTypeError("use one to nine decimal digits")
    return int(text)


def main():
    cli = argparse.ArgumentParser(description=SCOPE, allow_abbrev=False)
    cli.add_argument("--json", action="store_true", help="include identities and full traces")
    cli.add_argument("--range", dest="span", type=position, nargs=3,
                     metavar=("START", "THROUGH", "LAST"), action="append",
                     help="compare both replay tests with inclusive synthetic positions")
    cli.add_argument("--gap", action="store_true", help="break log continuity with --range")
    cli.add_argument("--incompatible", action="store_true", help="change state format with --range")
    args = cli.parse_args()
    if args.span and len(args.span) != 1:
        cli.error("supply only one range")
    if not args.span and (args.gap or args.incompatible):
        cli.error("log options require --range")
    try:
        groups = (replay(*args.span[0], gap=args.gap, incompatible=args.incompatible)
                  if args.span else list(examples()))
    except (DataError, OSError) as error:
        cli.error(str(error))
    if args.json:
        sys.stdout.buffer.write(encode(dict(scope=SCOPE, comparisons=groups)))
    else:
        print(SCOPE)
        for group in groups:
            describe(group)


if __name__ == "__main__":
    main()
