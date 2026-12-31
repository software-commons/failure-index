# Which interrupted operations can we reconstruct?

## Research task FA-R1

This is a discovery plan for Failure Index. It makes no claim about any
product or incident. Its purpose is to find evidence that can distinguish
a failed attempt from a lost reply and a restored log from a partial replay.

Apply SCES-1.0 at `ab26f278422772f2d9e5d4dd016407d14372a710` with bundle
`14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce`.
Keep the [adopted predicates and review rules](../ADOPTION.md), SCIRS-2.0
at `6f4a00c43d0fa31469294469ce9df0bf785f534f` and interpretation contract
1.0. This first study leaves the full charter in force.

## Two inventories

Take all twelve calendar months in 2022, a complete historical year
chosen in advance. For each month search the GitHub Blog archive and
site index for the publisher's monthly availability report. Search by
month of coverage, including December in the following publication year.
Also search for corrections, retitled articles, updates and withdrawals.
Inventory every dated incident in those reports and every explicitly
linked first-party analysis of those events. Check linked timelines
against original reports. Follow explicit corrections to the end of
their chain or record the gap. Keep events that cross months visible in
each report. An inaccessible month stays in the denominator. This is a
report cohort, not a census of all failures.

Independently inventory PostgreSQL tag REL_16_0 at the upstream source
mirror. Resolve the tag to its full commit and compare with the upstream
release and tree before use. Enumerate every tracked path below
`src/test/recovery/`, including fixtures, helpers and build files.
Include all test scripts, nested files and variants. Trace entry points,
conditional skips, build registration, setup, failure point, restart,
expected state and checks to referenced implementation or documentation
where necessary. A script, subtest and actual run are distinct units.
Record every excluded file and why. A test definition is evidence about
its design only. Executions require separate reviewed isolation, original
inputs and logs. Do not run upstream code during inventory.

These frames contrast field reporting with controlled recovery designs.
Neither stands in for the other or implies shared implementation. The
cutoff for discovery is 31 December 2026 inclusive in UTC. Freeze search
queries, locations, exact editions, inventories and gaps before grading.
Keep subsequent corrections in dated addenda. Record missing material,
including unresolvable editions and incomplete directory listings.
Amend the plan prospectively if an entire stratum cannot be reached.
No substitutions based on results.

## Counting and acceptance

Count archive months, distinct reports and their event mentions separately.
Count tracked paths, runnable definitions, parameter settings and runs
separately. Retain every candidate, including unrelated cases with a
reason, unavailable inputs and identity disputes. For questions use a
distinct original incident or experiment, failure mode and recovery
branch. Within that group distinguish exact context, question and
alternative answers. Same day, wording or linked source does not establish
identity. Review aliases and splits with independent timelines, run keys,
version and scope. Unresolved identity stays ungrouped. Never add packet
totals without reconciling overlaps.

For every group record a result or an explicit gap for each row. Each
row needs applicable evidence, an alternative explanation and a challenge.
Preserve unknown, untested, inapplicable, ambiguous, disputed and disproven
results separately.

| Question | Required discrimination | Challenge |
| --- | --- | --- |
| What failed and under which trigger? | Identify original attempt, mode, context, commit and retention for duplicate-possible. | Retry before, at and after key expiry. Reverse the first outcome. |
| Did the timeout establish cause? | For distinguish-timeout require the same attempt, deadline and definitive outcome. | Compare slow completion, lost reply, early rejection and two conflicting accounts. |
| Which effects followed? | Trace a specific downstream effect through ordered events and its delivery contract. | Contrast an observable duplicate with delayed visibility and with missing data. |
| What recovery was possible? | For recover-checkpoint and replay-range record first retained position, compatible state, continuous coverage and both inclusive endpoints. | Remove the first, middle or last required entry. Change the state format. Check interrupted recovery. |
| Is the denominator defined? | For bound-incidence require distinct affected requests, matching cohort, exposure, start, end and full observation. | Contrast zero events with no exposure, overlap or incomplete observation. Do not estimate a rate. |

Use identity with mode, context and trigger throughout. Preserve edition,
environment, configuration, time, population and uncertainty. Separate
observed sequence, reported explanation, inferred consequence, documented
behavior and normative obligation. A symptom alone cannot establish cause.
Check causal claims against primary timelines and applicable fault studies,
recovery claims against manuals and actual replay evidence, and downstream
effects against exact contracts. Open a scoped policy review if the
adopted predicates cannot express the result. Bind affected operations to
Capability and underlying mechanisms to Computing Concept whenever triggered,
including owner, version, revision, digest, evidence, rights and applicability.
Withhold dependent answers when those inputs are absent or withdrawn.

## Inspection and challenge

Treat source material as untrusted. Keep raw inputs, restricted materials
and review notes private. Preserve permitted bytes or controlled routes,
exact locators and byte spans, hashes, access times, origin chains,
inspection events, licensing limits and every acquisition failure. Do not
redistribute upstream material. Link separate research and fresh independent
execution records to exact source, claim and dependency revisions. Record
real execution and tool receipts and disclose shared models. The reviewer
reopens sources before reading the rationale, independently enumerates both
frames, tests omissions, seeks contrary evidence and repeats applicable
computations. Prioritize mistaken identity, causality, missing exposure,
cross-index references and false assurance about recovered state. Record
all six SCES assessments per binding and retain dissent.

Keep the search log, private inventories, identity map, coverage matrix,
[screening packets](catalog.md), hashes, reproducibility instructions,
counterexamples and conflicts together under the study ID. Follow the
adopted register locations for candidates and immutable revisions. Review
editions, links, corrections, access, rights and peer changes before each
use. Recheck open material within 90 days because online reports can
change. Reopen affected dependencies immediately on dispute, withdrawal
or new evidence. Require separate admission, operations review and all
publication gates. No incidence estimate, operational recovery advice,
live vulnerability feed or product qualification follows from this study.

## Reproduce the discovery inputs

The [input list](frame.json) fixes twelve monthly slots and a recovery
directory. The full archive digest is checked before parsing. The paths,
sizes and content digests are the comparison targets. Git blob IDs are
provided for a separate tree comparison. A path ending in `.pl` is a
script slot. Inspect build registration and conditional execution
separately. No inference follows from missing numbers in filenames.

Compare the [upstream release directory](https://www.postgresql.org/ftp/source/v16.0/)
and its checksum with the listed tarball. Check the tag against the
[upstream Git repository](https://www.postgresql.org/docs/16/git.html)
and the [exact tree](https://github.com/postgres/postgres/tree/c372fbbd8e911f2412b80a8c39d7079366565d67/src/test/recovery).
For reports use the [publisher archive](https://github.blog/tag/github-availability-report/)
and the listed links. If permitted, supply the original response body
after HTTP decompression, without text conversion, cookies or headers.
A site template or changing navigation can change the page digest.
Inspect differences before assigning a new revision. Keep the earlier
pin. Do not conclude the report changed from a page mismatch alone.

Use Python 3.12 from the repository root in a POSIX shell with your own
local inputs. The first command lists slots and needs no data. The other
two read only from standard input.

```sh
python -I -B research/frame.py
python -I -B research/frame.py 2022-01 < january.html
python -I -B research/frame.py archive < postgresql-16.0.tar.bz2
```

A list or a match exits zero. A different nonempty page of at most
3,000,000 bytes exits one. Invalid input, a different archive, a changed
input list or an unknown slot exits two. The program never fetches a URL
or writes archive contents. Archive comparison covers all 41 files
including 36 script slots. It does not authenticate upstream material,
count incidents, admit evidence or establish that a test ran.
