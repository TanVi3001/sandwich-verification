"""Orchestration gates and lifetime request budgets; no historical RPC is used."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import resume_pilot_batch as batch


class ResumePilotTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.addCleanup(patch.stopall)
        patch.object(batch, "REPO", self.root).start()
        patch.object(batch, "emit").start()
        patch.object(batch, "check_bundle", return_value={"valid": True}).start()
        self.sidecar = patch.object(batch, "scope_sidecar", return_value={"path": "scope.json", "sha256": "a"}).start()
        self.bundle = self.root / "bundle"
        self.bundle.mkdir()
        (self.bundle / "manifest.json").write_text("{}")
        (self.bundle / "block.json").write_text(json.dumps({"transactions": [{"hash": f"0x{i}"} for i in range(3)]}))
        (self.bundle / "resolved_case.json").write_text(json.dumps({"suspected_attacker_txs": ["0x0", "0x2"]}))
        self.prior = self.root / "prior"
        self.prior.mkdir()
        (self.prior / "manifest.json").write_text(json.dumps({"witness_rpc_calls": 1000, "offline_replay": False}))
        (self.prior / "report.json").write_text("{}")
        self.row = dict(case_id="CASE", primary_stratum="adjacent", bundle="bundle", original_run="prior",
                        original_status="INCONCLUSIVE", full_block_transactions=3,
                        bundle_manifest_sha256=batch.digest(self.bundle / "manifest.json"))
        self.checkpoint = self.root / "checkpoint"
        self.rpc = Mock()
        self.counter = 0

        def fake_record(path):
            m = batch.load(path / "manifest.json")
            return dict(path=batch.relative(path), manifest_sha256=batch.digest(path / "manifest.json"),
                        report_sha256=batch.digest(path / "report.json"), witness_sha256="witness",
                        witness_rpc_calls=m["witness_rpc_calls"], offline=m["offline_replay"])

        patch.object(batch, "run_record", side_effect=fake_record).start()

    def output(self, report, calls=0, offline=True):
        self.counter += 1
        p = self.root / f"run-{self.counter}"
        p.mkdir()
        (p / "report.json").write_text(json.dumps(report))
        (p / "manifest.json").write_text(json.dumps({"witness_rpc_calls": calls, "offline_replay": offline}))
        (p / "state-witness.json").write_text("null")
        return p, report

    @staticmethod
    def matched():
        return dict(replay_status="ORIGINAL_REPLAY_MATCHED", original_comparison={"matched": True, "compared_transactions": 3},
                    victim_token_output={"amount_raw": 9})

    @staticmethod
    def branch():
        return dict(replay_status="COUNTERFACTUAL_REPLAYED", counterfactual_execution={"execution_complete": True,
                    "steps": [{"index": 1, "tx_hash": "0x1"}]}, victim_output_comparison={"comparable": True})

    def execute(self, **kwargs):
        return batch.process_case(self.row, {}, self.root / "scope.json", self.checkpoint, self.rpc, maximum=5, **kwargs)

    def test_original_failure_never_opens_scope_or_counterfactual_and_checkpoint_skips(self):
        failure = dict(replay_status="INCONCLUSIVE", reason_codes=["MISSING_STATE"], detail="Witness RPC request budget exhausted")
        replay = patch.object(batch, "replay_bundle", return_value=self.output(failure, 5, False)).start()
        cf = patch.object(batch, "replay_counterfactual").start()
        result = self.execute()
        self.assertEqual(result["outcome"], "ORIGINAL_BLOCKED")
        self.assertEqual(result["new_witness_rpc_calls"], 5)
        self.sidecar.assert_not_called()
        cf.assert_not_called()
        self.assertEqual(self.execute(), result)
        self.assertEqual(replay.call_count, 1)

    def test_shared_budget_and_offline_gates(self):
        original = patch.object(batch, "replay_bundle", side_effect=[self.output(self.matched(), 4, False),
                                                                    self.output(self.matched())]).start()
        missing = dict(replay_status="INCONCLUSIVE", reason_codes=["MISSING_STATE"], detail="Offline witness missing eth_getProof")
        cf = patch.object(batch, "replay_counterfactual", side_effect=[self.output(missing),
                            self.output(self.branch(), 1, False), self.output(self.branch())]).start()
        result = self.execute()
        self.assertEqual(result["outcome"], "REPLAY_PIPELINE_COMPLETE")
        self.assertEqual(result["new_witness_rpc_calls"], 5)
        self.assertEqual(original.call_args_list[0].args[-1], 5)
        self.assertIsNone(original.call_args_list[1].args[2])
        self.assertEqual([c.args[-1] for c in cf.call_args_list], [0, 1, 0])
        phases = [batch.load(p)["phase"] for p in sorted(self.checkpoint.glob("stage-*.json"))]
        self.assertLess(phases.index("ORIGINAL_OFFLINE"), phases.index("COUNTERFACTUAL_OFFLINE"))

    def test_protocol_invalid_is_recorded_without_nonce_repair_or_retry(self):
        patch.object(batch, "replay_bundle", side_effect=[self.output(self.matched(), 2, False), self.output(self.matched())]).start()
        invalid = dict(replay_status="INCONCLUSIVE", reason_codes=["PROTOCOL_INVALID"], detail="Signed transaction fails validation")
        cf = patch.object(batch, "replay_counterfactual", return_value=self.output(invalid)).start()
        self.assertEqual(self.execute()["outcome"], "COUNTERFACTUAL_PROTOCOL_INVALID")
        self.assertEqual(cf.call_count, 1)

    def test_offline_original_mismatch_blocks_removal(self):
        patch.object(batch, "replay_bundle", side_effect=[self.output(self.matched(), 1, False),
                          self.output({"replay_status": "INCONCLUSIVE", "reason_codes": ["ORIGINAL_REPLAY_MISMATCH"]})]).start()
        cf = patch.object(batch, "replay_counterfactual").start()
        self.assertEqual(self.execute()["outcome"], "OFFLINE_ORIGINAL_NOT_REPRODUCED")
        self.sidecar.assert_not_called()
        cf.assert_not_called()

    def test_rpc_failure_retry_reuses_failed_run_witness(self):
        error = dict(replay_status="INCONCLUSIVE", reason_codes=["MISSING_STATE"], detail="RPC transport or JSON error for eth_getProof")
        failed = self.output(error, 1, False)
        original = patch.object(batch, "replay_bundle", side_effect=[failed, self.output(self.matched(), 2, False), self.output(self.matched())]).start()
        patch.object(batch, "replay_counterfactual", return_value=self.output(self.branch())).start()
        self.assertEqual(self.execute()["outcome"], "REPLAY_PIPELINE_COMPLETE")
        self.assertEqual(original.call_args_list[1].args[3], failed[0] / "state-witness.json")
        self.assertEqual(original.call_args_list[1].args[-1], 4)

    def test_blocked_checkpoint_can_resume_with_only_unspent_budget(self):
        error = dict(replay_status="INCONCLUSIVE", reason_codes=["MISSING_STATE"], detail="RPC transport or JSON error for eth_getProof")
        first = patch.object(batch, "replay_bundle", return_value=self.output(error, 1, False)).start()
        self.assertEqual(self.execute(online_attempts=1)["outcome"], "ORIGINAL_BLOCKED")
        first.side_effect = [self.output(self.matched(), 2, False), self.output(self.matched())]
        patch.object(batch, "replay_counterfactual", return_value=self.output(self.branch())).start()
        result = self.execute(retry_blocked=True)
        self.assertEqual(result["outcome"], "REPLAY_PIPELINE_COMPLETE")
        self.assertEqual(result["new_witness_rpc_calls"], 3)
        self.assertEqual(first.call_args_list[1].args[-1], 4)

    def test_budget_overrun_rejected(self):
        with self.assertRaises(ValueError):
            batch.remaining_budget([{"run": {"witness_rpc_calls": 6}}], 5)

    def test_memory_error_can_retry_offline_from_closed_original_without_reacquisition(self):
        online = self.output(self.matched(), 2, False)
        original = patch.object(batch, "replay_bundle", side_effect=[online, self.output(self.matched())]).start()
        error = dict(replay_status="INCONCLUSIVE", reason_codes=["EXECUTION_ERROR"], detail="EVM stopped: MemoryError")
        cf = patch.object(batch, "replay_counterfactual", side_effect=[self.output(error), self.output(self.branch())]).start()
        self.assertEqual(self.execute()["outcome"], "COUNTERFACTUAL_BLOCKED")
        result = self.execute(retry_blocked=True)
        self.assertEqual((result["outcome"], result["new_witness_rpc_calls"]), ("REPLAY_PIPELINE_COMPLETE", 2))
        self.assertEqual(original.call_count, 2)
        self.assertIsNone(cf.call_args_list[1].args[3])
        self.assertEqual(cf.call_args_list[1].args[4], online[0] / "state-witness.json")
        self.assertEqual(cf.call_args_list[1].args[-1], 0)


if __name__ == "__main__":
    unittest.main()
