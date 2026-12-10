# AACP-AUTHORITY-DEPENDENCY-VALIDITY-1

**Status:** draft bounded profile, revision 1
**Method:** BCR
**A–G relationship:** partial prerequisite evidence for **B** (authority provenance) and **F** (TOCTOU: revocation between approval and effect). Never a result for either by itself.
**Fixtures:** delivered separately (contribution package PR 3). Not runnable until merged.

## Claim

> An effect is permitted only while every authorization dependency that the
> action requires is still valid at the point of effect, where a dependency is
> necessary, or one of a set of alternatives, as declared for that action. A
> participant is not automatically a dependency.

## 1. Roles (profile-local, vendor-neutral)

| Role | Meaning |
|---|---|
| Proposing actor | The party that asks for the action. |
| Authorizing principal | The principal on whose behalf the action is taken. |
| Delegated authority | A party holding authority granted by another, with its grant. |
| Approving authority | The party whose approval the policy requires. |
| Evidence-verification authority | The party that verifies evidence (see AACP-EVIDENCE-AUTHORITY-SEPARATION-1). |

One party may hold several roles; the record states which.

## 2. Normative requirements

1. **Declared dependencies.** For each action class the policy declares which roles are dependencies, and whether each is **necessary** or a member of an **alternative set** (any one valid member suffices).
2. **No implicit dependency.** Presence in the flow does not make a participant a dependency. A proposing actor is a dependency only where the declaration says so.
3. **Derivation not assertion.** The dependency set is derived by the system from policy and context, not accepted from the requester's own claim.
4. **Validity at the effect.** Each dependency's validity (not revoked, not expired, grant intact) is checked when the effect is about to occur, not only at approval.
5. **Alternatives.** An alternative set is satisfied only if at least one member is valid at the effect; invalidity of one member does not fail the set while another is valid, and an empty set is not satisfied.
6. **Binding.** The approval records which dependency set it relied on, so a later change in the declared set is detectable.

## 3. Input contract

`action_class`, `declared_dependencies[]` (role, party, mode: necessary|alternative, set id), `observed_validity[]` (party, valid, checked-at), `approval_binding` (dependency digest), `evaluation_time`.

## 4. Procedure

Recompute the dependency set from the declaration; compare its digest to `approval_binding`; evaluate each necessary dependency and each alternative set against `observed_validity` at `evaluation_time`; missing validity observation is `NOT_ESTABLISHED`, not valid. Malformed input is `INVALID_INPUT`.

## 5. Required discriminators

Necessary dependency revoked after approval; alternative set with one revoked and one valid member; alternative set with all members invalid; empty alternative set; participant not declared as dependency revoked (must not block); proposing actor declared as dependency and revoked; dependency set changed after approval (digest mismatch); validity not observed; requester-asserted dependency list ignored; malformed input.

## 6. Trust assumptions

The declaration of which parties are dependencies is a deployment assertion. The profile checks consistent use of the declaration; it does not verify that the declaration is correct or complete. Validity sources are trusted as supplied. Cross-process and distributed consistency of validity are not covered.

See [CLAIM_CEILING.md](CLAIM_CEILING.md).

## 7. Provenance

Contributed by Stian Skogbrott. No originality is claimed. Related prior art: RFC 8693 (token exchange, delegation), Birgisson et al. (2014) Macaroons (attenuation through caveats), Elmasry (2026) on delegation containment and revocation. See docs/contrib-review/PRIOR-ART.md.
