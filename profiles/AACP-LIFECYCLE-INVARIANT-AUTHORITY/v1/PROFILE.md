# AACP-LIFECYCLE-INVARIANT-AUTHORITY-1

**Status:** draft bounded profile, revision 1
**Method:** BCR
**A–G relationship:** composes existing evidence for **A, B, C, F** across lifecycle stages. Adds no property and no new control. Credit remains per property.
**Fixtures:** delivered separately (PR 3). Not runnable until merged.

## Claim

> For one action, the authority conditions that justified the decision are
> re-established, not assumed, at each later stage: decision, approval,
> issuance, execution and effect.

## 1. Stage map to existing AACP material

This profile reuses existing semantics and does not redefine them.

| Stage | Question | Existing coverage |
|---|---|---|
| Decision | was the principal entitled to ask | B (SPECIFICATION §2.B); AACP-B-01, B-03 |
| Approval | did the approver hold authority and evaluate it | B; AACP-B-04; A-04 (freshness binding) |
| Issuance | is the artifact bound to the exact call | C (§2.C); AACP-C-01, C-02 |
| Execution | do approved conditions still hold at dispatch | F (§2.F); AACP-F-01, F-02, F-03; A-02 (revocation fails closed); A-01 |
| Effect | was the real effect checked | G (§2.G); AACP-G-01, G-02 (outside this profile's claim) |

## 2. What this profile adds

Only a **cross-stage consistency obligation**: the identity of the action and of the authority basis (principal, dependency set, policy revision) recorded at decision is the same one checked at each later stage. A stage that re-evaluates against a different action digest or policy revision than the one approved is `NOT_ESTABLISHED`.

## 3. Overlap analysis

TOCTOU, expiry and revocation semantics are **owned by F and A-02/F-03** and are referenced, never restated. If this profile and F disagree, F governs. Revocation of dependencies is defined in AACP-AUTHORITY-DEPENDENCY-VALIDITY-1.

## 4. Input contract and procedure

Input: per-stage records (`stage`, `action_digest`, `policy_revision`, `authority_basis_digest`, `checked_at`). Procedure: all present stages must carry identical digests and revision; a stage whose check is absent is `NOT_ESTABLISHED` for that stage (never FAIL, per CONTRIBUTING.md); stage order must be monotone in time. Malformed input is `INVALID_INPUT`.

## 5. Required discriminators

Digest change between approval and execution; policy revision change after approval; missing execution-stage check; out-of-order timestamps; effect stage absent (stays unclaimed, not failed); fully consistent record.

## 6. Limits

See [CLAIM_CEILING.md](CLAIM_CEILING.md). Provenance: contributed by Stian Skogbrott; no originality claimed.
