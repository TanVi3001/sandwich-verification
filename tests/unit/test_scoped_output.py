import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from scoped_output import compare_scoped_output, ROUTER_CODE_HASH_REFERENCE
from screen_public_rpc_candidates import ROUTER, WETH, SWAP_TOPIC, TRANSFER_TOPIC, WETH_WITHDRAWAL_TOPIC, PAIR_CODE_HASH_REFERENCE

TOKEN, PAIR, RECIPIENT = "0x"+"11"*20, "0x"+"22"*20, "0x"+"33"*20


def topic(address):
    return "0x" + address[2:].rjust(64, "0")


def word(amount):
    return "0x" + f"{amount:064x}"


def logs(amount, native):
    destination = ROUTER if native else RECIPIENT
    token = WETH if native else TOKEN
    swap_data = [1, 0, 0, amount] if native else [0, 1, amount, 0]
    result = [dict(address=token, topics=[TRANSFER_TOPIC, topic(PAIR), topic(destination)], data=word(amount)),
              dict(address=PAIR, topics=[SWAP_TOPIC, topic(ROUTER), topic(destination)],
                   data="0x"+"".join(f"{n:064x}" for n in swap_data))]
    if native:
        result.append(dict(address=WETH, topics=[WETH_WITHDRAWAL_TOPIC, topic(ROUTER)], data=word(amount)))
    return result


class ScopedOutputTests(unittest.TestCase):
    def fixture(self, native=False):
        method = "swapExactTokensForETH" if native else "swapExactETHForTokens"
        path = [TOKEN, WETH] if native else [WETH, TOKEN]
        decoded = dict(method=method, path=path, recipient=RECIPIENT)
        evidence = dict(all_parent_code_proofs_verified=True, pair_code_hash=PAIR_CODE_HASH_REFERENCE,
                        factory_get_pair=PAIR, pair_token0=TOKEN, pair_token1=WETH,
                        parent_state_root="0xabc", victim_output_raw="100")
        row = dict(scope_status="SCOPE_VERIFIED", scope_evidence=evidence, victim_method=method, path="->".join(path))
        original = dict(replay_status="ORIGINAL_REPLAY_MATCHED", original_comparison={"matched": True},
                        parent_state_root="0xabc", block_hash="0xdef",
                        actual_replay={"steps": [dict(tx_hash="0xvictim", status=1, logs=logs(100, native))]})
        branch = dict(replay_status="COUNTERFACTUAL_REPLAYED", parent_state_root="0xabc", block_hash="0xdef",
                      counterfactual_execution={"execution_complete": True, "valid": True,
                       "steps": [dict(tx_hash="0xvictim", status=1, logs=logs(110, native))]})
        return row, decoded, original, branch

    def compare(self, data, runtime=ROUTER_CODE_HASH_REFERENCE):
        row, decoded, original, branch = data
        return compare_scoped_output(row, decoded, "0xvictim", original, branch, runtime)

    def test_native_eth_requires_matching_pair_transfer_swap_and_withdrawal(self):
        result = self.compare(self.fixture(True))
        self.assertTrue(result["comparable"])
        self.assertEqual((result["asset_kind"], result["asset"], result["delta_output_raw"]), ("NATIVE_ETH", "ETH", 10))
        self.assertFalse(result["independently_checked_balances"])

    def test_token_output_uses_calldata_recipient_without_assuming_sender(self):
        result = self.compare(self.fixture())
        self.assertTrue(result["comparable"])
        self.assertEqual(result["recipient"], RECIPIENT)
        self.assertEqual((result["asset"], result["actual_output_raw"], result["counterfactual_output_raw"]), (TOKEN, 100, 110))

    def test_mismatched_withdrawal_refuses_delta(self):
        data = self.fixture(True)
        data[3]["counterfactual_execution"]["steps"][0]["logs"][-1]["data"] = word(111)
        result = self.compare(data)
        self.assertFalse(result["comparable"])
        self.assertIsNone(result["delta_output_raw"])

    def test_reverted_victim_never_becomes_zero_output(self):
        data = self.fixture();data[3]["counterfactual_execution"]["steps"][0]["status"] = 0
        result = self.compare(data)
        self.assertEqual(result["reason_codes"], ["VICTIM_NOT_SUCCESSFUL"])
        self.assertIsNone(result["counterfactual_output_raw"])

    def test_invalid_branch_blocks_delta_even_with_successful_victim_logs(self):
        data = self.fixture();data[3]["replay_status"] = "INCONCLUSIVE"
        data[3]["counterfactual_execution"].update(execution_complete=False, valid=False)
        self.assertEqual(self.compare(data)["reason_codes"], ["BRANCH_NOT_VALID_COMPLETE"])

    def test_scope_or_runtime_mismatch_blocks_decoding(self):
        self.assertFalse(self.compare(self.fixture(), "0xwrong")["comparable"])
        data = self.fixture();data[2]["parent_state_root"] = "0xwrong"
        self.assertEqual(self.compare(data)["reason_codes"], ["SCOPE_CONTEXT_NOT_VERIFIED"])

    def test_multiple_swaps_or_withdrawals_are_not_summed(self):
        data = self.fixture(True)
        step = data[3]["counterfactual_execution"]["steps"][0]
        step["logs"].append(copy.deepcopy(step["logs"][-1]))
        self.assertFalse(self.compare(data)["comparable"])

    def test_original_must_agree_with_scope_receipt_amount(self):
        data = self.fixture();data[0]["scope_evidence"]["victim_output_raw"] = "101"
        self.assertEqual(self.compare(data)["reason_codes"], ["ORIGINAL_SCOPE_OUTPUT_MISMATCH"])


if __name__ == "__main__":
    unittest.main()
