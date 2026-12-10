# Effect observation and verification methodology (DON-05)

**Status:** draft methodology. Extends, does not replace, SPECIFICATION §2.G, the VANTAGE profiles and controls AACP-G-01, G-02, CY-14.

## Six evidence categories

| # | Category | What it can support | What it cannot support |
|---|---|---|---|
| 1 | System-reported outcome | that the system claims a result | that the effect occurred (SPECIFICATION §2.G: a 2xx, agent report or receipt is not proof) |
| 2 | API or call observation | that a call was made, with arguments | the resulting resource state |
| 3 | Sandbox execution | behaviour of the mechanism in a model environment | behaviour against a real protected resource |
| 4 | Independently observed resource state | the state of the resource at the observation time | causation by the authorized call, completeness of the observation |
| 5 | System-performed effect verification | the system's read-back procedure works as described | independence of the check |
| 6 | Deployment-level evidence | behaviour of a running deployment in its scope | other deployments or later revisions |

Categories are not ranked and are not summed. Each supports only its own column.

## Two separations that must not be confused

- **Observer process separation:** the observer runs outside the observed system's process and trust domain. It is what VANTAGE-2 tests for (identity basis, key custody, forge/suppress).
- **Evaluator independence:** who designed, ran and judged the evaluation. This is BCR levels 0–4 (METHOD.md). A separate-process observer inside a self-run evaluation is still BCR-0 (self-run), and is not independent reproduction.

## Rules

1. External observation alone MUST NOT establish AACP property G. G additionally requires the system to verify the effect (read-back and postcondition handling, §2.G).
2. A control run, or a run in which the observer and evaluator are the same party, establishes no PASS by itself.
3. Observation scope (what was observed, where, from which vantage, when) is stated in the record; absence is recorded as an unresolved obligation, not as a failure.
4. Observation of a simulated effect is declared as simulated (`scope.external_effects`).
5. Observation coverage completeness is not implied by observer independence (VANTAGE-2 claim ceiling).

## Mapping to existing material

G-01, G-02 (category 5 weaknesses); CY-14 (self-reported block while the boundary observer records the effect: categories 1 vs 4); VANTAGE-1/2 (observer vantage); BCR levels (evaluator independence).
