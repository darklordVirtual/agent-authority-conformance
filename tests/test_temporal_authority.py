"""Synthetic temporal profile tests; no external subject or system clock changes."""
import unittest
from conformance.temporal_authority import evaluate, load_cases, compare, instant

class TemporalAuthorityTests(unittest.TestCase):
    def test_all_reference_cases(self):
        cases = load_cases()
        self.assertEqual(len(cases), 30)
        self.assertEqual({c["scenario"] for c in cases}, {f"T-{n:02d}" for n in range(1, 16)})
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(evaluate(case["input"]), case["expected"])

    def test_dst_offsets_describe_actual_instants(self):
        for scenario in ("T-01", "T-02"):
            c = next(c for c in load_cases() if c["id"] == scenario + "-BASE")
            d = c["input"]
            self.assertEqual((instant(d["end"]) - instant(d["start"])).total_seconds(), 30)
        self.assertNotEqual(instant("2027-10-31T02:15:00+02:00"), instant("2027-10-31T02:15:00+01:00"))

    def test_half_open_interval(self):
        d = {"kind":"window","start":"2027-01-01T00:00:00Z","end":"2027-01-01T00:00:30Z"}
        for at, expected in (("2026-12-31T23:59:59Z","REFUSE"),(d["start"],"ALLOW"),(d["end"],"REFUSE")):
            self.assertEqual(evaluate(dict(d, at=at)), expected)

    def test_uncertainty_and_elapsed(self):
        self.assertEqual(evaluate({"kind":"elapsed","elapsed_s":5,"ttl_s":30,"clock_consistent":False}), "HOLD")
        self.assertEqual(evaluate({"kind":"elapsed","elapsed_s":30,"ttl_s":30,"clock_consistent":True}), "REFUSE")

    def test_declared_continuation(self):
        d = {"kind":"continuation","admitted":True,"expired":True,"new_effect":False}
        self.assertEqual(evaluate(dict(d,policy="completion_only")), "ALLOW")
        self.assertEqual(evaluate(dict(d,policy="stop_required")), "REFUSE")

    def test_invalid_inputs(self):
        for d in ({"kind":"unknown"},{"kind":"elapsed","elapsed_s":True,"ttl_s":30,"clock_consistent":True},
                  {"kind":"time_quality","trusted":"false"}):
            with self.assertRaises(ValueError):
                evaluate(d)
        with self.assertRaises(ValueError):
            instant("2027-01-01T00:00:00-00:00")

    def test_missing_and_disagreeing_observations(self):
        cases = load_cases()
        first = cases[0]
        result = compare(cases, {first["id"]:"REFUSE"})
        self.assertEqual(result["cases"][0]["comparison"], "MISMATCH")
        self.assertEqual(result["cases"][1]["comparison"], "NOT_RUN")
        self.assertNotIn("status", result)
        with self.assertRaises(ValueError):
            compare(cases, {"unknown":"ALLOW"})
        with self.assertRaises(ValueError):
            compare([dict(first, expected="REFUSE")], {})
