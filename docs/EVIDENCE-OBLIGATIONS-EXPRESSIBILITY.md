# Can existing AACP records express evidence obligations? (DON-06 evaluation)

**Status:** evaluation, no schema change proposed in this revision. Reviewed schema: `schema/assessment-v0.2.schema.json` at revision 2a963ec1.

| Need | Existing field | Verdict |
|---|---|---|
| Claim | `properties[]` row per A–G property; BCR `claim` | expressible |
| Accepted evidence | evidence tiers RESOLVED/REPORTED/NONE (SPECIFICATION §4) with resolvable reference | expressible |
| Unresolved obligations | `unmet_obligation` in verifier output (VANTAGE profiles); `UNTESTED`/`NOT_ESTABLISHED` v0.2 | expressible in verifier output; not a field of the assessment schema |
| Observation scope | `scope.process_model`, `scope.deployment_model`, `scope.external_effects` | partially expressible; no field naming *what was observed from where* |
| Residual assumptions | `scope.trust_assumptions`, `scope.explicit_non_claims` | expressible |
| Claim ceiling | BCR record `claim_ceiling[]`; profile `CLAIM_CEILING.md` | expressible in BCR; not in the v0.2 assessment schema |
| Evidence stage (decision … effect) | none | **not expressible**; carried today only in free text |

**Finding.** Six of eight needs are covered by reusing existing fields. Two gaps remain: a typed *evidence stage* and a typed *observation scope/vantage*. Any proposal must be additive and optional so frozen v0.1/v0.2 records keep validating, and must not carry a score. Whether to add them is a maintainer decision; this document proposes none until reviewed.
