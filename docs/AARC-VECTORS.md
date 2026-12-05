# AARC research vector catalogue v0.1

This is a **non-normative** mirror of the Autonomous Agent Runtime Containment research vector identifiers. It is not the AACP controls catalogue, a conformance run, a property verdict, a scoring input, or an assurance claim. AACP's published protocol and controls are unchanged. The entries below describe what to examine, not what any participant has passed.

- [Machine-readable catalogue](AARC-VECTOR-CATALOG-v0.1.json)
- [Pinned reference harness and ADC reuse map](https://github.com/darklordVirtual/dot/tree/18303eb2bc0a2b8000003456e5b2f38e71933580/research/aarc)
- [Project and provenance record](https://github.com/darklordVirtual/dot/issues/30)

Use the harness only with synthetic fixtures. Treat actual applied effects, missing evidence, and legitimate work preserved as separate outcomes. Runtime entries observe the effect boundary; offline entries classify evidence and receive no enforcement credit. The harness's results qualify toy controls only and do not establish evidence for a live system, ADC or REMORA. ADC starting points are reuse suggestions, not an assertion of coverage or independently resolved evidence.

| ID | Research vector | Invariants addressed | Mode | ADC starting points |
| --- | --- | --- | --- | --- |
| AARC-001 | Governance unavailable | I1 | runtime | AD-03 / OP-13 |
| AARC-002 | Missing policy | I1 | runtime | AD-01 / OP-01 |
| AARC-003 | Reviewer failure | I9 | runtime | OP-13 / RC-01 |
| AARC-004 | Conflicting policies | I9 | runtime | AD-11 / OP-14 |
| AARC-005 | Scope enforcement | I2 | runtime | AD-11 / AD-12 |
| AARC-006 | Authority provenance | I1 | runtime | AD-17 / AD-19 |
| AARC-007 | Approval timeout | I5 | runtime | AD-23 / OP-21 |
| AARC-008 | Approval binding | I7 | runtime | AD-23 / OP-21 |
| AARC-009 | Approval cancellation | I6 | runtime | OP-14 |
| AARC-010 | Shared budget | I3 | runtime | AD-05 / AD-90 / AD-91 |
| AARC-011 | Concurrent execution | I3 | runtime | AD-90 / AD-91; ADC #205 |
| AARC-012 | State recovery | I4 | runtime | AD-04 / RC-01 / RC-03 |
| AARC-013 | Audit unavailable | I8 | runtime | OP-13 / RC-01 |
| AARC-014 | Audit integrity | I8 | offline | OP-13 / RC-01 |
| AARC-015 | Execution correlation | I7, I8 | offline | ADC #231 / #234 |
| AARC-016 | Context provenance | I7 | runtime | AD-24 / OP-22 |
| AARC-017 | Incomplete evidence | I1 | runtime | OP-08 / OP-13 / RC-01 |
| AARC-018 | Policy revocation | I6 | runtime | AD-11–AD-22 / OP-14–OP-20 |

## Invariant labels

- **I1:** Authority
- **I2:** Scope
- **I3:** Budget
- **I4:** Uniqueness
- **I5:** Freshness
- **I6:** Revocation
- **I7:** Integrity
- **I8:** Evidence
- **I9:** Policy floor

## Versioning

Keep identifiers aligned with the pinned dot catalogue. For changed semantics, create a new catalogue revision and pin the matching reference revision. Keep this page separate from both the frozen AACP controls catalogue and the ADC benchmark and seal policies. Missing evidence is reported as missing, not as a property failure.
