# Failure Index review proposal

The [charter](README.md) defines the scope. This first adoption has no predecessor selection.
Require protection of main, observed SCES validation and Domain fixtures jobs and authenticated
review of gate changes before substantive research. Terms for original material remain open.
This proposal establishes no external facts or product qualification.

## Scientific review

Reproducible fault studies and incident reports isolating cause, effect and recovery conditions are the starting points. Check exact editions and corrections.
Scope predicates to the dimensions in [the manifest](sces/adoption.json).
Documented claims require official documentation. Limit normative claims to governing
text and reported claims to the original study. Derive results from exact qualified
premises. Retain failed and disputed cases and seek independent counterevidence.

Compare a lost acknowledgement after commit with a rejected request before commit. Consider late duplicates and interrupted recovery separately from incidence.

## Proposed operations

- [duplicate-possible](fixtures/duplicate-possible/knowledge.json) — For a committed first attempt with a lost reply, retry can duplicate an effect when the retry key is missing or its exclusive retention window has elapsed. The conflict case disputes `retention`.
- [recover-checkpoint](fixtures/recover-checkpoint/knowledge.json) — A retained checkpoint can support replay only with a continuous log covering the required start and a compatible state format. The conflict case disputes `firstRetained`.
- [distinguish-timeout](fixtures/distinguish-timeout/knowledge.json) — A timed-out attempt can be classified when the same attempt has exactly one definitive outcome after the deadline. Missing or conflicting events leave the cause open. The conflict case disputes `deadline`.
- [bound-incidence](fixtures/bound-incidence/knowledge.json) — Check whether a failure count has a usable denominator. Require distinct affected requests in the same exposed cohort during the complete observation window. A zero count is admissible. The conflict case disputes `cohort`.
- [replay-range](fixtures/replay-range/knowledge.json) — Check a nonempty range of event positions against a continuous retained log. Both endpoints are inclusive. The state format must match the retained checkpoint. The conflict case disputes `firstRetained`.

The supported state models a premise inside a synthetic fixture only.
Source is SHA-256 of the compact, sorted JSON array containing the records array
and the sole operation definition, without a trailing newline. Recheck each premise
on correction, new edition, dispute, expiry or withdrawal.

## External scope

- Capability (C) for affected operations.
- Computing Concept (C) for underlying mechanisms.

R applies to the named combined output. C applies only when its condition is invoked.
Check the owner, edition, record revision, digest, rights, evidence and applicability
before using a peer. Missing or withdrawn premises withhold the dependent conclusion.

## Records and replay

Allocate opaque lowercase UUIDs without hyphens once. Use registry/entities/SHARD/ID.json
with the first two characters as SHARD. Retain prior IDs and directed changes.
Record leads in registry/candidates/, cutoffs and dispositions in registry/coverage/current.json
and immutable snapshots in registry/coverage/snapshots/. Store domain schemas in schemas/domain/,
plans in research/, SCES revisions in sces/records/ and permitted bytes in sces/artifacts/.

Use SCES at the [protected baseline](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710)
and the [SCIRS standard](https://github.com/software-commons/.github/tree/6f4a00c43d0fa31469294469ce9df0bf785f534f).
Use Python 3.12 with pinned SCES requirements and Commons Engine 1.1.1 at
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f`. With POLICY and STANDARD pointing to those checkouts
and BASE_SHA set to the trusted parent, run these commands in a POSIX shell.

```sh
python -I -B "$POLICY/tools/sces/validate.py" --repo . --base "$BASE_SHA" --repository software-commons/failure-index
python -B -m unittest discover -s tests -v
for p in fixtures/*/; do
  python -B "$STANDARD/tools/qualification/knowledge.py" "$p" "${p}cases.json" --fixture
done
```

For a real selection freeze the source in an earlier commit, bind the exact report to
the protected knowledge workflow and replace the bootstrap restriction with active
selection verification. Require separate research, independent review and release
authority. Keep prior reports and reader pins available for historical replay.
