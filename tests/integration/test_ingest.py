import copy
import io
import json
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

from sandwich_verification.cli import main
from sandwich_verification.ingest.manifest import check_bundle
from sandwich_verification.ingest.fetch import collect
from sandwich_verification.ingest.rpc import RpcClient, RpcError, RpcPool
from sandwich_verification.schemas import load_case

ROOT = Path(__file__).resolve().parents[2]


class FixtureRPC:
    """Fabricated transport data for ingestion tests, never a historical fixture."""
    source = "https://fixture.invalid"
    calls = 0
    bytes_received = 0

    def __init__(self, cross_block=False, bad_parent=False, bad_receipt=False, raw_unavailable=False,
                 bulk_unavailable=False):
        self.seed = load_case(ROOT / "data" / "manifests" / "R0.seed.json")
        self.hashes = [self.seed.suspected_attacker_txs[0], self.seed.victim_tx,
                       self.seed.suspected_attacker_txs[1]]
        self.cross_block, self.bad_parent = cross_block, bad_parent
        self.bad_receipt, self.raw_unavailable = bad_receipt, raw_unavailable
        self.bulk_unavailable = bulk_unavailable
        self.requested = []

    def call(self, method, params):
        self.calls += 1
        self.requested.append((method, params))
        block_hash, parent = "0x"+"a"*64, "0x"+"b"*64
        txs = [dict(hash=h, transactionIndex=hex(i), blockHash=block_hash,
                    blockNumber="0xa", **{"from": "0x"+"1"*40}) for i, h in enumerate(self.hashes)]
        if self.cross_block:
            txs[0]["blockHash"] = parent
        if method == "eth_chainId":
            return "0x1"
        if method == "web3_clientVersion":
            return "TEST_DOUBLE_NOT_ETHEREUM"
        if method == "eth_getTransactionByHash":
            return copy.deepcopy(txs[self.hashes.index(params[0])])
        if method == "eth_getTransactionReceipt":
            i = self.hashes.index(params[0])
            return dict(transactionHash=params[0], transactionIndex=hex(i), blockNumber="0xa",
                        blockHash=parent if self.bad_receipt else block_hash, status="0x1", gasUsed="0x5208", logs=[])
        if method == "eth_getBlockReceipts":
            if self.bulk_unavailable:
                raise RpcError("RPC rejected eth_getBlockReceipts (code -32601)")
            return [dict(transactionHash=h, transactionIndex=hex(i), blockNumber="0xa",
                         blockHash=block_hash, status="0x1", gasUsed="0x5208", logs=[])
                    for i, h in enumerate(self.hashes)]
        if method == "eth_getBlockByHash":
            if params[0] == block_hash:
                return dict(hash=block_hash, parentHash=parent, number="0xa", transactions=txs)
            return dict(hash=parent, number="0x8" if self.bad_parent else "0x9", transactions=[])
        if method == "eth_getRawTransactionByHash":
            if self.raw_unavailable:
                raise RpcError("RPC rejected eth_getRawTransactionByHash (code -32601)")
            return "0x01"
        if method == "eth_getBalance":
            self.assert_hash_pinned = params[1] == {"blockHash": parent, "requireCanonical": True}
            return "0x10"
        raise AssertionError("Unexpected RPC method")


class IngestTests(unittest.TestCase):
    def test_snapshot_is_bounded_checksummed_and_not_called_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            rpc = FixtureRPC()
            path, manifest = collect(rpc.seed, rpc, Path(tmp))
            self.assertEqual(manifest["status"], "PARTIAL")
            self.assertFalse(manifest["original_replay_performed"])
            self.assertFalse(manifest["scope_verified"])
            self.assertTrue(manifest["historical_balance_probe_passed"])
            self.assertTrue(rpc.assert_hash_pinned)
            self.assertIn(("eth_getBlockReceipts", ["0x"+"a"*64]), rpc.requested)
            self.assertTrue(check_bundle(path)["valid"])
            self.assertEqual(len(list(path.glob("prefix_receipt_*.json"))), 3)
            self.assertTrue(all(method in RpcClient.METHODS for method, _ in rpc.requested))

    def test_bad_chain_data_retains_partial_files_and_blocks(self):
        for options in ({"cross_block": True}, {"bad_parent": True}, {"bad_receipt": True}):
            with self.subTest(options=options), tempfile.TemporaryDirectory() as tmp:
                rpc = FixtureRPC(**options)
                path, manifest = collect(rpc.seed, rpc, Path(tmp))
                self.assertEqual(manifest["status"], "BLOCKED")
                self.assertTrue(check_bundle(path)["valid"])
                self.assertTrue(manifest["issues"])

    def test_transaction_bound_prevents_prefix_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            rpc = FixtureRPC()
            path, manifest = collect(rpc.seed, rpc, Path(tmp), max_transactions=2)
            self.assertEqual(manifest["status"], "BLOCKED")
            self.assertFalse(list(path.glob("prefix_receipt_*.json")))

    def test_missing_raw_transactions_are_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            rpc = FixtureRPC(raw_unavailable=True)
            _, manifest = collect(rpc.seed, rpc, Path(tmp))
            self.assertEqual(manifest["status"], "PARTIAL")
            self.assertEqual(len(manifest["issues"]), 3)

    def test_optional_raw_transactions_can_be_skipped_and_bulk_receipts_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            rpc = FixtureRPC(bulk_unavailable=True)
            path, manifest = collect(rpc.seed, rpc, Path(tmp), include_raw_transactions=False, full_block=True)
            self.assertEqual(manifest["status"], "PARTIAL")
            self.assertFalse(manifest["raw_transactions_requested"])
            self.assertTrue(manifest["full_block_requested"])
            self.assertEqual(len(list(path.glob("prefix_receipt_*.json"))), 3)
            resolved = json.loads((path/"resolved_case.json").read_text(encoding="utf-8"))
            self.assertTrue(resolved["full_block_requested"])
            self.assertFalse(list(path.glob("raw_tx_*.json")))
            self.assertTrue(any("bulk block receipts unavailable" in issue for issue in manifest["issues"]))

    def test_rpc_redacts_url_credentials_and_error_body(self):
        secret = "PRIVATE_KEY_IN_URL"
        rpc = RpcClient(f"https://user:{secret}@example.com/api/{secret}?key={secret}")
        self.assertEqual(rpc.source, "https://example.com")
        with patch("urllib.request.urlopen", side_effect=urllib.error.URLError(secret)):
            with self.assertRaises(RpcError) as raised:
                rpc.call("eth_chainId", [])
        self.assertNotIn(secret, str(raised.exception))
        response = io.BytesIO(json.dumps({"jsonrpc": "2.0", "id": 2,
            "error": {"code": -32000, "message": secret}}).encode())
        with patch("urllib.request.urlopen", return_value=response):
            with self.assertRaises(RpcError) as raised:
                rpc.call("eth_chainId", [])
        self.assertNotIn(secret, str(raised.exception))

    def test_rpc_forbids_transaction_submission(self):
        rpc = RpcClient("http://127.0.0.1:8545")
        with patch("urllib.request.urlopen") as network:
            with self.assertRaises(RpcError):
                rpc.call("eth_sendRawTransaction", ["0x01"])
            network.assert_not_called()

    def test_rpc_rejects_response_id_mismatch(self):
        response = io.BytesIO(b'{"jsonrpc":"2.0","id":99,"result":"0x1"}')
        with patch("urllib.request.urlopen", return_value=response), self.assertRaises(RpcError):
            RpcClient("https://fixture.invalid").call("eth_chainId", [])

    def test_rpc_pool_round_robins_and_fails_over_without_exposing_urls(self):
        class Client:
            def __init__(self, source, fail=False):
                self.source, self.fail, self.calls, self.bytes_received = source, fail, 0, 0
            def call(self, method, params):
                self.calls += 1
                if self.fail:
                    raise RpcError("read unavailable")
                return method

        primary = Client("https://one.example", fail=True)
        fallback = Client("https://two.example")
        pool = RpcPool([primary, fallback])
        self.assertEqual(pool.call("eth_chainId", []), "eth_chainId")
        primary.fail = False
        self.assertEqual(pool.call("eth_chainId", []), "eth_chainId")
        self.assertEqual((primary.calls, fallback.calls), (1, 2))
        self.assertEqual(pool.calls, 3)
        self.assertEqual(pool.source, "https://one.example;https://two.example")

    def test_cli_missing_rpc_makes_no_calls(self):
        with patch.dict("os.environ", {}, clear=True), patch("urllib.request.urlopen") as network, patch("sys.stdout", new_callable=io.StringIO) as output:
            code = main(["collect", str(ROOT / "data" / "manifests" / "R0.seed.json")])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(output.getvalue())["network_calls"], 0)
        network.assert_not_called()


if __name__ == "__main__":
    unittest.main()
