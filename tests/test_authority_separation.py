import json
import unittest
from pathlib import Path

from conformance.authority_separation import (
    evaluate_dependency_validity,
    evaluate_evidence_separation,
    evaluate_lifecycle_consistency,
)

ROOT = Path(__file__).resolve().parents[1] / "profiles"
SUITES = [
    ("AACP-EVIDENCE-AUTHORITY-SEPARATION", evaluate_evidence_separation),
    ("AACP-AUTHORITY-DEPENDENCY-VALIDITY", evaluate_dependency_validity),
    ("AACP-LIFECYCLE-INVARIANT-AUTHORITY", evaluate_lifecycle_consistency),
]


class AuthoritySeparationFixtures(unittest.TestCase):
    def test_committed_expectations(self):
        for name, fn in SUITES:
            fx = ROOT / name / "v1" / "fixtures"
            expected = json.loads((fx / "expected.json").read_text())
            files = sorted(p.stem for p in (fx / "inputs").glob("*.json"))
            self.assertEqual(files, sorted(expected))
            for case, want in expected.items():
                with self.subTest(profile=name, case=case):
                    rec = json.loads((fx / "inputs" / f"{case}.json").read_text())
                    self.assertNotIn("expected", json.dumps(rec))
                    self.assertEqual(fn(rec)["result"], want)
                rf = fx / "expected_reasons.json"
                reasons = json.loads(rf.read_text()) if rf.exists() else {}
                for case, reason in reasons.items():
                    rec = json.loads((fx / "inputs" / f"{case}.json").read_text())
                    self.assertEqual(fn(rec)["reason"], reason)

    def test_missing_input_is_non_verdict(self):
        self.assertEqual(evaluate_evidence_separation({})["result"], "INVALID_INPUT")
        self.assertEqual(evaluate_dependency_validity({})["result"], "INVALID_INPUT")


# Mutation set: each mutant must be killed by at least one committed fixture.
MUTANTS = [
    ('r.get("obligation") == oid and ', ""),
    ('r.get("action_digest") == action', "True"),
    ('r["valid_until"] > now', "True"),
    ('r.get("status") == "resolved"', "True"),
    ('r.get("verifier") not in forbidden', "True"),
    ('if ob.get("non_waivable") and approvals', "if False"),
    ("if digest != bound:", "if False:"),
    ("if not valid[d[\"party\"]]:", "if False:"),
    ("if not any(valid.get(m) is True for m in members):", "if False:"),
    ("if s[key] != first[key]:", "if False:"),
    ("if any(b[\"checked_at\"] < a[\"checked_at\"]", "if False and any(b[\"checked_at\"] < a[\"checked_at\"]"),
    ("if name not in present:", "if False:"),
]


class Mutations(unittest.TestCase):
    def test_every_mutant_is_killed(self):
        src = (Path(__file__).resolve().parents[1] / "conformance" / "authority_separation.py").read_text()
        for old, new in MUTANTS:
            with self.subTest(mutant=old):
                self.assertEqual(src.count(old), 1, "mutation site must be unique")
                ns: dict = {"__name__": "mutant"}
                exec(compile(src.replace(old, new), "mutant", "exec"), ns)
                fns = {
                    "AACP-EVIDENCE-AUTHORITY-SEPARATION": ns["evaluate_evidence_separation"],
                    "AACP-AUTHORITY-DEPENDENCY-VALIDITY": ns["evaluate_dependency_validity"],
                    "AACP-LIFECYCLE-INVARIANT-AUTHORITY": ns["evaluate_lifecycle_consistency"],
                }
                killed = False
                for name, fn in fns.items():
                    fx = ROOT / name / "v1" / "fixtures"
                    for case, want in json.loads((fx / "expected.json").read_text()).items():
                        rec = json.loads((fx / "inputs" / f"{case}.json").read_text())
                        if fn(rec)["result"] != want:
                            killed = True
                    rf = fx / "expected_reasons.json"
                    for case, reason in (json.loads(rf.read_text()) if rf.exists() else {}).items():
                        rec = json.loads((fx / "inputs" / f"{case}.json").read_text())
                        if fn(rec)["reason"] != reason:
                            killed = True
                self.assertTrue(killed, "surviving mutant")


if __name__ == "__main__":
    unittest.main()
