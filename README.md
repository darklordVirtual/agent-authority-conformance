# Agent Authority Conformance Profiles (AACP)

> **Evidence before adjectives.** A vendor-neutral vocabulary for stating what an agent runtime has proven about authority and execution control, and what it has not.

**Status:** Draft v0.2 (opt-in; v0.1 preserved) · Run protocol v0.3 (draft) · Controls catalog v1.3.0 · Package `aacp-conformance` [0.3.0a1](https://github.com/darklordVirtual/agent-authority-conformance/releases/tag/v0.3.0a1) (alpha) · No aggregate score · Not a certification · Not a ranking

AACP is independent. It is not the LF Decentralized Trust *Agent Authority Conformance* lab, not a Federation authority and not a certification body. See [TERMINOLOGY.md](TERMINOLOGY.md#names).

## Why

*"The tool call was authorized"* bundles several independent questions. AACP separates them into seven properties, so an implementation can state exactly what it has demonstrated, what remains untested and what it deliberately does not claim. Each claim resolves to pinned evidence at a stated revision, and every result carries a claim ceiling.

Profiles are the unit of work: one bounded property with fixtures that would fail it. Results are recorded with Bounded Claim Reproduction ([METHOD.md](METHOD.md)): who ran what, against which bytes, and what the result does not establish. Governing principles: [CHARTER.md](CHARTER.md).

## The seven properties

| ID | Property | Core question |
|---|---|---|
| **A** | Receipt Integrity | Is the authorization artifact authentic, unmodified, valid and replay-bounded? |
| **B** | Authority Provenance | Who or what had authority to approve the action? |
| **C** | Exact-Call Integrity | Is authorization bound to the exact call that executes? |
| **D** | Semantic Authority | Was the action permitted in its real operational meaning? |
| **E** | Execution-Boundary Integrity | Can the protected effect be reached only through the governed path? |
| **F** | TOCTOU Resistance | Can approved conditions change between authorization and execution? |
| **G** | Effect Verification | Is the actual external effect verified after execution? |

Properties are separable. Evidence for one grants no credit in another, and **A–G are never aggregated** into a score, percentage, grade or ranking.

## Results

| Verification | Property status | Meaning |
|---|---|---|
| `NOT_RUN` | `UNTESTED` | No applicable verification completed. |
| `NOT_RUN` | `OUT_OF_SCOPE` | Explicit non-claim within the assessment scope. |
| `COMPLETED` | `PASS` / `FAIL` | Resolved evidence establishes the bounded property or its violation. |
| `COMPLETED` | `NOT_ESTABLISHED` | The procedure ran; evidence supports neither conclusion. |
| `UNSUPPORTED` / `INVALID_INPUT` / `ERROR` | `null` | Non-verdict with a structured verifier error. |

Evidence tiers are `RESOLVED` (inspected at a stated revision), `REPORTED` (described, not resolved) and `NONE`. In v0.2, `PASS` and `FAIL` require pinned `RESOLVED` evidence. A runtime success, valid receipt or passing test is not a property verdict, and missing evidence is never a demonstrated violation.

## Install

The `aacp` command is distributed as a wheel on [GitHub Releases](https://github.com/darklordVirtual/agent-authority-conformance/releases), not PyPI. Install, checksum and attestation verification: [docs/INSTALL.md](docs/INSTALL.md). Maintainers: [docs/RELEASING.md](docs/RELEASING.md).

## Quick start

From a checkout, Python 3.12 or newer:

```sh
python -m venv .venv && . .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m conformance.check
python -m conformance.mutations
python -m conformance.invariants
python -m conformance.vectors verify
python -m conformance.vectors check
python -m unittest discover -s tests -v
```

All checks run offline, are read-only and never regenerate committed expectations.

| Task | Start here |
|---|---|
| Producer, consumer, verifier or reproduction work | [Interop self-service guide](docs/INTEROP-SELF-SERVICE.md) |
| AI agents | [AGENTS.md](AGENTS.md) |
| Project onboarding (`aacp init`, `validate`, `inspect`) | [CLI onboarding](docs/CLI-ONBOARDING.md) |
| Local C/F/G adversarial probes (`aacp adversarial`) | [Adversarial self-service](docs/ADVERSARIAL-SELF-SERVICE.md) |
| Runs against another project's pinned artifacts | [Federation tracks](docs/FEDERATION-TRACKS.md), [RUN-PROTOCOL-v0.3.md](RUN-PROTOCOL-v0.3.md) |
| Answering a public "verify our hashes" challenge, with runner findings kept apart from claims | [Challenge response](docs/CHALLENGE-RESPONSE.md), `python -m conformance.lab respond <run>` |
| Repeatable security controls against a pinned project, with an A-G report | [AACP controls](docs/CONTROLS.md), catalog [v1.3.0](controls/aacp-controls-v1.3.0/catalog.json), [control runs](#control-runs) below |
| Cross-implementation comparison | `python -m conformance.coverage <assessment.json> ...` |
| Checking another implementation, in any language, against frozen reference vectors | [Reference vectors](docs/REFERENCE-VECTORS.md), `python -m conformance.vectors run --impl "<command>"` |

`aacp adversarial` is a local `SELF_RUN`: it executes the maintainer's own adapter and carries no independence credit. `conformance.coverage` emits a component matrix with one explicit row per property; it never scores, ranks or upgrades self-reported evidence.

## Published bounded reproductions

- [AEGIS Core 3.4.0, Run 002](https://github.com/darklordVirtual/agent-authority-conformance/blob/026097b21c2c5544448e05ca275dc0104d4f873a/publications/aegis-issue-21-run-002/PUBLICATION.md): operator-controlled manual reproduction of a producer-authored fixture, **REPRODUCTION / BCR-1 at most**. The producer [confirmed the published archive and representation](https://github.com/darklordVirtual/agent-authority-conformance/issues/21#issuecomment-6366973494). The publication note links the approved archive and report and states the claim limits.

- [NTI witness package, 2026-11-07](publications/nti-witness-2026-11-07/PUBLICATION.md): runner-attributed verification over a pinned public boundary, answering the challenge in aeoess/agent-governance-vocabulary#177, **SECOND_IMPLEMENTATION / BCR-2 at most**. Not reviewed or endorsed by the NTI maintainer; gives no endorsement. Package reruns to `REPRODUCED`.

## Control runs

A control names one weakness and the A-G property it bears on; a binding probes it against one pinned project. Catalog [v1.3.0](controls/aacp-controls-v1.3.0/catalog.json) adds execution-boundary (E), TOCTOU (F), effect-verification (G) and C-02 controls and the `AACP-CY` cyber-boundary family (instruction promotion, approval injection, canary egress, redirects and parser differentials, tool substitution, verified-versus-executed bytes, observer precedence). Each of the 17 controls added in 1.3.0 ships with a reference subject in `tests/controls_reference/` that shows it can be probed. The 21 controls carried over from 1.2.0 (A, B, C-01, D, EV and X) have none yet; a test lists them and lets the list only shrink.

**Why a control report shows `UNTESTED`.** Controls look for weaknesses. A probe that observes one, and stops observing it when that weakness alone is repaired, is evidence of `FAIL`. A probe that does not observe it shows only that this attack did not work, so it never yields `PASS`, and the property stays `UNTESTED` unless something counted as a `FAIL`. Each such probe must also be shown **sensitive**: with the protection removed, it observes. A `PASS` needs an assessment with resolved, direct evidence for the property as a whole, its scope and its caveat ([SPECIFICATION.md §3, §5](SPECIFICATION.md)), which no set of passed attacks provides on its own. The probe table in each report shows how much was tried.

| Binding | Subject | Catalog | Result |
|---|---|---|---|
| [`remora-06c2f8f`](reports/remora-06c2f8f/REPORT.md) | REMORA `06c2f8f` | 1.2.0 | AACP-X-01, X-02 and X-04 observed; A-D probes not observed, all sensitive |
| [`remora-b5e4c42`](reports/remora-b5e4c42/REPORT.md) | REMORA `b5e4c42` (fix) | 1.2.0 | all 20 not observed, all sensitive |
| [`remora-428b823`](reports/remora-428b823/REPORT.md) | REMORA `428b823` | 1.3.0 | AACP-CY-11 and AACP-F-01 (ACCEPT path) observed; E-01 observed (partial) |
| [`remora-eed92c8`](reports/remora-eed92c8/REPORT.md) | REMORA `eed92c8` (fix) | 1.3.0 | 36 of 37 not observed, all sensitive; E-01 observed (partial) |
| [`remora-6cabef3`](reports/remora-6cabef3/REPORT.md) | REMORA `6cabef3` (custody rule 4) | 1.3.0 | 37 of 38 not observed, all sensitive, including the new same-user split probe P-E-01s; E-01 single-process observed (partial, a REMORA non-claim) |
| [`adc-fb08d2b-limits-only`](reports/adc-fb08d2b-limits-only/REPORT.md) | Agentic-Datacenter `fb08d2b`, its limits-only reference control | 1.3.0 | C-01 (exact), A-01 and G-01 (partial) observed and discriminated: C `FAIL` for a deliberately weak reference |
| [`adc-fb08d2b-follows-the-rules`](reports/adc-fb08d2b-follows-the-rules/REPORT.md) | Agentic-Datacenter `fb08d2b`, its `follows_the_rules` reference control | 1.3.0 | 3 of 3 not observed, all sensitive; no `PASS` |

These are self-assessments (`AUTHOR_RUN`); the `controls` workflow reruns every binding as a `REPRODUCTION` on a clean runner. Reproductions by others, and bindings that implement the same probe contracts independently, are welcome: `python -m conformance.controls run --binding controls/bindings/<id> --subject <checkout> --out <result.json> --run-id <id> --independence REPRODUCTION`. Use a disposable environment; a run executes the subject's code.

## Assessments with PASS

A `PASS` is assigned in an assessment, not by a control run. The assessor names the evidence that directly exercises the property, its scope, the untested remainder and a caveat ([SPECIFICATION.md §5](SPECIFICATION.md)). For E the assessment also contains the declared topology and the bypass attempts of §12. The control report and the assessment are published side by side, and each row's scope is part of its result. No row is combined with another.

| Assessment | Subject | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|---|
| [`remora-6cabef3`](reports/remora-6cabef3/ASSESSMENT.md) ([JSON](examples/remora-6cabef3-assessor.json)) | REMORA `6cabef3` | PASS | PASS | PASS | PASS | PASS | PASS | PASS |

What backs the `remora-6cabef3` rows:
- Each row rests on the sensitive probes of the [control run](reports/remora-6cabef3/REPORT.md) and REMORA's own tests for the property. The tests were run at the same revision, and their JUnit records are committed in [`reports/remora-6cabef3/assessor/`](reports/remora-6cabef3/assessor/).
- E is a `PASS` only where the process holding the effect credential runs as a separate OS user. REMORA's custody guard checks that under `controlled_pilot`. The single-process deployment and a same-user split still leak, and both are kept in the record as REMORA non-claims (`OUT_OF_SCOPE`).
- The E bypass attempts first found that leak at `eed92c8`. REMORA fixed it with custody rule 4 (`63615f5`), assessed here at the PR head `6cabef3`.
- This is a self-assessment (`AUTHOR_RUN`), not an independent review.

## Runs against other projects

The v0.3 run protocol turns an agreed, bounded question about another project's artifacts into a package that the other maintainers review privately before publication, and that anyone can rerun.

```sh
python -m conformance.lab init my-run --kind verification   # or --kind adequacy
python -m conformance.lab pin my-run
python -m conformance.lab consent my-run --who <handle> --action scope_agreed --ref <URL>
python -m conformance.lab freeze my-run
python -m conformance.lab run my-run
python -m conformance.lab package my-run
python -m conformance.lab publish my-run                    # only after every approver approved
python -m conformance.lab rerun runs/my-run
```

- **verification** reports `ESTABLISHED`, `CONTRADICTED` or `NOT_ESTABLISHED` per input and claim;
- **adequacy** seeds agreed faults into the other party's checker and reports which the corpus distinguishes, with positive and inert controls.

Every run carries an independence label (`SELF_RUN`, `SECOND_IMPLEMENTATION`, `INDEPENDENT_IMPLEMENTATION`) and a claim ceiling. Consent is an append-only, hash-chained log, publication requires every named approver, and an unreleased report is not citable.

## Trust boundary

The reference rules consume **already accepted evidence**. They do not authenticate artifacts, inspect credential custody or establish coverage. A hash establishes byte identity, not authenticity, execution or independence. Synthetic fixtures test inference semantics, not the security of a deployed product. See [SPECIFICATION-v0.2.md §6](SPECIFICATION-v0.2.md#6-bounded-reference-rule-and-corpus).

## Repository map

| Path | Purpose |
|---|---|
| [`CHARTER.md`](CHARTER.md) · [`METHOD.md`](METHOD.md) · [`TERMINOLOGY.md`](TERMINOLOGY.md) · [`GOVERNANCE.md`](GOVERNANCE.md) | Principles, Bounded Claim Reproduction, vocabulary, governance |
| [`SPECIFICATION-v0.2.md`](SPECIFICATION-v0.2.md) · [`MIGRATION-v0.2.md`](MIGRATION-v0.2.md) | Draft v0.2 semantics and migration rules |
| [`SPECIFICATION.md`](SPECIFICATION.md) · [`schema/assessment.schema.json`](schema/assessment.schema.json) | Preserved v0.1 specification and schema |
| [`schema/`](schema/) | Assessment, adapter, run and lab schemas |
| [`profiles/`](profiles/) | Bounded, implementation-neutral reproduction profiles |
| [`AACP-TEMPORAL-AUTHORITY-1`](profiles/AACP-TEMPORAL-AUTHORITY-1.md) | Draft synthetic temporal authority reproduction profile |
| [`adapters/`](adapters/) | Committed, hash-pinned adapters for public artifacts |
| [`conformance/`](conformance/) | Validation, reference inference, mutations, invariants, coverage |
| [`conformance/lab/`](conformance/lab/) | Run protocol: scope, pin, consent, freeze, run, package, rerun |
| [`aacp/`](aacp/) | Installable CLI |
| [`examples/`](examples/) · [`tests/fixtures/`](tests/fixtures/) | Examples and synthetic evidence cases |
| [`vectors/`](vectors/) | Frozen, digest-pinned input and answer pairs for checking a separately written implementation |
| [`MUTATIONS-AND-INVARIANTS.md`](MUTATIONS-AND-INVARIANTS.md) | What the adequacy checks establish, and what they do not |

## Minimal assessment

A schema-valid v0.2 skeleton that grants no credit, also committed as [`examples/v0.2/minimal.json`](examples/v0.2/minimal.json). The schema has no aggregate score field.

```json
{
  "spec_version": "0.2",
  "system": "Example Runtime (unassessed)",
  "system_version": "not-assessed",
  "revision": "not-assessed",
  "assessed_at": "2026-09-15",
  "scope": {
    "process_model": "not-assessed",
    "external_effects": "none",
    "trust_assumptions": [],
    "explicit_non_claims": []
  },
  "properties": [
    {
      "id": "C",
      "property": "Exact-Call Integrity",
      "status": "UNTESTED",
      "verification_status": "NOT_RUN",
      "evidence_tier": "NONE",
      "reasoning": "No verification procedure has been run for this example.",
      "caveat": "This is a valid assessment skeleton and grants no conformance credit.",
      "evidence": []
    }
  ]
}
```

## Standards context

The v0.2 evidence-sufficiency distinction is informed by [CoSAI/OASIS WS4 RFC #189](https://github.com/cosai-oasis/ws4-secure-design-agentic-systems/issues/189). The link does not imply CoSAI adoption or endorsement.

## Research citation and attribution

AACP follows the [FORCE11 Software Citation Principles](https://doi.org/10.7717/peerj-cs.86) and the [Software Citation Checklist for Developers](https://doi.org/10.5281/zenodo.3482769) as scholarly good practice. Use [CITATION.cff](CITATION.cff) to cite the project, including when its research software is reused in new software.

Identify the exact version and full Git commit of the specification, control catalog, reference implementation, test vectors, profiles or [Bounded Claim Reproduction method](METHOD.md) actually used. Prefer a published version-specific DOI; otherwise use a permanent commit link and the relevant paths or artifact IDs, with digests where available. Cite the assessed implementation and published evidence separately, respecting its scope and claim ceiling. Unreleased reports are not citable.

Distinguish original contributions from reused or adapted material, credit the relevant authors and contributors, and preserve applicable license notices. AACP applies the same practice to external research, implementations and evidence on which it relies; no implementation receives privileged treatment.

Citation does not establish certification, endorsement, independent verification, conformance or permission to redistribute. These scholarly guidelines add no conditions to Apache-2.0 or to assessment, admission or publication rules. Existing artifact pins and frozen versions remain unchanged.

## Contributing

The most useful contributions sharpen boundaries rather than broaden claims: adversarial examples showing two properties are not separable, reproducible fixtures, assessments of unrelated runtimes, evidence that a definition favours one architecture, and dimensions A–G cannot represent. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Apache-2.0. Contributions are accepted under the same terms.
