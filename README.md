# Failure Index

Failure Index is intended to classify how software can fail and what consequences are possible. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for duplicate-possible, recover-checkpoint, distinguish-timeout, bound-incidence, replay-range. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

## How can we check the source lists?

[Reproduce the first study inventory](research/study.md) for one year
of monthly availability reports and one recovery test directory. Check
which inputs match. Keep mentions, original events, test definitions
and observed runs separate.

## Do three accounts describe three failures?

[Screen a local incident inventory](research/catalog.md). Group duplicate
accounts by original event, failure mode and recovery branch. Keep the
fault experiment separate and inspect why the accounts still disagree.
The example is fictional. The tool makes no admission or incidence claim.

## Did the timed-out write commit?

A late rejection and a late commit both tell us how the attempt ended.
Only the commit supplies the first premise of the duplicate check.
[Reconstruct one synthetic timeout](examples/attempt.md) and see how
the answer changes when a report is missing, the key expires or the
log ends before the requested event.

## Try the replay check

A reader asks for events 35 to 38. The log starts at 30 but stops
at 37. [Compare the two checks](examples/README.md) and see what
changes when the last event arrives. The same offline example
separates an observed symptom, a possible duplicate and a count
with no usable denominator. All inputs are synthetic.

## Purpose

Classify how software can fail and what consequences are possible. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown.

The checkpoint example checks the first retained position. Use the separate range check to verify that the log reaches the last requested event. See [the new cases](fixtures/replay-range/cases.json).

## Information coverage

The intended inventory includes: Failure mechanisms, enabling conditions, symptoms, likely consequence pathways, mitigations and evidence distinguishing causes from correlations. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes incident analyses, reproducible fault studies, standards and verified postmortems.

## Examples

These are illustrative modeling examples, not qualified research findings:

- Duplicate submission and data loss are distinct failure mechanisms with different consequences.
- A possible retry failure does not establish that a named product suffers it or that it occurs at a known rate.

## Scope limits

Describe possible modes and consequences. Exclude occurrence rates, scenario predictions and live vulnerability feeds.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. Verify the protected checks against each candidate before relying on them.

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Failure Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
