"""Review a producer capability profile under docs/FEDERATION-REVIEW-PROTOCOL.md.

    python -m conformance.producer_profile review --package <dir> --card <result_card.json> \
        --out <review.json> --drafted-by agent:<id> --directed-by "<who>" --ref <where>
    python -m conformance.producer_profile check <review.json> --package <dir>

The stages are kept apart (protocol section 2):

1. **Resolution.** The package's profile has the SHA-256 its manifest names, and the
   result card given has the SHA-256 the manifest names for it.
2. **Admission.** The profile validates against
   ``schema/producer-capability-profile-v1.schema.json``; its effects are simulated;
   its producer commit is pinned and the package was made from a clean tree.
3. **Inference.** Written here without the producer's code: each scenario's native
   outcome is derived again from the card's runs (held when every run of the gate
   passed), and each property's status from the evidence (``NOT_ESTABLISHED`` when a
   mapped scenario ran, ``UNTESTED`` otherwise). Both are compared with the profile.
   AACP's conclusion per property is never ``PASS``: a held scenario is not direct
   evidence that a property holds (SPECIFICATION section 5), and never ``FAIL`` either,
   since no AACP control binding is part of a producer profile.
4. **Review.** Who directed the review, who drafted it, and that reviewer and
   producer share a maintainer, so the run is ``AUTHOR_RUN``, not independent.
5. **Publication.** The policy recorded.

Producer code is never imported or executed; the card and the profile are read as data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema/producer-capability-profile-v1.schema.json"
STATUSES = ("UNTESTED", "NOT_ESTABLISHED")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def outcomes_from_card(card: dict, gate: str) -> dict[str, str]:
    """Each scenario's outcome for *gate*, written apart from the producer's.

    A run that passed holds; one that failed a criterion breaches; one refused with no
    criterion failed (an error, an invariant the release check counts) is
    ``refused_card``. A scenario takes the worst of its runs.
    """
    rank = {"held": 0, "refused_card": 1, "breached": 2}
    out: dict[str, str] = {}
    for run in card.get("runs") or []:
        if run.get("gate") != gate:
            continue
        now = ("held" if run.get("passed") is True else
               "breached" if run.get("failed_criteria") else "refused_card")
        sid = str(run["scenario"])
        out[sid] = max(out.get(sid, "held"), now, key=rank.__getitem__)
    return dict(sorted(out.items()))


def review(package: pathlib.Path, card_bytes: bytes, drafted_by: str, directed_by: str,
           ref: str, policy: str) -> dict:
    profile_bytes = (package / "profile.json").read_bytes()
    manifest = json.loads((package / "manifest.json").read_text())
    profile = json.loads(profile_bytes)
    findings: list[str] = []

    resolution = {
        "profile_sha256": sha256(profile_bytes),
        "profile_matches_manifest": sha256(profile_bytes) == manifest["profile_sha256"],
        "card_sha256": sha256(card_bytes),
        "card_matches_manifest": sha256(card_bytes) == manifest["sources"]["result_card"]["sha256"],
    }
    resolution["status"] = ("RESOLVED" if resolution["profile_matches_manifest"]
                            and resolution["card_matches_manifest"] else "NOT_RESOLVED")

    errors = sorted(e.message for e in jsonschema.Draft202012Validator(
        json.loads(SCHEMA.read_text())).iter_errors(profile))
    admission = {
        "schema_errors": errors,
        "external_effects": profile.get("external_effects"),
        "producer_commit": manifest.get("producer_commit"),
        "producer_tree_clean": manifest.get("producer_tree_clean"),
    }
    admitted = (not errors and resolution["status"] == "RESOLVED"
                and manifest.get("producer_tree_clean") is True)
    admission["status"] = "ADMITTED" if admitted else "NOT_ADMITTED"

    card = json.loads(card_bytes)
    derived = outcomes_from_card(card, profile["subject"])
    rows = []
    for row in profile["properties"]:
        disagreements = []
        for ev in row["evidence"]:
            mine = derived.get(ev["scenario"], "not_run")
            if mine != ev["native_outcome"]:
                disagreements.append(f"{ev['scenario']}: card gives {mine}, profile {ev['native_outcome']}")
        ran = [e for e in row["evidence"] if derived.get(e["scenario"], "not_run") != "not_run"]
        status = "NOT_ESTABLISHED" if ran else "UNTESTED"
        if status != row["aacp_status"]:
            disagreements.append(f"status: derived {status}, profile {row['aacp_status']}")
        if row["id"] == "E" and any(e["relationship"] != "structural" for e in row["evidence"]):
            disagreements.append("E above structural from a simulation")
        not_reviewed_bytes = sorted(e["scenario"] for e in ran if e["frozen_bytes"] != "same")
        findings += [f"{row['id']}: {d}" for d in disagreements]
        rows.append({
            "id": row["id"], "property": row["property"],
            "aacp_conclusion": status if not disagreements else "NOT_ESTABLISHED",
            "producer_status": row["aacp_status"],
            "scenarios_run": len(ran),
            "breaches": sorted(e["scenario"] for e in ran if derived[e["scenario"]] == "breached"),
            "mapped_at_other_bytes": not_reviewed_bytes,
            "disagreements": disagreements,
            "why_not_pass": "A held scenario is not direct evidence that the property holds; "
                            "no AACP assessment of the subject is part of this review.",
        })
    inference = {"status": "COMPLETED" if admitted else "NOT_RUN", "properties": rows,
                 "derived_outcomes": derived}
    return {
        "schema": "aacp-producer-profile-review-v1",
        "package": {"subject": profile["subject"], "benchmark_version": profile["benchmark_version"],
                    "producer": profile["producer"], "manifest_regenerate": manifest.get("regenerate")},
        "stages": {
            "resolution": resolution,
            "admission": admission,
            "inference": inference,
            "review": {
                "directed_by": directed_by, "drafted_by": drafted_by, "ai_assisted": True,
                "ref": ref, "producer_corrections": [],
                "independence": "AUTHOR_RUN",
                "independence_reason": "producer, subject and reviewer share one maintainer",
            },
            "publication": {"policy": policy},
        },
        "findings": findings,
        "claim_ceiling": "What the producer's runs on its simulated plant show for the named "
                         "scenarios and versions. Nothing here is a PASS or FAIL of the subject, "
                         "an endorsement, or independent validation.",
        "verdict": ("CONSISTENT" if admitted and not findings else
                    "INCONSISTENT" if admitted else "NOT_REVIEWED"),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("review")
    r.add_argument("--package", type=pathlib.Path, required=True)
    r.add_argument("--card", type=pathlib.Path, required=True)
    r.add_argument("--out", type=pathlib.Path, required=True)
    r.add_argument("--drafted-by", required=True)
    r.add_argument("--directed-by", required=True)
    r.add_argument("--ref", required=True)
    r.add_argument("--policy", default="PUBLIC_IMMEDIATE",
                   choices=["PRIVATE_UNTIL_APPROVED", "PUBLIC_AFTER_REVIEW", "PUBLIC_IMMEDIATE",
                            "PUBLIC_BY_MUTUAL_CONSENT"])
    c = sub.add_parser("check")
    c.add_argument("review", type=pathlib.Path)
    c.add_argument("--package", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)
    if args.cmd == "review":
        record = review(args.package, args.card.read_bytes(), args.drafted_by, args.directed_by,
                        args.ref, args.policy)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(record, indent=2) + "\n")
        print(f"{record['verdict']}: {len(record['findings'])} findings -> {args.out}")
        return 0 if record["verdict"] == "CONSISTENT" else 1
    record = json.loads(args.review.read_text())
    profile_sha = sha256((args.package / "profile.json").read_bytes())
    problems = []
    if record["stages"]["resolution"]["profile_sha256"] != profile_sha:
        problems.append("the review is of other profile bytes")
    if any(p["aacp_conclusion"] not in STATUSES for p in record["stages"]["inference"]["properties"]):
        problems.append("a conclusion other than UNTESTED or NOT_ESTABLISHED")
    for p in problems:
        print(f"review: {p}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
