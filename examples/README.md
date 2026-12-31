# Can the reader replay the whole interval?

A checkpoint refers to the position where replay should start. The
synthetic log retains events from position 30. Ask for positions 35
through 38, inclusive, when the last retained event is 37.

From the repository root, use Python 3.12 with the pinned
[Commons Engine 1.1.1 checkout](https://github.com/software-commons/commons-engine/tree/a86b40ced8a6c064b47033a14bcfcbd16f16a35f)
on `PYTHONPATH` as in [the replay instructions](../ADOPTION.md#records-and-replay).
No index download or service is needed.

```sh
python -B examples/contrasts.py --range 35 38 37
python -B examples/contrasts.py --range 35 38 38
python -B examples/contrasts.py --range 35 38 38 --gap
```

| Last retained | Log | Start check | Full interval |
| ---: | --- | --- | --- |
| 37 | continuous | yes | no |
| 38 | continuous | yes | yes |
| 38 | interrupted | no | no |

The start check sees only the requested start, continuity and state
format. The interval check also requires a nonempty request and an
end within the log. Try `--range 35 35 35` for a single event.
Switch from the matching format s2 to s3 with `--incompatible`.
Positions use one to nine unsigned decimal digits. The tool passes
inverted intervals through so you can see the negative result.

Each check uses its own fixture with an independent identity. The two
examples share invented input values for comparison. Neither establishes
that any real log is complete, recoverable or safe to replay.

## What a yes means

```sh
python -B examples/contrasts.py
python -B examples/contrasts.py --json
```

Read each question separately. Each row shows changes from its own
reference. The JSON includes every input, the fixture file digest
and the full engine response with its identity and evidence trace.

- A timeout can be classified when exactly one outcome arrives after
  the deadline for that attempt. A late rejection and a late commit
  both pass that test. Neither explains why the reply was late.
- The duplicate example assumes a commit. It asks about a possible
  duplicate after reply loss. With a matching key, the retention
  interval excludes delay 60. A rejection from the other example
  supplies no commit premise.
- The denominator example accepts zero affected among 40 exposed
  requests. It rejects zero exposure, incomplete observation and
  repeated counting. It checks declared conditions only and never
  calculates an incidence rate.

A disputed premise appears as `withheld (conflicting)` with a null
value. Every boolean answer is unqualified and applies only to its
question. Exit 0 means the examples ran, including any negative or
withheld answers. Exit 2 covers invalid options or a failed fixture
check. The pins detect changed bytes and do not establish trust.
