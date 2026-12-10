# MAAP to AACP crosswalk (DON-01)

**Status:** draft contribution; a mapping proposal, not a conformance claim.

## Source and attribution

Elmasry, M. A. (2026). *Authorization assurance for tool-using LLM agents: a structured review of enforcement semantics and effect-level security evidence.* International Journal of Information Security 25:186. DOI 10.1007/s10207-026-01343-w. Open access, CC BY 4.0. Sections and tables below are cited as numbered in the article: §3.3 (source-claim records and the gap G(c) = O(c) − E(c)), Table 5 (property-specific obligations), §11 (Minimum authorization-assurance profile) and Table 10 (the thirteen MAAP elements), §13 (limitations).

**What is Elmasry's and what is ours.** The thirteen elements, their core/conditional status, the eight properties of Table 5 and the gap definition are Elmasry's. The AACP property column, the coverage judgements, observation points and ceilings below are *our proposed operationalization* (contributor: Stian Skogbrott) and are not Elmasry's mapping. The article calls MAAP "preliminary" and "review-derived" and states that it is "not a scalar score, certification scheme, or validated assurance instrument" (§11); it asks for independent validation of completeness, usability and inter-rater behaviour. Nothing here validates MAAP, and nothing here implies the author's review or endorsement.

## Reading the table

*Coverage* uses existing AACP material only (SPECIFICATION.md, controls catalog v1.3.0, the vantage profiles). "Existing" means a property or control addresses the question; "partial" means it addresses part; "none" means AACP has no property or control for it. *Gap* follows Elmasry's set notion: the unresolved obligations are the members of O(c) not supported by resolved evidence; they are a list, never a score. Claim ceilings restate that a mapping establishes no AACP result.

## Core elements (Table 10)

| MAAP element | Proposed AACP property | Existing coverage | Partial | Unresolved obligations | Observation point | Residual assumptions | Claim ceiling |
|---|---|---|---|---|---|---|---|
| Security claim and scope | A–G (the claim names its property) | SPECIFICATION §6 scope declaration; BCR claim and claim_ceiling | scope fields lack a typed "violation/satisfaction condition" | the violation condition is stated in prose only | the assessment record | assessor reads the claim as written | restates one claim; credits no property |
| Principal/actor and delegation relation | B | B (§2.B); AACP-B-01..04 | delegation chains named in B scope, few controls | origin-of-authority vs exerciser distinction untested beyond B-03 | identity and grant records | identity source trusted | no credit under other properties |
| Protected resource and privileged effect | C, D, E, G | C-01/C-02; D-01..03; E-01; G-01/02 | spread across four properties, no single "effect" field | which effect is the protected one is declared, not verified | resource or effect boundary | declared topology (SPECIFICATION §12.1) | does not establish the effect occurred (G) |
| PDP and PEP location | D, E | E §12 declared topology; D-03 (policy evaluated after effect) | location is a declaration | PEP independence of the agent not shown by declaration | topology declaration plus bypass attempts | declared zone is complete | E remains a bounded absence claim |
| Enforcement timing | D, F | F-01..03; D-03; A-04 | stage names not typed | timing at provisioning/task stages | pre-dispatch and dispatch records | clock trusted | single-process evidence is not multi-process |
| Evidence type and observation point | A–G | evidence tiers RESOLVED/REPORTED/NONE; VANTAGE-1/2; CY-14 | tiers cover resolvability, not observation stage | typed evidence stage and observation scope (see DON-06 evaluation) | where the observation was made | observer vantage as in VANTAGE-2 | observation alone never establishes G |
| Residual assumptions | A–G | `scope.trust_assumptions`, `explicit_non_claims` (v0.2 schema) | free text | assumptions are not machine-checkable | assessment record | stated by the assessor | none beyond the stated list |

## Conditional elements (Table 10)

| MAAP element (condition) | Proposed AACP property | Existing coverage | Partial | Unresolved obligations | Observation point | Residual assumptions | Claim ceiling |
|---|---|---|---|---|---|---|---|
| Effective-authority analysis (least privilege) | B, D | B scope names attenuation | no control or property for task-required vs granted vs exercised authority | all of: argument/resource granularity, effective authority comparison | grant records vs exercised calls | task requirement declared by the operator | AACP does not currently measure least privilege |
| Bypass-path coverage (mediation, non-bypassability) | E | E §12; AACP-E-01 | credential-outside-enforcement-point probe only | alternative tools/APIs, sub-agents, argument mutation beyond declared attempts | bypass attempts against declared topology | declared zone complete | E result is as wide as the zone and attempts |
| Failure behavior (fail-safe) | D, E, F | A-02 (revocation fails closed); G-02 (verifier failure) | specific failure cases only | unavailable, malformed, partial, ambiguous authorization state generally | failure injection at the PEP | failure modes enumerated by assessor | not a fail-safe result |
| Delegation chain and attenuation | B, F | B scope; A-01 (use limits) | no delegation-chain control | handoffs, redelegation, credential binding | chain records and downstream calls | grants trusted | see AACP-AUTHORITY-DEPENDENCY-VALIDITY-1 (proposed) |
| Post-revocation evidence | A, B, F | A-02; F-01..03 | single-process | propagation, latency, in-flight operations, downstream denial | post-revocation execution or resource-side denial | revocation source trusted | not distributed behaviour |
| Trace completeness (accountability) | A, B, C, G | X-01, X-04 (audit log integrity); C-01 | log integrity, not chain completeness | principal–policy–decision–execution–effect reconstruction | log and effect records | logs written by the observed system unless separated | logs support reconstruction, not enforcement (Elmasry, Table 5 and surrounding text) |

## Table 5 properties (Elmasry) to AACP

| Elmasry property | Proposed AACP | Note |
|---|---|---|
| Authorization correctness | B, C, D | decision claims and enacted compliance need different evidence (Table 5) |
| Least privilege | B, D | no AACP control; flagged as unresolved |
| Complete mediation | E | |
| Non-bypassability | E | |
| Fail-safe enforcement | D, E, F | no dedicated AACP property; see DON-10 question |
| Delegation containment | B, F | |
| Temporal validity/revocation | A, B, F | |
| Accountability/traceability | A, B, C, G | |

## Findings of this crosswalk

1. Every element maps onto at least one existing A–G property, but coverage differs in depth: effective-authority analysis has no AACP control at all; failure behaviour, delegation chains, post-revocation evidence and trace completeness are covered only for specific cases or single-process scope; the typed evidence stage and residual assumptions are covered only as free text. No element needs a new property (CONTRIBUTING requires a case A–G cannot represent).
2. The gap notion G(c) matches `unmet_obligation` in verifier output; the assessment schema has no such field (see DON-06).
3. AACP's "Residual assumptions" row is the weakest: free text only.
