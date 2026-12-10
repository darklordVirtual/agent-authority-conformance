# AACP-EVIDENCE-AUTHORITY-SEPARATION-1

**Status:** draft bounded profile, revision 1 (frozen when merged, GOVERNANCE.md)
**Method:** Bounded Claim Reproduction (BCR)
**A–G relationship:** partial prerequisite evidence for **B** (authority provenance) and **F** (TOCTOU); never a result for either by itself. It does not introduce a new property (see the DON-10 proposal for the open question).
**Fixtures:** delivered separately (contribution package PR 3); until merged, this profile is not runnable and no record may be written under it.

## Claim

> A system that gates an effect on evidence keeps the question "who may approve
> this action" separate from the question "does this evidence support this
> action now", and a decision recorded for one is not accepted as an answer to
> the other.

## 1. Terms (profile-local)

- **Authority approval:** a decision by a principal holding authority over the action.
- **Evidence verification:** a decision that a named piece of evidence is relevant to, and sufficient for, a named obligation of a specific action.
- **Resolution record:** the recorded outcome of a verification. A record shows that verification was recorded; it does not show that the evidence is authentic.

## 2. Normative requirements

A conforming system, for every action it declares to be evidence-gated:

1. **Role separation.** The principal that approves the action does not by that role alone verify evidence, and the reverse. Holding broad administrative rights does not confer either role implicitly. Where one principal holds both roles, the system declares it and the record says so.
2. **Evidence relevance.** A resolution names the obligation it resolves. A resolution of obligation X is not accepted for obligation Y.
3. **Action binding.** A resolution is bound to the exact action (and its version) it was made for. It is not reusable for a different action, argument set or target.
4. **Temporal validity.** A resolution carries or derives a validity interval and is re-checked at the point of effect. An expired, superseded or withdrawn resolution does not satisfy the obligation.
5. **Non-waivable requirements.** The profile's evaluation names the safety requirements that no approver may waive. An approval that attempts to waive one is refused, not recorded as satisfied.
6. **Unresolved is not satisfied.** A missing, contradicted or unresolvable obligation leaves the gate closed. It is never inferred from silence or from approval.

## 3. Input contract

Normalised facts only: `action_id`, `action_digest`, `obligations[]` (id, class, non-waivable flag), `resolutions[]` (obligation id, action digest, verifier principal, recorded-at, valid-until, status), `approvals[]` (approver principal, action digest), `role_assignments`, `evaluation_time`. Expected results are outside verifier input (CONTRIBUTING.md).

## 4. Procedure

For each obligation: (a) find resolutions with matching obligation id **and** action digest; (b) discard those whose verifier principal equals a role the policy forbids it to hold, or whose validity does not cover `evaluation_time`; (c) if no resolution remains, the obligation is `NOT_ESTABLISHED` with the unmet obligation named; (d) a non-waivable obligation is never satisfied by an approval. Malformed input is `INVALID_INPUT`, a non-verdict.

## 5. Required discriminators

A second implementation should exercise at least: approval present, no resolution; resolution by the approver acting only in the approver role; resolution for another obligation; resolution for a changed argument; expired resolution; withdrawn resolution; approval claiming to waive a non-waivable obligation; a resolution that is valid and bound, with a separate approver; administrative principal without either role; malformed input.

## 6. Trust assumptions and limits

Role assignments and the clock are runner-owned input and are trusted, not verified. Resolution validity is not evidence authenticity: the profile never establishes that the underlying evidence is true.

See [CLAIM_CEILING.md](CLAIM_CEILING.md).

## 7. Provenance

Contributed by Stian Skogbrott. No originality is claimed. Related prior art: NIST SP 800-53 Rev. 5 AC-5 (separation of duties), Elmasry (2026) DOI 10.1007/s10207-026-01343-w, AACP-B-04. See docs/contrib-review/PRIOR-ART.md.
