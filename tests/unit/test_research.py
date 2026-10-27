import copy
import json
import random
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from pydantic import ValidationError

from sandwich_verification.evaluation.report import digest, save_run, write_json
from sandwich_verification.ingest.manifest import check_bundle
from sandwich_verification.schemas import SyntheticCase, load_case
from sandwich_verification.replay.pool import amount_out, execute
from sandwich_verification.verification.verdict import verify

ROOT = Path(__file__).resolve().parents[2]


def case(number):
    return load_case(next((ROOT / "tests" / "fixtures" / "synthetic").glob(f"S{number:02d}_*.json")))


class ResearchTests(unittest.TestCase):
    def test_integer_math_hand_computed(self):
        # Hand calculation on small reserves: floor(99_700_000/1_099_700)=90.
        self.assertEqual(amount_out(100, 1000, 1000), 90)
        self.assertEqual(amount_out(100, 1100, 910), 75)
        self.assertEqual(amount_out(90, 835, 1200), 116)

    def test_math_against_rational_oracle_and_pool_invariant(self):
        rng = random.Random(42)
        for _ in range(300):
            x, y, amount = [rng.randrange(1, 10**24) for _ in range(3)]
            exact = y - Fraction(x*y, 1) / (x + Fraction(amount*997, 1000))
            out = amount_out(amount, x, y)
            self.assertEqual(out, exact.numerator // exact.denominator)
            self.assertLess(out, y)
            self.assertGreaterEqual((x+amount)*(y-out), x*y)

    def test_background_changes_retained_in_removal(self):
        adjacent, selling, buying = [verify(case(n)) for n in (1, 2, 3)]
        for report in (adjacent, selling, buying):
            self.assertTrue(report["original_comparison"]["matched"])
            self.assertGreater(report["effect"]["delta_output_raw"], 0)
        # The state before victim is recomputed from all retained transactions.
        self.assertNotEqual(selling["effect"]["counterfactual_output_raw"],
                            adjacent["effect"]["counterfactual_output_raw"])
        self.assertNotEqual(buying["effect"]["counterfactual_output_raw"],
                            adjacent["effect"]["counterfactual_output_raw"])
        self.assertEqual([s["tx_id"] for s in selling["counterfactual_execution"]["steps"]], ["middle", "victim"])

    def test_independent_actors_are_not_certified(self):
        report = verify(case(4))
        self.assertGreater(report["effect"]["delta_output_raw"], 0)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertFalse(report["intent_inferred"])

    def test_actual_revert_preserves_input_but_charges_fee(self):
        report = verify(case(5))
        effect = report["effect"]
        self.assertEqual(effect["actual_status"], "REVERT")
        self.assertEqual(effect["counterfactual_status"], "SUCCESS")
        self.assertIsNone(effect["actual_output_raw"])
        self.assertIsNone(effect["delta_output_raw"])
        self.assertEqual(effect["actual_victim_balances"]["X"], 1000*10**6)
        self.assertEqual(effect["actual_victim_balances"]["NATIVE"], 999)

    def test_nonce_gap_is_not_repaired(self):
        report = verify(case(6))
        self.assertEqual(report["reason_codes"], ["PROTOCOL_INVALID"])
        self.assertIsNone(report["effect"])
        self.assertFalse(report["counterfactual_execution"]["valid"])

    def test_contract_balance_failure_is_revert_not_protocol_invalid(self):
        report = verify(case(7))
        self.assertTrue(report["counterfactual_execution"]["valid"])
        self.assertEqual(report["effect"]["counterfactual_status"], "REVERT")
        self.assertIsNone(report["effect"]["delta_output_raw"])

    def test_failure_gates_stop_before_counterfactual(self):
        for n, reason in ((8, "MISSING_STATE"), (9, "OUT_OF_SCOPE"),
                          (10, "INSUFFICIENT_EVIDENCE"), (11, "ORIGINAL_REPLAY_MISMATCH")):
            with self.subTest(n=n):
                report = verify(case(n))
                self.assertEqual(report["reason_codes"], [reason])
                self.assertIsNone(report["counterfactual_execution"])
                self.assertIsNone(report["effect"])

    def test_changed_branch_reexecutes_background(self):
        report = verify(case(12))
        actual = next(s for s in report["actual_replay"]["steps"] if s["tx_id"] == "middle")
        alternate = report["counterfactual_execution"]["steps"][0]
        self.assertEqual(actual["status"], "REVERT")
        self.assertEqual(alternate["status"], "SUCCESS")

    def test_independent_pool_does_not_change_victim_effect(self):
        self.assertEqual(verify(case(1))["effect"], verify(case(13))["effect"])

    def test_never_mutates_input_state(self):
        fixture = case(1)
        before = fixture.model_dump()
        verify(fixture)
        self.assertEqual(before, fixture.model_dump())

    def test_strict_amounts_and_references(self):
        for value in (True, 1.2, "100", -1):
            data = case(1).model_dump()
            data["transactions"][0]["amount_in_raw"] = value
            with self.subTest(value=value), self.assertRaises(ValidationError):
                SyntheticCase.model_validate(data)
        data = case(1).model_dump()
        data["suspected_attacker_txs"].append("victim")
        with self.assertRaises(ValidationError):
            SyntheticCase.model_validate(data)

    def test_fee_balance_invalidity_stops_execution(self):
        fixture = case(1)
        fixture.initial_state.accounts["victim"].balances["NATIVE"] = 0
        report = verify(fixture)
        self.assertEqual(report["reason_codes"], ["PROTOCOL_INVALID"])
        self.assertIsNone(report["counterfactual_execution"])

    def test_transfer_cannot_be_misreported_as_victim_swap(self):
        data = case(7).model_dump()
        # The funding transfer is a valid transaction, but cannot be the victim
        # in the declared exact-input-swap research scope.
        data["victim_tx"] = "front"
        data["suspected_attacker_txs"] = ["back"]
        with self.assertRaises(ValidationError):
            SyntheticCase.model_validate(data)

    def test_seed_is_not_executable_model(self):
        seed = load_case(ROOT / "data" / "manifests" / "R0.seed.json")
        report = verify(seed)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertIn("MISSING_STATE", report["reason_codes"])
        self.assertIsNone(report["actual_replay"])

    def test_artifacts_integrity_and_exclusive_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            write_json(directory / "raw.json", {"a": 1})
            write_json(directory / "manifest.json", {"files": {"raw.json": digest(directory / "raw.json")}})
            self.assertTrue(check_bundle(directory)["valid"])
            with self.assertRaises(FileExistsError):
                write_json(directory / "raw.json", {})
            (directory / "raw.json").write_text("tampered", encoding="utf-8")
            self.assertFalse(check_bundle(directory)["valid"])

    def test_bundle_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "bundle"
            write_json(Path(tmp) / "outside.json", {})
            write_json(directory / "manifest.json", {"files": {"../outside.json": digest(Path(tmp) / "outside.json")}})
            self.assertFalse(check_bundle(directory)["valid"])

    def test_run_directories_and_snapshots_are_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = next((ROOT / "tests" / "fixtures" / "synthetic").glob("S01_*.json"))
            report = verify(load_case(path))
            one = save_run(Path(tmp), path, report, 0.1)
            two = save_run(Path(tmp), path, report, 0.1)
            self.assertNotEqual(one, two)
            self.assertEqual((one / "case.json").read_bytes(), path.read_bytes())
            manifest = json.loads((one / "manifest.json").read_text())
            self.assertEqual(manifest["report_sha256"], digest(one / "report.json"))


if __name__ == "__main__":
    unittest.main()
