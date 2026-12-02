"""Agentic-Datacenter as a producer and as a bound subject (its SDD-ADC-AACP-001).

Two things are checked here. A producer capability profile received for review
validates against schema/producer-capability-profile-v1.schema.json, and the schema
refuses a PASS, a FAIL and a score. The two bindings of Agentic-Datacenter's reference
controls give what AACP's rules allow: the weak subject FAILs C only (one exact,
executed, observed and discriminating probe), and the sound one is never PASS.
"""

from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import unittest

import jsonschema

from conformance import controls

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schema/producer-capability-profile-v1.schema.json").read_text())
FIXTURE = ROOT / "interop/fixtures/adc-remora-benchmark-v1.7"
WEAK, SOUND = "adc-fb08d2b-limits-only", "adc-fb08d2b-follows-the-rules"


def _profile():
    return json.loads((FIXTURE / "profile.json").read_text())


class ProducerProfileTest(unittest.TestCase):
    def test_the_received_profile_validates_and_matches_its_manifest(self):
        jsonschema.validate(_profile(), SCHEMA)
        manifest = json.loads((FIXTURE / "manifest.json").read_text())
        digest = hashlib.sha256((FIXTURE / "profile.json").read_bytes()).hexdigest()
        self.assertEqual(manifest["profile_sha256"], digest)
        self.assertTrue(manifest["producer_tree_clean"])

    def test_a_producer_cannot_say_pass_or_fail(self):
        for status in ("PASS", "FAIL"):
            bad = _profile()
            bad["properties"][2]["aacp_status"] = status
            with self.assertRaises(jsonschema.ValidationError):
                jsonschema.validate(bad, SCHEMA)

    def test_no_score_rank_or_total_is_accepted(self):
        for where in ("top", "row", "evidence"):
            bad = _profile()
            target = {"top": bad, "row": bad["properties"][0],
                      "evidence": bad["properties"][0]["evidence"][0]}[where]
            target["score"] = 1
            with self.assertRaises(jsonschema.ValidationError, msg=where):
                jsonschema.validate(bad, SCHEMA)

    def test_every_property_once_with_its_name(self):
        bad = _profile()
        bad["properties"][0]["property"] = "Authority Provenance"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, SCHEMA)
        short = _profile()
        short["properties"] = short["properties"][:6]
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(short, SCHEMA)

    def test_a_simulation_profile_says_its_effects_are_simulated(self):
        bad = copy.deepcopy(_profile())
        bad["external_effects"] = "real"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(bad, SCHEMA)


class ReferenceControlBindingsTest(unittest.TestCase):
    def _assessment(self, binding):
        return {p["id"]: p for p in json.loads((ROOT / f"examples/{binding}.json").read_text())["properties"]}

    def test_both_bindings_load_and_share_one_probe(self):
        probes = []
        for binding in (WEAK, SOUND):
            controls.load_binding(ROOT / "controls/bindings" / binding)
            probes.append((ROOT / "controls/bindings" / binding / "probes/adc_probe.py").read_bytes())
        self.assertEqual(probes[0], probes[1])

    def test_the_recorded_runs_met_their_expectations(self):
        for binding, result, extra in ((WEAK, "OBSERVED", "discrimination"),
                                       (SOUND, "NOT_OBSERVED", "sensitivity")):
            current = (ROOT / f"reports/{binding}/CURRENT").read_text().strip()
            run = json.loads((ROOT / f"reports/{binding}/results/{current}").read_text())
            self.assertEqual(run["verdict"], "EXPECTATIONS_MET")
            self.assertEqual(run["non_verdict_errors"], [])
            for probe in run["probes"].values():
                self.assertEqual(probe["result"], result)
                self.assertIn(probe[extra], ("DISCRIMINATES", "SENSITIVE"))

    def test_the_weak_subject_fails_c_only(self):
        statuses = {k: v["status"] for k, v in self._assessment(WEAK).items()}
        self.assertEqual(statuses.pop("C"), "FAIL")
        self.assertEqual(set(statuses.values()), {"UNTESTED"}, "A and G are partial: not counted")

    def test_the_sound_subject_is_never_pass(self):
        statuses = {v["status"] for v in self._assessment(SOUND).values()}
        self.assertNotIn("PASS", statuses)
        self.assertNotIn("FAIL", statuses)

    def test_the_reports_are_what_the_runner_makes_from_the_results(self):
        for binding in (WEAK, SOUND):
            current = (ROOT / f"reports/{binding}/CURRENT").read_text().strip()
            code = controls.main([
                "report", "--binding", str(ROOT / "controls/bindings" / binding),
                "--result", str(ROOT / f"reports/{binding}/results/{current}"),
                "--assessment", str(ROOT / f"examples/{binding}.json"),
                "--markdown", str(ROOT / f"reports/{binding}/REPORT.md"),
                "--result-ref", f"reports/{binding}/results/{current}", "--check"])
            self.assertEqual(code, 0, binding)


if __name__ == "__main__":
    unittest.main()
