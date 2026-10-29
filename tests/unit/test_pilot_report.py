"""Reporting denominators and invalid-branch distinctions; no live dataset/RPC."""
import sys
import unittest
from eth.constants import EMPTY_SHA3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from report_pilot_resume import output_limit, protocol_invalid_diagnosis, summarize, validate_retained


class PilotReportTests(unittest.TestCase):
    def test_invalid_nonce_diagnosis_uses_parent_proof_and_retained_prefix(self):
        block = {"transactions": [{"hash": "0x0", "from": "0xaa", "nonce": "0x5"},
                                  {"hash": "0x1", "from": "0xbb", "nonce": "0x9"},
                                  {"hash": "0x2", "from": "0xaa", "nonce": "0x6"}]}
        report = dict(reason_codes=["PROTOCOL_INVALID"], counterfactual_execution={"valid": False,
                      "steps": [{"index": 1, "tx_hash": "0x1", "status": 0}]})
        cache = {"entries": [{"method": "eth_getProof", "params": ["0xaa"], "result": {"nonce": "0x5", "codeHash": "0x"+EMPTY_SHA3.hex()}}]}
        diagnosis = protocol_invalid_diagnosis(block, {"suspected_attacker_txs": ["0x0"]}, report, cache)
        self.assertEqual((diagnosis["kind"], diagnosis["failing_index"], diagnosis["expected_nonce"], diagnosis["signed_nonce"]), ("NONCE_GAP", 2, 5, 6))
        self.assertEqual(diagnosis["removed_same_sender"][0]["index"], 0)

    def test_native_output_and_different_router_recipient_are_distinct_limits(self):
        self.assertEqual(output_limit("swapExactTokensForETH", "0xa", "0xa", 1, 1)[0], "NATIVE_ETH_EXTRACTOR_UNSUPPORTED")
        self.assertEqual(output_limit("swapExactETHForTokens", "0xa", "0xb", 1, 1)[0], "ROUTER_RECIPIENT_DIFFERS_FROM_SENDER")

    def test_reverted_victim_has_no_comparable_delta(self):
        self.assertEqual(output_limit("swapExactTokensForETH", "0xa", "0xb", 1, 0)[0], "VICTIM_NOT_SUCCESSFUL")

    def test_protocol_invalid_and_revert_not_counted_as_complete_output(self):
        rows = [
            dict(original_status="ORIGINAL_REPLAY_MATCHED", counterfactual_status="COUNTERFACTUAL_REPLAYED",
                 counterfactual_output_comparison={"comparable": True}),
            dict(original_status="ORIGINAL_REPLAY_MATCHED", counterfactual_status="INCONCLUSIVE",
                 counterfactual_reason_codes=["PROTOCOL_INVALID"]),
            dict(original_status="ORIGINAL_REPLAY_MATCHED", counterfactual_status="COUNTERFACTUAL_REPLAYED",
                 counterfactual_output_comparison={"comparable": False}),
            dict(original_status="INCONCLUSIVE", counterfactual_status="NOT_RUN_ORIGINAL_NOT_MATCHED"),
        ]
        s = summarize(rows)
        self.assertEqual((s["cases"], s["original_matched"], s["original_unmatched"]), (4, 3, 1))
        self.assertEqual((s["counterfactual_complete"], s["counterfactual_protocol_invalid"], s["counterfactual_other_blocked"]), (2, 1, 0))
        self.assertEqual((s["comparable_log_output"], s["complete_branch_output_unavailable"]), (1, 1))

    def test_counterfactual_cannot_hide_unmatched_original(self):
        with self.assertRaises(ValueError):
            summarize([dict(original_status="INCONCLUSIVE", counterfactual_status="COUNTERFACTUAL_REPLAYED")])

    def test_protocol_invalid_prefix_is_auditable_without_requiring_completion(self):
        block = {"transactions": [{"hash": "0x0"}, {"hash": "0x1"}, {"hash": "0x2"}, {"hash": "0x3"}]}
        resolved = {"suspected_attacker_txs": ["0x0", "0x2"]}
        report = dict(replay_status="INCONCLUSIVE", counterfactual_execution={"steps": [{"index": 1, "tx_hash": "0x1"}], "valid": False})
        self.assertEqual(validate_retained(block, resolved, report), 1)
        report["replay_status"] = "COUNTERFACTUAL_REPLAYED"
        with self.assertRaises(ValueError):
            validate_retained(block, resolved, report)

    def test_reordered_or_changed_retained_hash_is_rejected(self):
        block = {"transactions": [{"hash": "0x0"}, {"hash": "0x1"}, {"hash": "0x2"}]}
        resolved = {"suspected_attacker_txs": ["0x0"]}
        report = dict(replay_status="INCONCLUSIVE", counterfactual_execution={"steps": [{"index": 2, "tx_hash": "0x2"}]})
        with self.assertRaises(ValueError):
            validate_retained(block, resolved, report)


if __name__ == "__main__":
    unittest.main()
