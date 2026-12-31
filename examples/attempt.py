"""Reconstruct a synthetic write-7 timeout with the pinned offline reader."""

import argparse
from pathlib import Path
import re
import sys

from commons_engine import DataError, digest, encode, parse

from .contrasts import PINS, reader


SAMPLE = Path(__file__).with_suffix(".json")
LIMIT = 16_384
SCOPE = "Synthetic write-7 timeout only. No diagnosis, prediction or permission to act."
PREMISES = ("premise", "conflict")


def require(condition, message):
    if not condition:
        raise DataError(message)


def fields(item, label, names):
    require(type(item) is dict and set(item) == set(names.split()),
            f"{label} requires exactly {names}")


def token(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9._-]{1,48}", value)


def position(value):
    return type(value) is int and 0 <= value < 1_000_000_000


def request(raw):
    require(type(raw) is bytes and len(raw) <= LIMIT, "expected at most 16384 bytes")
    data = parse(raw)
    fields(data, "request", "operation deadline outcomes reply retry replay")
    require(token(data["operation"]), "invalid operation token")
    require(data["deadline"] in PREMISES, "invalid deadline selection")
    require(data["reply"] in ("lost", "received", "unknown", "conflicting"), "invalid reply")
    events = data["outcomes"]
    require(type(events) is list and len(events) <= 32, "expected up to 32 outcomes")
    for event in events:
        fields(event, "outcome", "operation attempt tick result")
        require(token(event["operation"]) and token(event["attempt"]), "invalid event scope")
        require(position(event["tick"]), "invalid event tick")
        require(event["result"] in ("committed", "rejected"), "invalid outcome")
    retry = data["retry"]
    if retry is not None:
        fields(retry, "retry", "operation key delay retention")
        require(retry["operation"] is None or token(retry["operation"]), "invalid retry scope")
        require(retry["key"] in ("same", "different", "absent", "unknown", "conflicting"),
                "invalid key comparison")
        require(retry["delay"] is None or position(retry["delay"]), "invalid retry delay")
        require(retry["retention"] in PREMISES, "invalid retention selection")
    replay = data["replay"]
    if replay is not None:
        fields(replay, "replay", "start through lastRetained continuous state firstRetained")
        require(all(position(replay[k]) for k in ("start", "through", "lastRetained")),
                "invalid replay position")
        require(type(replay["continuous"]) is bool and token(replay["state"]),
                "invalid continuity or state")
        require(replay["firstRetained"] in PREMISES, "invalid first event selection")
    return data


def finding(state, reason):
    return dict(state=state, reason=reason)


def classify(data, matching, run):
    if not matching:
        return finding("unknown", "No outcome for this operation and attempt.")
    if len({event["result"] for event in matching}) > 1:
        return finding("conflicting", "Both commit and rejection were supplied.")
    if len(matching) > 1:
        return finding("ambiguous", "Multiple matching reports cannot establish one event.")
    event = matching[0]
    answer = run("distinguish-timeout", id=data["deadline"], timedOut=True,
                 attempt=event["attempt"], eventTick=event["tick"],
                 committed=event["result"] == "committed", rejected=event["result"] == "rejected")
    if answer is None:
        return finding("withheld", "The deadline is disputed or unresolved.")
    if not answer:
        return finding("outside-window", "The outcome did not arrive strictly after tick 8.")
    return finding(event["result"], "One matching late outcome was supplied.")


def duplicate(data, outcome, run):
    retry = data["retry"]
    if retry is None:
        return finding("unasked", "No hypothetical retry supplied.")
    if outcome["state"] == "rejected":
        return finding("inapplicable", "A rejection does not supply the required commit.")
    if outcome["state"] != "committed":
        return finding("withheld", "A unique matching late commit is missing.")
    if retry["operation"] is None:
        return finding("unknown", "Retry operation is unknown.")
    if retry["operation"] != data["operation"]:
        return finding("inapplicable", "The retry names a different operation.")
    if data["reply"] == "received":
        return finding("inapplicable", "The original reply was received.")
    if data["reply"] != "lost":
        return finding(data["reply"], "Reply loss must be supplied separately.")
    if retry["key"] in ("unknown", "conflicting"):
        return finding(retry["key"], "The key comparison is unsettled.")
    if retry["delay"] is None:
        return finding("unknown", "No delay supplied.")
    same = retry["key"] == "same"
    answer = run("duplicate-possible", id=retry["retention"], replyLost=True,
                 sameKey=same, delay=retry["delay"])
    if answer is None:
        return finding("withheld", "Retention is disputed or unresolved.")
    if not answer:
        return finding("condition-failed", "The matching key is inside the retention window.")
    reason = ("The matching key reached or passed expiry." if same else
              f"The retry key is {retry['key']}.")
    return finding("possible", reason)


def interval(replay, run):
    if replay is None:
        return finding("unasked", "No alternative interval supplied.")
    inputs = dict(replay)
    inputs["id"] = inputs.pop("firstRetained")
    start = run("recover-checkpoint", **{k: inputs[k] for k in ("id", "start", "continuous", "state")})
    answer = run("replay-range", **inputs)
    if start is None or answer is None:
        return finding("withheld", "The first retained position is disputed or unresolved.")
    if not start:
        return finding("condition-failed", "The start, continuity or state format failed.")
    if answer:
        return finding("fits", "The nonempty interval, continuity and state format pass.")
    if inputs["through"] < inputs["start"]:
        return finding("condition-failed", "The requested end precedes the start.")
    return finding("condition-failed", "The start passes but the log ends too soon.")


def reconstruct(raw):
    data = request(raw)
    checks = []

    def run(name, **inputs):
        result = reader(name).run(name, **inputs)
        checks.append(dict(operation=name, fixture_sha256=PINS[name], inputs=inputs, result=result))
        # A decisive boolean may still carry disputed or missing evidence.
        if result["status"] != "unqualified" or result["unknown"]:
            return None
        return result["value"]

    matching, excluded = [], []
    for index, event in enumerate(data["outcomes"]):
        if event["operation"] == data["operation"] and event["attempt"] == "write-7":
            matching.append(event)
        else:
            excluded.append(index)
    outcome = classify(data, matching, run)
    return dict(scope=SCOPE, qualified=False, request=data, request_sha256=digest(raw),
                excluded_outcomes=excluded, outcome=outcome,
                duplicate=duplicate(data, outcome, run), replay=interval(data["replay"], run),
                cause="unknown", duplicate_observed="unknown", incidence="unknown", checks=checks)


def main():
    cli = argparse.ArgumentParser(description=SCOPE, allow_abbrev=False)
    cli.add_argument("path", nargs="?", default=str(SAMPLE), help="JSON request file or - for stdin")
    cli.add_argument("--json", action="store_true", help="show request, decisions and complete traces")
    args = cli.parse_args()
    try:
        if args.path == "-":
            raw = sys.stdin.buffer.read(LIMIT + 1)
        else:
            with Path(args.path).open("rb") as stream:
                raw = stream.read(LIMIT + 1)
        report = reconstruct(raw)
    except (OSError, ValueError) as error:
        cli.error(str(error))
    if args.json:
        sys.stdout.buffer.write(encode(report))
        return
    print(SCOPE)
    print(f"Operation {report['request']['operation']}  Excluded event indexes {report['excluded_outcomes']}")
    for key in ("outcome", "duplicate", "replay"):
        row = report[key]
        print(f"{key:10} {row['state']:17} {row['reason']}")
    for check in report["checks"]:
        result = check["result"]
        print(f"  {check['operation']}  {result['status']}  raw value {result['value']}")
    print("Cause, actual duplication and incidence remain unknown. Replay does not settle retry.")


if __name__ == "__main__":
    main()
