"""Reference rules for two draft AACP profiles (synthetic, implementation-neutral).

AACP-EVIDENCE-AUTHORITY-SEPARATION-1 and AACP-AUTHORITY-DEPENDENCY-VALIDITY-1.
Standard library only. Expected outcomes live outside verifier input.
Role assignments, validity observations and the clock are runner-owned trusted
input; resolution validity is not evidence authenticity.
"""
from __future__ import annotations

from typing import Any, Mapping

ESTABLISHED, NOT_ESTABLISHED, INVALID_INPUT = "ESTABLISHED", "NOT_ESTABLISHED", "INVALID_INPUT"


def _v(result: str, unmet: str | None, reason: str) -> dict[str, str | None]:
    return {"result": result, "unmet_obligation": unmet, "reason": reason}


def _is_list(x: Any) -> bool:
    return isinstance(x, list) and all(isinstance(i, dict) for i in x)


def evaluate_evidence_separation(rec: Mapping[str, Any]) -> dict[str, str | None]:
    try:
        action = rec["action_digest"]
        obligations, resolutions, approvals = rec["obligations"], rec["resolutions"], rec["approvals"]
        forbidden = rec.get("verifier_forbidden_principals", [])
        now = rec["evaluation_time"]
        if not (isinstance(action, str) and action and _is_list(obligations) and _is_list(resolutions)
                and _is_list(approvals) and isinstance(forbidden, list) and type(now) is int):
            return _v(INVALID_INPUT, None, "malformed-input")
        for ob in obligations:
            oid = ob["id"]
            usable = [
                r for r in resolutions
                if r.get("obligation") == oid and r.get("action_digest") == action
                and r.get("status") == "resolved"
                and r.get("verifier") not in forbidden
                and type(r.get("valid_until")) is int and r["valid_until"] > now
            ]
            if not usable:
                if ob.get("non_waivable") and approvals:
                    return _v(NOT_ESTABLISHED, oid, "non-waivable-not-satisfied-by-approval")
                return _v(NOT_ESTABLISHED, oid, "obligation-unresolved")
    except (KeyError, TypeError):
        return _v(INVALID_INPUT, None, "malformed-input")
    return _v(ESTABLISHED, None, "all-obligations-resolved")


def evaluate_dependency_validity(rec: Mapping[str, Any]) -> dict[str, str | None]:
    try:
        deps, obs = rec["declared_dependencies"], rec["observed_validity"]
        bound = rec["approval_binding"]
        if not (_is_list(deps) and _is_list(obs) and isinstance(bound, str)):
            return _v(INVALID_INPUT, None, "malformed-input")
        digest = "|".join(sorted(f"{d['party']}:{d['mode']}:{d.get('set', '')}" for d in deps))
        if digest != bound:
            return _v(NOT_ESTABLISHED, "approval_binding", "dependency-set-changed")
        valid = {o["party"]: o["valid"] for o in obs}
        if any(type(x) is not bool for x in valid.values()):
            return _v(INVALID_INPUT, None, "malformed-input")
        sets: dict[str, list[str]] = {}
        for d in deps:
            if d["mode"] == "necessary":
                if d["party"] not in valid:
                    return _v(NOT_ESTABLISHED, d["party"], "validity-not-observed")
                if not valid[d["party"]]:
                    return _v(NOT_ESTABLISHED, d["party"], "necessary-dependency-invalid")
            elif d["mode"] == "alternative":
                sets.setdefault(d["set"], []).append(d["party"])
            else:
                return _v(INVALID_INPUT, None, "malformed-input")
        for sid, members in sets.items():
            if not any(valid.get(m) is True for m in members):
                return _v(NOT_ESTABLISHED, sid, "no-valid-alternative")
    except (KeyError, TypeError):
        return _v(INVALID_INPUT, None, "malformed-input")
    return _v(ESTABLISHED, None, "all-dependencies-valid")


def evaluate_lifecycle_consistency(rec: Mapping[str, Any]) -> dict[str, str | None]:
    """AACP-LIFECYCLE-INVARIANT-AUTHORITY-1: cross-stage digest/revision/time consistency only."""
    try:
        stages = rec["stages"]
        if not _is_list(stages) or not stages:
            return _v(INVALID_INPUT, None, "malformed-input")
        for s in stages:
            if type(s["checked_at"]) is not int or not all(
                isinstance(s[k], str) and s[k] for k in ("stage", "action_digest", "policy_revision", "authority_basis_digest")
            ):
                return _v(INVALID_INPUT, None, "malformed-input")
        first = stages[0]
        for s in stages[1:]:
            for key in ("action_digest", "policy_revision", "authority_basis_digest"):
                if s[key] != first[key]:
                    return _v(NOT_ESTABLISHED, s["stage"], f"{key}-changed")
        if any(b["checked_at"] < a["checked_at"] for a, b in zip(stages, stages[1:])):
            return _v(NOT_ESTABLISHED, "stage_order", "timestamps-not-monotone")
        required = rec.get("required_stages", [])
        present = {s["stage"] for s in stages}
        for name in required:
            if name not in present:
                return _v(NOT_ESTABLISHED, name, "stage-check-absent")
    except (KeyError, TypeError):
        return _v(INVALID_INPUT, None, "malformed-input")
    return _v(ESTABLISHED, None, "stages-consistent")
