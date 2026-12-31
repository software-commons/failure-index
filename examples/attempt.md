# Did the timed-out write commit?

In [the sample](attempt.json), the client timed out at tick 8. A separate
report for the same operation and attempt records a commit at tick 9.
The original reply was lost. The proposed repeat uses the same key at
delay 60, exactly when the example's retention window ends.

Use the [pinned Python 3.12 and Commons Engine 1.1.1 setup](../ADOPTION.md#records-and-replay)
from the repository root. The client runs offline and reads only invented
inputs. Keep actual logs, keys and customer details out of these examples.

```sh
python -B -m examples.attempt
python -B -m examples.attempt --json examples/attempt.json
python -B -m examples.attempt - < examples/attempt.json
```

The outcome is `committed` and the duplicate is `possible`. The separate
replay check fails because event 38 is missing. None of these answers
establishes why the client timed out, whether a duplicate occurred, how
often it occurs or whether a retry or replay is safe.

## Change one assumption

Save a copy as `trial.json` and run `python -B -m examples.attempt trial.json`.
Start each row from the original sample.

| Change | What to look for |
| --- | --- |
| Set the event result to `rejected` | The timeout check still returns true. The duplicate check is inapplicable. |
| Use an empty `outcomes` list | The outcome is unknown. No commit can be assumed from silence. |
| Add a rejection for the same operation and attempt | The reports conflict. Neither report wins by list order. |
| Change the event tick to 8 | The report falls outside the strict late window. |
| Set `reply` to `"unknown"` | A timeout alone does not establish a lost reply. |
| Change the retry operation to `post-43` | The comparison is inapplicable even with the same key. |
| Set the delay to 59 | The matching key remains inside the window. This condition fails. |
| Set the key to `absent` and retention to `conflict` | The raw duplicate rule returns true with conflicting evidence. The client withholds its conclusion. |
| Set `lastRetained` to 38 | The replay interval fits. The duplicate answer stays the same. |

## Request format

Supply a UTF-8 JSON object up to 16,384 bytes. All fields in the sample
are required. Use `null` for a whole `retry` or `replay` question to omit it.
Unknown fields and duplicate keys are errors. Tokens use one to 48 ASCII
letters, digits, periods, underscores or hyphens. Ticks, delay and log
positions are integers from 0 through 999,999,999.

* `operation` is an invented token for one logical write, including its
  target and intended effect. Equality is exact and case-sensitive. The
  client cannot verify the caller's grouping.
* The timed-out attempt is always `write-7`. Supply up to 32 `outcomes`.
  Each contains operation and attempt tokens, a report `tick` and a
  `result` of `committed` or `rejected`. The client excludes reports outside
  the pair and keeps their zero-based indexes. Opposing results conflict.
  More than one matching report of the same result is ambiguous, even
  when the reports are identical. Only a single matching report reaches
  the timeout rule.
* `reply` describes the original reply separately from the outcome
  reports. Choose `lost`, `received`, `unknown` or `conflicting`.
* The hypothetical retry needs the same operation token. Use `null` when
  that token is unknown. The key comparison is `same`, `different`,
  `absent`, `unknown` or `conflicting`. Both `different` and `absent` count
  as no matching key. Delay is elapsed ticks from the modeled commit to
  the repeat, or `null` when unknown. The client uses no clock.
* `replay` compares the start and the full inclusive interval independently
  of the write. Supply the three positions, a boolean for continuity and
  a state format token. The synthetic log starts at 30 and uses `s2`.
* `deadline`, `retention` and `firstRetained` each select a fixture record.
  Choose `premise` for the example assumption or `conflict` to dispute it.

## Read the result

The client reports the first obstacle for each question. A failed condition
does not rule out other mechanisms. The duplicate rule runs only for a
unique late commit, matching operation, confirmed reply loss, known key
comparison and known delay. The two log checks cannot establish that
reapplying an event preserves the original effect.

Keep the original request bytes alongside `--json` output. The report
includes their SHA-256, the parsed request, excluded indexes, decisions
and reasons. Each executed check includes the fixture file digest, exact
inputs and full engine response. An unasked or blocked question may have
no engine call. A decisive raw boolean can coexist with an unresolved
field. The client withholds the affected conclusion and retains the raw
value, status and trace.

This is an unqualified client example. The file pins detect changes.
They provide no evidence approval, research finding or authority to act.
Exit 0 includes negative, unknown and withheld findings. Exit 2 reports
a request, file or reader validation error. Run `python -B -m unittest
discover -s tests -v` to replay the client and rule checks.
