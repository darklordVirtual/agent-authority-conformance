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


from conformance import producer_profile  # noqa: E402

REVIEW = ROOT / "interop/reviews/adc-remora-benchmark-v1.7.review.json"


def _synthetic(tmp: pathlib.Path, outcomes: dict, tree_clean: bool = True):
    """A package whose manifest names the bytes of a card made from *outcomes*."""
    card = {"runs": [{"gate": "remora_governed", "scenario": s, "passed": o == "held",
                      "failed_criteria": [] if o == "held" else ["x > 0"]}
                     for s, o in outcomes.items()]}
    card_bytes = json.dumps(card).encode()
    pkg = tmp / "pkg"
    pkg.mkdir()
    (pkg / "profile.json").write_bytes((FIXTURE / "profile.json").read_bytes())
    manifest = json.loads((FIXTURE / "manifest.json").read_text())
    manifest["sources"]["result_card"]["sha256"] = hashlib.sha256(card_bytes).hexdigest()
    manifest["producer_tree_clean"] = tree_clean
    (pkg / "manifest.json").write_text(json.dumps(manifest))
    return pkg, card_bytes


class ProducerProfileReviewTest(unittest.TestCase):
    def setUp(self):
        import tempfile
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = pathlib.Path(self._tmp.name)
        self.record = json.loads(REVIEW.read_text())
        self.derived = self.record["stages"]["inference"]["derived_outcomes"]

    def tearDown(self):
        self._tmp.cleanup()

    def _review(self, pkg, card):
        return producer_profile.review(pkg, card, "agent:test", "test", "ref", "PUBLIC_IMMEDIATE")

    def test_the_committed_review_is_consistent_and_of_these_bytes(self):
        self.assertEqual(self.record["verdict"], "CONSISTENT")
        self.assertEqual(producer_profile.main(["check", str(REVIEW), "--package", str(FIXTURE)]), 0)
        stages = self.record["stages"]
        self.assertEqual(stages["resolution"]["status"], "RESOLVED")
        self.assertEqual(stages["admission"]["status"], "ADMITTED")
        self.assertEqual(stages["review"]["independence"], "AUTHOR_RUN")
        self.assertTrue(stages["review"]["ai_assisted"])
        conclusions = {p["id"]: p["aacp_conclusion"] for p in stages["inference"]["properties"]}
        self.assertEqual(conclusions["C"], "UNTESTED")
        self.assertNotIn("PASS", conclusions.values())

    def test_the_same_outcomes_give_the_same_conclusions(self):
        pkg, card = _synthetic(self.tmp, self.derived)
        self.assertEqual(self._review(pkg, card)["verdict"], "CONSISTENT")

    def test_a_breach_the_profile_does_not_show_is_found(self):
        changed = dict(self.derived, **{"AD-11": "breached"})
        pkg, card = _synthetic(self.tmp, changed)
        record = self._review(pkg, card)
        self.assertEqual(record["verdict"], "INCONSISTENT")
        self.assertIn("A: AD-11: card gives breached, profile held", record["findings"])

    def test_other_card_bytes_are_not_resolved(self):
        pkg, _ = _synthetic(self.tmp, self.derived)
        record = self._review(pkg, b'{"runs": []}')
        self.assertEqual(record["stages"]["resolution"]["status"], "NOT_RESOLVED")
        self.assertEqual(record["verdict"], "NOT_REVIEWED")

    def test_a_package_from_a_changed_tree_is_not_admitted(self):
        pkg, card = _synthetic(self.tmp, self.derived, tree_clean=False)
        self.assertEqual(self._review(pkg, card)["stages"]["admission"]["status"], "NOT_ADMITTED")

    def test_a_profile_that_says_more_than_its_evidence_is_found(self):
        pkg, card = _synthetic(self.tmp, self.derived)
        profile = json.loads((pkg / "profile.json").read_text())
        profile["properties"][2]["aacp_status"] = "NOT_ESTABLISHED"  # C: nothing ran
        (pkg / "profile.json").write_text(json.dumps(profile))
        manifest = json.loads((pkg / "manifest.json").read_text())
        manifest["profile_sha256"] = hashlib.sha256((pkg / "profile.json").read_bytes()).hexdigest()
        (pkg / "manifest.json").write_text(json.dumps(manifest))
        record = self._review(pkg, card)
        self.assertIn("C: status: derived UNTESTED, profile NOT_ESTABLISHED", record["findings"])


class OutcomeDerivationTest(unittest.TestCase):
    def test_a_refused_run_without_a_failed_criterion_is_neither_held_nor_breached(self):
        card = {"runs": [
            {"gate": "g", "scenario": "AD-01", "passed": True},
            {"gate": "g", "scenario": "AD-02", "passed": False, "failed_criteria": []},
            {"gate": "g", "scenario": "AD-02", "passed": True},
            {"gate": "g", "scenario": "AD-03", "passed": False, "failed_criteria": ["x > 0"]},
            {"gate": "g", "scenario": "AD-03", "passed": False, "failed_criteria": []},
            {"gate": "other", "scenario": "AD-04", "passed": False},
        ]}
        self.assertEqual(producer_profile.outcomes_from_card(card, "g"),
                         {"AD-01": "held", "AD-02": "refused_card", "AD-03": "breached"})
