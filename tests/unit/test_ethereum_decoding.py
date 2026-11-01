import secrets
import unittest

from eth.vm.forks.london.transactions import LondonTransactionBuilder
from eth_keys import keys

from sandwich_verification.replay.ethereum import fork_name, transaction_from_rpc, vm_class
from sandwich_verification.replay.witness import ReplayError


class EthereumDecodingTests(unittest.TestCase):
    def test_typed_access_list_and_dynamic_fee_signatures_round_trip(self):
        key = keys.PrivateKey(secrets.token_bytes(32))
        to = bytes([0x22])*20
        unsigned = [LondonTransactionBuilder.new_unsigned_access_list_transaction(
            chain_id=1,nonce=0,gas_price=10,gas=50000,to=to,value=0,data=b"",access_list=[]),
            LondonTransactionBuilder.new_unsigned_dynamic_fee_transaction(
            chain_id=1,nonce=0,max_priority_fee_per_gas=2,max_fee_per_gas=10,
            gas=50000,to=to,value=0,data=b"",access_list=[])]
        for kind,source in enumerate(unsigned,1):
            signed = source.as_signed_transaction(key)
            data = dict(type=hex(kind),hash="0x"+signed.hash.hex(),
                **{"from":"0x"+signed.sender.hex()},to="0x"+to.hex(),nonce="0x0",gas=hex(50000),
                value="0x0",input="0x",r=hex(signed.r),s=hex(signed.s),v=hex(signed.y_parity),
                chainId="0x1",accessList=[],gasPrice="0xa",maxFeePerGas="0xa",maxPriorityFeePerGas="0x2")
            with self.subTest(kind=kind):
                restored = transaction_from_rpc(data,LondonTransactionBuilder)
                self.assertEqual(restored.encode(),signed.encode())
                data["hash"] = "0x"+"00"*32
                with self.assertRaises(ReplayError):
                    transaction_from_rpc(data,LondonTransactionBuilder)

    def test_hardfork_is_selected_from_pinned_block_number(self):
        self.assertEqual(vm_class(13_503_172).fork,"london")
        self.assertEqual(vm_class(12_500_000).fork,"berlin")
        self.assertEqual(fork_name(13_503_172), "London")
        self.assertEqual(fork_name(12_500_000), "Berlin")
        with self.assertRaises(ReplayError):
            vm_class(15_537_394)
        with self.assertRaises(ReplayError):
            vm_class(1)


if __name__=="__main__":
    unittest.main()
