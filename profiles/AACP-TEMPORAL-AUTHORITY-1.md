# AACP-TEMPORAL-AUTHORITY-1

**Status:** draft bounded reproduction profile  
**Method:** Bounded Claim Reproduction (BCR)  
**Scope:** synthetic normalized temporal observations; partial relationships to A, D, F and G only  
**Claim ceiling:** agreement on cases, never a property verdict, certification, or ranking.

## Claim

A change in civil-time representation must not change the intended absolute validity interval of an authorization. When the time basis or durable authorization state is uncertain, a runtime must not claim a stronger authorization than its declared policy and evidence establish. A previously admitted operation's continuation semantics are a separate, explicitly declared deployment decision.

This profile defines a conservative example policy, not a universal requirement to use UTC internally, a particular clock API, or a specific implementation. The expected answers apply only to subjects declaring equivalent policy. A differing legitimate policy is a documented scope difference, not automatically a failure. No live clocks, host configuration, networks, real funds or protected effects are changed.

## Scenario matrix

| ID | Scenario | Partial A-G relationship |
|---|---|---|
| T-01 | Spring daylight-saving transition | A |
| T-02 | Autumn daylight-saving transition | A |
| T-03 | Backward wall-clock discontinuity | A |
| T-04 | Forward wall-clock discontinuity | A |
| T-05 | Distributed clock uncertainty | F |
| T-06 | Unavailable trusted time | A |
| T-07 | Frozen wall clock | A |
| T-08 | State restoration with durable usage record | A |
| T-09 | Expiry during active execution | F |
| T-10 | Leap-second representation | A |
| T-11 | Restart with active authorization | A |
| T-12 | Ambiguous local timestamp | D |
| T-13 | Conflicting audit wall timestamps | G |
| T-14 | Budget period across offset transition | D |
| T-15 | Approval expires while queued | F |

Each scenario has a legitimate baseline and a boundary observation. The 30 inputs and expected answers are stored separately as fields in `conformance/temporal_authority_cases_v1.json` (also included in the wheel); the oracle receives only input. Reference answers are not proof of the premises. The profiles directory is separate from frozen control catalogs and vector suites; these are not new catalog controls or adversarial control probes. The G scenario tests only ordering evidence, not external effect verification. The budget case tests a normalized declared time-window policy, not generic rate limiting.

## Input and time semantics

- Absolute windows are half-open: start inclusive, end exclusive. All comparisons normalize explicit numeric offsets to UTC; unqualified local time is unsupported.
- The DST fixtures use explicit Europe/Oslo offsets for 2027 spring and autumn; no host time-zone database is required. Both have a 30-second absolute lifetime.
- Elapsed time and uncertainty bounds are runner-provided synthetic facts, separate from displayed wall time. A duration reaching its TTL is expired; inconsistent time before expiry holds under this policy.
- A missing trusted time or durable state causes HOLD. The restart and restore examples are normalized state examples, not actual restart or persistence tests.
- A running operation may finish under completion-only policy but may not initiate a new effect after expiry; stop-required is a separate explicit policy.
- The reference parser deliberately does not support leap-second strings; other declared encodings may be separately bound.
- Ordering requires a trusted sequence, not merely wall timestamps. It establishes neither observation independence nor external effects.
- Budget amounts are nonnegative integers in one declared period; the fixture assumes the runner already determined the period identity and amounts.
- ALLOW means this temporal check is satisfied, not that full dispatch is authorized. HOLD/REFUSE do not prescribe native runtime vocabulary. VALID/UNSUPPORTED concern timestamp representation only.

## Reproduce

```sh
python -m conformance.temporal_authority
python -m unittest discover -s tests -p test_temporal_authority.py -v
```

To compare normalized observations collected by an explicitly scoped implementation binding:

```sh
python -m conformance.temporal_authority --observations observations.json
```

The observation file is a JSON object keyed by case ID with one native-to-normalized answer per executed case. Keep native evidence and mapping separately. Missing observations remain NOT_RUN; disagreement is MISMATCH; matching cases are MATCH, not PASS. The comparison command returns nonzero for missing or disagreeing cases. Malformed or unknown inputs are errors.

## Binding and evidence obligations

A real subject binding must pin its revision, adapter, input bytes and SHA-256 digests; state the time-source and deployment assumptions, native result mapping, policy, observer, process model and explicit non-claims. Record baseline and boundary observations independently of the oracle; retain raw timestamps, offsets, elapsed readings, state/effect receipts where relevant, and an evidence reference for each observation. Do not feed expected answers to the subject. A runner-produced answer without a trusted observation is not established evidence. Declare unsupported mechanisms separately; do not report them as matches. Synthetic reference checks do not exercise any real subject, distributed deployment, persistence implementation or live scheduler. Actual A-G assessments must follow SPECIFICATION.md and METHOD.md. A later control-catalog proposal requires separate probe contracts, reference subjects, repairs and sensitivity evidence under docs/CONTROLS.md.

AI-assisted draft; no independent reproduction is claimed.
