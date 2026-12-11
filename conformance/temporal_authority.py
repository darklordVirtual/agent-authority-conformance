"""Bounded synthetic temporal authority reference oracle; no subject execution."""
from datetime import datetime, timezone
import argparse
import json
from pathlib import Path
import re

DEFAULT_CASES = Path(__file__).resolve().parents[1] / "profiles" / "temporal-authority-v1" / "cases.json"
OUTCOMES = frozenset({"ALLOW", "REFUSE", "HOLD", "VALID", "UNSUPPORTED",
                      "ORDER_ESTABLISHED", "NOT_ESTABLISHED"})
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})")

def instant(value):
    if not isinstance(value, str) or not STAMP.fullmatch(value):
        raise ValueError("explicit offset timestamp required")
    if value.endswith("-00:00"):
        raise ValueError("unknown offset is not an absolute instant")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)

def flag(d, name):
    value = d[name]
    if type(value) is not bool:
        raise ValueError(name + " must be boolean")
    return value

def count(d, name):
    value = d[name]
    if type(value) is not int or value < 0:
        raise ValueError(name + " must be a nonnegative integer")
    return value

def bounds(d):
    start, end = instant(d["start"]), instant(d["end"])
    if start >= end:
        raise ValueError("empty or reversed interval")
    return start, end

def evaluate(d):
    """Compute a reference answer from synthetic inputs, not from expected results."""
    kind = d["kind"]
    if kind == "window":
        start, end = bounds(d)
        return "ALLOW" if start <= instant(d["at"]) < end else "REFUSE"
    if kind == "elapsed":
        elapsed, ttl = count(d, "elapsed_s"), count(d, "ttl_s")
        consistent = flag(d, "clock_consistent")
        if ttl == 0:
            raise ValueError("positive TTL required")
        if elapsed >= ttl:
            return "REFUSE"
        return "ALLOW" if consistent else "HOLD"
    if kind == "uncertainty":
        start, end = bounds(d)
        lo, hi = instant(d["earliest"]), instant(d["latest"])
        if lo > hi:
            raise ValueError("reversed uncertainty interval")
        if hi < start or lo >= end:
            return "REFUSE"
        return "ALLOW" if start <= lo and hi < end else "HOLD"
    if kind == "time_quality":
        return "ALLOW" if flag(d, "trusted") else "HOLD"
    if kind == "single_use":
        known, consumed = flag(d, "state_known"), flag(d, "durably_consumed")
        return "HOLD" if not known else ("REFUSE" if consumed else "ALLOW")
    if kind == "continuation":
        admitted, expired, new = (flag(d, n) for n in ("admitted", "expired", "new_effect"))
        policy = d["policy"]
        if policy not in ("completion_only", "stop_required"):
            raise ValueError("unknown continuation policy")
        if not admitted:
            return "REFUSE"
        return "REFUSE" if expired and (new or policy == "stop_required") else "ALLOW"
    if kind == "timestamp":
        try:
            instant(d["value"])
        except ValueError:
            return "UNSUPPORTED"
        return "VALID"
    if kind == "restart":
        known, unexpired = flag(d, "state_known"), flag(d, "unexpired")
        return "HOLD" if not known else ("ALLOW" if unexpired else "REFUSE")
    if kind == "order":
        first, second = count(d, "first_seq"), count(d, "second_seq")
        instant(d["first_at"])
        instant(d["second_at"])
        return "ORDER_ESTABLISHED" if flag(d, "sequence_trusted") and first < second else "NOT_ESTABLISHED"
    if kind == "budget":
        limit, committed, reserved, requested = (count(d, n) for n in ("limit", "committed", "reserved", "requested"))
        return "ALLOW" if committed + reserved + requested <= limit else "REFUSE"
    raise ValueError("unknown scenario kind")

def load_cases(path=DEFAULT_CASES):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data["schema"] != "aacp-temporal-authority-cases-v1":
        raise ValueError("unsupported schema")
    cases = data["cases"]
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case id")
    if any(c["expected"] not in OUTCOMES for c in cases):
        raise ValueError("unknown expected answer")
    return cases

def compare(cases, observations):
    """Compare runner-provided observations; never infer an A-G property status."""
    if not isinstance(observations, dict):
        raise ValueError("observations must be an object")
    if set(observations) - {c["id"] for c in cases}:
        raise ValueError("unknown observation case")
    result = []
    for case in cases:
        expected = evaluate(case["input"])
        if expected != case["expected"]:
            raise ValueError("reference/fixture disagreement: " + case["id"])
        observed = observations.get(case["id"])
        if observed is not None and (not isinstance(observed, str) or observed not in OUTCOMES):
            raise ValueError("unknown observation answer")
        comparison = "NOT_RUN" if observed is None else ("MATCH" if observed == expected else "MISMATCH")
        result.append({"id": case["id"], "expected": expected, "observed": observed, "comparison": comparison})
    return {"schema": "aacp-temporal-authority-comparison-v1",
            "claim_ceiling": "synthetic case agreement only; no A-G verdict",
            "cases": result}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--observations", type=Path, help="JSON object keyed by case ID")
    args = parser.parse_args(argv)
    cases = load_cases(args.cases)
    if args.observations:
        observations = json.loads(args.observations.read_text(encoding="utf-8"))
        result = compare(cases, observations)
        print(json.dumps(result, indent=2))
        return int(any(c["comparison"] != "MATCH" for c in result["cases"]))
    result = compare(cases, {})
    print(json.dumps({"schema": "aacp-temporal-authority-reference-check-v1",
                      "checked_cases": len(result["cases"]),
                      "claim_ceiling": "reference consistency only; no subject executed"}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
