# How many different failures were reported?

Three accounts describe the same missed reply after a retry. Two say a
duplicate occurred. One says it did not. The fault experiment also reports
no duplicate. Should the three accounts count as three incidents? Does the
experiment settle the disagreement?

## Reproduce the example

From the repository root with [Commons Engine 1.1.1](../ADOPTION.md#records-and-replay)
on the Python path, use a new filename in a private workspace. In a shell
with UTF-8 redirection, run

```sh
python -B -m research.catalog --example > invented.json
python -B -m research.catalog invented.json
python -B -m research.catalog invented.json --expect ed924fe181da4e99710c11b70c5ca14072c5198b244084e80b05e6729a90cbf3
```

Supply `--example` or a filename. With a file, `--expect` is optional.
Repeated options are rejected even when the digests match.

The example contains eight invented leads and four invented source
revisions. Each digest identifies a fictional token. No source was
acquired. Six leads form three groups on 6 January 2000.

| Original unit and branch | Question | Result to investigate |
| --- | --- | --- |
| Incident, retry | Duplicate effect | Both answers remain. Two reports cannot outvote one. |
| Same incident, retry | Interrupted link as cause | Unknown. A missing reply alone cannot settle this. |
| Same incident, replay | Restored by replay | Untested. A second branch counts separately. |
| Experiment, retry | Duplicate effect | The separate experiment says no. Its scope differs. |

The fourth document was withdrawn on the cutoff day. Its lead also lacks
an original unit. A later discovery concerns two workers. Move the cutoff
to 7 January and run again without the old pin. The late lead joins the
incident retry group under a separate context. The original disagreement
remains. Repeat with the old pin to see the changed packet refused.

## Prospective screening rule

Prepare separate, dated inventories of the chosen incident archive and
fault-study catalogue. Declare search routes, editions, exclusions and
unavailable material before screening. Use only permitted metadata. Keep
source materials, assignments, citation mappings, identity decisions and
review records with the private study. The tool reads one local packet,
never follows locators and writes only the result to standard output.

A packet contains exactly these fields.

* `schema` is `failure-catalog/1`. `synthetic` is a Boolean declaring the
  input origin. Either value leaves publication false and qualification null.
* `cutoff` is the inclusive discovery day. Use Gregorian dates in UTC
  written as `YYYY-MM-DD` throughout. Supply one packet per cutoff.
* `sources` lists unique source revisions. Each has an opaque `id`,
  integer `revision` from 1 to 999999 and `sha256` for the referenced
  bytes. The digest is 64 lowercase hex characters or null if unavailable.
  Supply `published` for this edition, null if undated, and `withdrawn`
  for the first day it is withdrawn, null if no withdrawal is recorded.
  A replacement needs its own entry. Including it does not invalidate
  its predecessor.
* `leads` lists unique assertions. Assign each an `id`. Specify `source`
  and `revision` for its exact source, a `locator` token resolving to a
  particular passage in the study and the day `found` for this lead.
  A later discovery or publication, unknown publication date, withdrawal
  effective by the cutoff, missing digest or missing unit each holds this
  lead. Keep all reasons. A dangling source reference invalidates the packet.
  Assign a new lead ID for a changed assertion. Preserve the original packet.

For each lead, also provide the following two keys as fields on that lead.

| Key | Fields and meaning |
| --- | --- |
| Group | `kind` is `incident` or `experiment`. Use the same `unit` ID for reports tied to one original event or run within that kind. Use null pending linkage. Assign `mode` for the failure mode and `branch` for the recovery alternative. |
| Question within a group | Set `context` to the exact applicability conditions, `aspect` to `cause`, `effect` or `recovery` and `question` to one precisely defined proposition. Use distinct tokens when editions, triggers, modalities or circumstances differ. |

Set `answer` to `yes`, `no`, `unknown`, `untested` or `inapplicable`.
The inventory preserves the lead IDs per position. Only opposing yes and
no answers to the same question in the same group set `opposed`. A false
flag leaves all other conflicts and uncertainties for human inspection.
Neither repetition nor a matching digest establishes independent authority.

Use 32 lowercase hexadecimal characters for every ID, including source
references. Follow [the allocation rules](../ADOPTION.md#records-and-replay).
Use 1 to 64 lowercase ASCII letters, digits, periods or hyphens for locator,
mode, branch, context and question tokens, beginning with a letter or digit.
The tool checks shape and references. It cannot verify identities, source
bytes, independence, authenticity, permissions or the truth of an answer.

## Preserve the inputs

Keep the packet alongside the report. `input_sha256` covers the entire
packet, including held leads and unused sources, normalized with sources
sorted by ID and revision, leads by ID and the Engine's canonical JSON
encoding. Whitespace and list order do not change that digest. Recheck
with `--expect` using a pin retained separately. Missing or extra fields,
duplicate keys or IDs, invalid dates and pin mismatches fail with exit 2.
Each list allows up to 1,024 entries. Both input and normalized bytes must
fit in 1 MiB. These are per-run limits. A group can span files, so adding
counts from separate packets can double count it.

Counts describe the supplied metadata only. A group is a subject for
review, with no inferred occurrence, incidence, causal finding, recovery
instruction or corpus completeness. The program does not allocate registry
records or perform a [scientific review](../ADOPTION.md#scientific-review).
Revisit the inventory on corrections, disputes, withdrawals or changes in
identity, scope, methods, rights, access or governing rules.
