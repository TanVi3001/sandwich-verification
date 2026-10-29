"""Real bytecode execution against proof-backed local state; no archive needed."""
import copy
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from eth.db.atomic import AtomicDB
from eth.constants import BLANK_ROOT_HASH

from sandwich_verification.cli import main
from sandwich_verification.evaluation.report import digest, read_run
from sandwich_verification.ingest.rpc import RpcError
from sandwich_verification.replay.historical import replay_bundle, replay_counterfactual
from sandwich_verification.replay.witness import ReplayError, Witness, account_db_class

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT/"tests/fixtures/evm/bytecode-prefix"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def replace_source(directory, name, content):
    path = directory/name
    path.write_text(json.dumps(content),encoding="utf-8")
    manifest = load(directory/"manifest.json")
    manifest["files"][name] = digest(path)
    (directory/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")


class EVMReplayTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root/"bundle"
        shutil.copytree(FIXTURE,self.source)

    def tearDown(self):
        self.temp.cleanup()

    def run_replay(self, **kwargs):
        return replay_bundle(self.source,self.root,**kwargs)

    def test_signed_prefix_matches_hand_derived_gas_logs_nonce_balances(self):
        before = {path.name:digest(path) for path in self.source.iterdir()}
        with patch("urllib.request.urlopen") as network:
            output, report = self.run_replay()
        network.assert_not_called()
        self.assertEqual(report["kind"],"SYNTHETIC_EVM")
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED")
        self.assertTrue(report["parent_state_root_verified"])
        self.assertTrue(report["transaction_trie_root_verified"])
        self.assertTrue(report["actual_replay"]["execution_complete"])
        steps = report["actual_replay"]["steps"]
        self.assertEqual([s["gas_used"] for s in steps],[26898,22086,21006])
        self.assertEqual([s["status"] for s in steps],[1,1,0])
        self.assertEqual(steps[-1]["execution_error"],"Revert")
        self.assertEqual(len(report["original_comparison"]["balance_comparisons"]),4)
        self.assertTrue(all(item["matched"] for item in report["original_comparison"]["balance_comparisons"]))
        self.assertIsNone(report["effect"])
        self.assertIsNone(report["counterfactual_execution"])
        self.assertEqual(report["verdict"],"INCONCLUSIVE")
        self.assertEqual(before,{path.name:digest(path) for path in self.source.iterdir()})
        manifest = load(output/"manifest.json")
        self.assertEqual(manifest["witness_rpc_calls"],0)
        self.assertTrue(manifest["offline_replay"])
        self.assertEqual(read_run(output)[0],report)

    def test_source_checksum_tampering_is_rejected_before_execution(self):
        (self.source/"block.json").write_text("{}",encoding="utf-8")
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertIsNone(report["actual_replay"])

    def test_original_receipt_mismatch_stops_at_first_transaction(self):
        receipt = load(self.source/"prefix_receipt_0000.json")
        receipt["gasUsed"] = hex(int(receipt["gasUsed"],16)+1)
        replace_source(self.source,"prefix_receipt_0000.json",receipt)
        _,report = self.run_replay()
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MISMATCH")
        self.assertEqual(len(report["actual_replay"]["steps"]),1)
        self.assertFalse(report["actual_replay"]["execution_complete"])
        self.assertIsNone(report["effect"])

    def test_missing_receipt_status_does_not_default_to_zero(self):
        receipt = load(self.source/"prefix_receipt_0000.json")
        del receipt["status"]
        replace_source(self.source,"prefix_receipt_0000.json",receipt)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertNotEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED")

    def test_missing_storage_proof_does_not_default_to_zero(self):
        cache = load(self.source/"state-witness.json")
        cache["entries"] = [e for e in cache["entries"] if not(e["method"]=="eth_getProof" and e["params"][1])]
        replace_source(self.source,"state-witness.json",cache)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertIn("Offline witness missing",report["detail"])
        self.assertFalse(report["actual_replay"]["execution_complete"])

    def test_account_claim_must_match_merkle_proof(self):
        cache = load(self.source/"state-witness.json")
        for entry in cache["entries"]:
            if entry["method"]=="eth_getProof":
                entry["result"]["balance"] = "0xdeadbeef"
        replace_source(self.source,"state-witness.json",cache)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertIn("Invalid EIP-1186 proof",report["detail"])

    def test_storage_claim_must_match_merkle_proof(self):
        cache = load(self.source/"state-witness.json")
        for entry in cache["entries"]:
            if entry["method"]=="eth_getProof" and entry["params"][1]:
                entry["result"]["storageProof"][0]["value"] = "0x0"
        replace_source(self.source,"state-witness.json",cache)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])

    def test_bytecode_must_match_proven_code_hash(self):
        cache = load(self.source/"state-witness.json")
        for entry in cache["entries"]:
            if entry["method"]=="eth_getCode":
                entry["result"] = "0x00"
        replace_source(self.source,"state-witness.json",cache)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertIn("Bytecode does not match",report["detail"])

    def test_parent_root_mismatch_in_witness_is_rejected(self):
        cache = load(self.source/"state-witness.json")
        cache["parent_state_root"] = "0x"+"ab"*32
        replace_source(self.source,"state-witness.json",cache)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["MISSING_STATE"])
        self.assertIsNone(report["actual_replay"])

    def test_raw_transaction_cannot_be_changed(self):
        replace_source(self.source,"raw_tx_0000.json","0x01")
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["INSUFFICIENT_EVIDENCE"])
        self.assertEqual(report["actual_replay"]["steps"],[])

    def test_full_transaction_trie_root_is_verified(self):
        block = load(self.source/"block.json")
        block["transactions"].pop()
        replace_source(self.source,"block.json",block)
        _,report = self.run_replay()
        self.assertIn("transaction trie root mismatch",report["detail"])

    def test_signed_fields_can_reconstruct_exact_raw_transaction(self):
        manifest = load(self.source/"manifest.json")
        for i in range(3):
            del manifest["files"][f"raw_tx_{i:04d}.json"]
        (self.source/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        _,report = self.run_replay()
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED")

    def test_balance_mismatch_is_reported_without_effect(self):
        observations = load(self.source/"expected-balances.json")
        observations["accounts"][0]["balance"] = "0x0"
        replace_source(self.source,"expected-balances.json",observations)
        _,report = self.run_replay()
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MISMATCH")
        self.assertIsNone(report["effect"])

    def test_nonce_invalidity_is_not_repaired(self):
        from scripts.build_evm_fixture import build
        bad = build(self.root/"bad-nonce",initial_nonce=1)
        _,report = replay_bundle(bad,self.root)
        self.assertEqual(report["reason_codes"],["PROTOCOL_INVALID"])
        self.assertFalse(report["actual_replay"]["valid"])

    def test_removal_branch_retains_remaining_order_and_does_not_compare_original_receipts(self):
        block = load(self.source/"block.json")
        removed = block["transactions"][2]["hash"]
        _,report = self.run_replay(removed_transactions={removed})
        branch = report["counterfactual_execution"]
        self.assertEqual(report["replay_status"],"COUNTERFACTUAL_REPLAYED")
        self.assertIsNone(report["actual_replay"])
        self.assertIsNone(report["original_comparison"])
        self.assertEqual([step["index"] for step in branch["steps"]],[0,1])
        self.assertEqual(branch["removed_transactions"],[{"tx_hash":removed,"index":2}])
        self.assertTrue(branch["execution_complete"])
        self.assertTrue(branch["receipt_comparison_performed"] is False)

    def test_removal_branch_does_not_repair_nonce_gaps(self):
        block = load(self.source/"block.json")
        removed = block["transactions"][1]["hash"]
        _,report = self.run_replay(removed_transactions={removed})
        self.assertEqual(report["reason_codes"],["PROTOCOL_INVALID"])
        self.assertFalse(report["counterfactual_execution"]["valid"])
        self.assertEqual([step["index"] for step in report["counterfactual_execution"]["steps"]],[0])

    def test_counterfactual_cli_gate_rejects_synthetic_original_run(self):
        original_run, report = self.run_replay()
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED")
        with self.assertRaises(ReplayError) as raised:
            replay_counterfactual(self.source,self.root,original_run)
        self.assertEqual(raised.exception.code,"INSUFFICIENT_EVIDENCE")

    def test_post_merge_context_is_explicitly_unsupported(self):
        block = load(self.source/"block.json")
        block["number"] = hex(15_537_394)
        replace_source(self.source,"block.json",block)
        _,report = self.run_replay()
        self.assertEqual(report["reason_codes"],["OUT_OF_SCOPE"])

    def test_bounded_live_witness_can_be_reused_fully_offline(self):
        cache = load(self.source/"state-witness.json")
        responses = {Witness.key(e["method"],e["params"]):e["result"] for e in cache["entries"]}
        manifest = load(self.source/"manifest.json")
        del manifest["files"]["state-witness.json"]
        (self.source/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        rpc = Mock()
        rpc.call.side_effect = lambda method,params:copy.deepcopy(responses[Witness.key(method,params)])
        output,report = self.run_replay(rpc=rpc,max_calls=20)
        self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED")
        self.assertGreater(rpc.call.call_count,0)
        self.assertLessEqual(rpc.call.call_count,20)
        _,offline = self.run_replay(witness_path=output/"state-witness.json")
        self.assertEqual(offline["replay_status"],"ORIGINAL_REPLAY_MATCHED")
        self.assertEqual(report["actual_replay"],offline["actual_replay"])
        rpc.reset_mock()
        _,blocked = self.run_replay(rpc=rpc,max_calls=0)
        self.assertEqual(blocked["reason_codes"],["MISSING_STATE"])
        rpc.call.assert_not_called()

    def test_proven_absence_differs_from_missing_evidence(self):
        cache = load(self.source/"state-witness.json")
        witness = Witness(cache["parent_hash"],cache["parent_state_root"],cache)
        database = account_db_class(witness)(AtomicDB(),witness.state_root)
        self.assertEqual(database.get_balance(bytes([0x44])*20),0)
        self.assertFalse(database.account_exists(bytes([0x44])*20))
        with self.assertRaises(ReplayError):
            database.get_balance(bytes([0x55])*20)

    def test_absent_account_zero_hash_encoding_requires_valid_absence_proof(self):
        address = "0x"+"44"*20
        parent_hash = "0x"+"11"*32
        state_root = "0x"+BLANK_ROOT_HASH.hex()
        entry = {"method":"eth_getProof", "params":[address,[],
            {"blockHash":parent_hash,"requireCanonical":True}],
            "result":{"address":address,"balance":"0x0","nonce":"0x0",
                "codeHash":"0x"+"00"*32,"storageHash":"0x"+"00"*32,
                "accountProof":[],"storageProof":[]}}
        cache = {"format":"eip1186-cache-v1","parent_hash":parent_hash,
            "parent_state_root":state_root,"entries":[entry]}
        witness = Witness(parent_hash,state_root,cache)
        account,_ = witness.proof(bytes.fromhex(address[2:]),[])
        self.assertEqual((account.balance,account.nonce),(0,0))
        entry["result"]["balance"] = "0x1"
        with self.assertRaises(ReplayError):
            Witness(parent_hash,state_root,cache).proof(bytes.fromhex(address[2:]),[])

    def test_proven_zero_storage_is_allowed(self):
        cache = load(self.source/"state-witness.json")
        entry = next(copy.deepcopy(e) for e in cache["entries"] if e["method"]=="eth_getProof" and e["params"][1])
        # A mismatching leaf is a valid absence proof for another key in this
        # one-leaf storage trie; zero is accepted only after verifying that proof.
        entry["params"][1] = ["0x1"]
        entry["result"]["storageProof"][0].update(key="0x1",value="0x0")
        cache["entries"].append(entry)
        witness = Witness(cache["parent_hash"],cache["parent_state_root"],cache)
        database = account_db_class(witness)(AtomicDB(),witness.state_root)
        self.assertEqual(database.get_storage(bytes([0x22])*20,1),0)

    def test_cli_evm_demo_and_offline_missing_bundle_exit_codes(self):
        with patch("sys.stdout",new_callable=io.StringIO) as output:
            code = main(["--root",str(ROOT),"evm-demo"])
        self.assertEqual(code,0)
        self.assertEqual(json.loads(output.getvalue())["replay_status"],"ORIGINAL_REPLAY_MATCHED")
        with patch("sys.stdout",new_callable=io.StringIO) as output:
            code = main(["--root",str(self.root),"replay-actual",str(self.root/"missing"),"--offline"])
        self.assertEqual(code,2)
        self.assertEqual(json.loads(output.getvalue())["replay_status"],"INCONCLUSIVE")

    def test_typed_prefixes_execute_and_price_fees_correctly(self):
        from scripts.build_evm_fixture import build
        for kind in (1,2):
            with self.subTest(kind=kind):
                source=build(self.root/f"typed-{kind}",envelope_type=kind)
                _,report=replay_bundle(source,self.root)
                self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MATCHED",report.get("detail"))
                self.assertTrue(all(item["matched"] for item in report["original_comparison"]["balance_comparisons"]))

    def test_victim_balance_observation_reads_state_at_transaction_boundary(self):
        block = load(self.source/"block.json")
        sender = block["transactions"][0]["from"]
        spec = dict(victim_tx=block["transactions"][0]["hash"], sender=sender,
                    recipient=sender, native_balance_accounts=[sender], token_balances=[])
        _, report = self.run_replay(balance_observation=spec, victim_horizon_only=True)
        self.assertEqual(report["replay_status"], "VICTIM_PREFIX_REPLAYED")
        observation = report["victim_balance_observation"]
        self.assertEqual(observation["status"], "COMPLETE")
        details = observation["observation"]
        self.assertEqual(details["victim_index"], 0)
        self.assertEqual(details["before"]["native_balance_raw"][sender.lower()], 10**18)
        self.assertEqual(details["after"]["native_balance_raw"][sender.lower()], 10**18-26898*10)
        self.assertTrue(report["actual_replay"]["execution_complete"])
        self.assertFalse(report["actual_replay"]["full_block_execution_complete"])
        self.assertEqual(report["original_comparison"]["horizon_kind"], "THROUGH_VICTIM")

    def test_victim_prefix_counterfactual_ignores_only_later_suspects_for_horizon(self):
        block = load(self.source/"block.json")
        sender = block["transactions"][0]["from"]
        spec = dict(victim_tx=block["transactions"][0]["hash"], sender=sender,
                    recipient=sender, native_balance_accounts=[sender], token_balances=[])
        later_hash = block["transactions"][2]["hash"]
        _, report = self.run_replay(removed_transactions={later_hash},
            balance_observation=spec, victim_horizon_only=True)
        execution = report["counterfactual_execution"]
        self.assertEqual(report["replay_status"], "VICTIM_PREFIX_REPLAYED")
        self.assertEqual([step["index"] for step in execution["steps"]], [0])
        self.assertEqual(execution["removed_transactions_after_horizon"], [{"tx_hash": later_hash, "index": 2}])
        self.assertTrue(execution["execution_complete"])
        self.assertFalse(execution["full_block_execution_complete"])

    def test_blockhash_uses_pinned_parent_and_missing_ancestors_fail(self):
        from scripts.build_evm_fixture import build
        for distance in (1,2):
            with self.subTest(distance=distance):
                target=13_000_001-distance
                code=bytes.fromhex("62"+format(target,"06x")+"4060005260206000f3")
                source=build(self.root/f"blockhash-{distance}",contract_code=code)
                _,report=replay_bundle(source,self.root)
                if distance==1:
                    expected=load(source/"parent.json")["hash"]
                    self.assertEqual(report["actual_replay"]["steps"][0]["return_data"],expected)
                    # Hand-derived fixture observations are for another program;
                    # the original-comparison gate must detect that difference.
                    self.assertEqual(report["replay_status"],"ORIGINAL_REPLAY_MISMATCH")
                else:
                    self.assertEqual(report["reason_codes"],["MISSING_STATE"])

    def test_unlabelled_provenance_is_not_assumed_to_be_mainnet(self):
        manifest=load(self.source/"manifest.json")
        del manifest["data_kind"]
        (self.source/"manifest.json").write_text(json.dumps(manifest),encoding="utf-8")
        _,report=self.run_replay()
        self.assertEqual(report["kind"],"EVM_PREFIX_UNCLASSIFIED")
        self.assertEqual(report["reason_codes"],["INSUFFICIENT_EVIDENCE"])


if __name__=="__main__":
    unittest.main()
