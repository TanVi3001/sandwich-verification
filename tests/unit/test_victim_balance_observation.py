import unittest

from eth_hash.auto import keccak

from sandwich_verification.replay.historical import _balance_of_at_state, _observe_replay_balances


TOKEN = "0x" + "11" * 20
ACCOUNT = "0x" + "22" * 20


class FakeTransactionContext:
    def __init__(self, gas_price, origin):
        self.gas_price = gas_price
        self.origin = origin


class FakeComputationResult:
    def __init__(self, output, error=None):
        self.output = output
        self.error = error
        self.is_error = error is not None

    def get_gas_used(self):
        return 42


class FakeComputation:
    result = None
    message = None
    transaction_context = None

    @classmethod
    def apply_message(cls, state, message, transaction_context):
        cls.message = message
        cls.transaction_context = transaction_context
        return cls.result


class FakeState:
    computation_class = FakeComputation

    def __init__(self, code=b"\x00"):
        self.code = code

    def get_code(self, address):
        return self.code

    def get_balance(self, address):
        return 7

    @classmethod
    def get_transaction_context_class(cls):
        return FakeTransactionContext


class VictimBalanceObservationTests(unittest.TestCase):
    def test_balance_of_uses_static_evm_call_and_decodes_uint256(self):
        FakeComputation.result = FakeComputationResult((123).to_bytes(32, "big"))
        result = _balance_of_at_state(FakeState(), TOKEN, ACCOUNT, ACCOUNT)
        self.assertTrue(result["available"])
        self.assertEqual(result["balance_raw"], 123)
        self.assertEqual(result["runtime_code_hash"], "0x" + keccak(b"\x00").hex())
        self.assertTrue(FakeComputation.message.is_static)
        self.assertFalse(FakeComputation.message.should_transfer_value)
        self.assertEqual(FakeComputation.message.data[:4], bytes.fromhex("70a08231"))
        self.assertEqual(FakeComputation.message.data[-20:], bytes.fromhex(ACCOUNT[2:]))
        self.assertEqual(FakeComputation.transaction_context.gas_price, 0)

    def test_non_uint256_return_is_unavailable_not_zero(self):
        FakeComputation.result = FakeComputationResult(bytes(31))
        result = _balance_of_at_state(FakeState(), TOKEN, ACCOUNT, ACCOUNT)
        self.assertFalse(result["available"])
        self.assertEqual(result["reason_code"], "BALANCE_OF_BAD_RETURN")
        self.assertNotIn("balance_raw", result)

    def test_reverting_balance_of_is_unavailable_not_zero(self):
        FakeComputation.result = FakeComputationResult(b"", RuntimeError("revert"))
        result = _balance_of_at_state(FakeState(), TOKEN, ACCOUNT, ACCOUNT)
        self.assertFalse(result["available"])
        self.assertEqual(result["reason_code"], "BALANCE_OF_REVERTED")
        self.assertNotIn("balance_raw", result)

    def test_observer_reads_only_declared_native_accounts(self):
        FakeComputation.result = FakeComputationResult(bytes(32))
        result = _observe_replay_balances(FakeState(), dict(sender=ACCOUNT,
            native_balance_accounts=[ACCOUNT], token_balances=[]))
        self.assertEqual(result["native_balance_raw"], {ACCOUNT: 7})
        self.assertEqual(result["erc20_balances"], [])


if __name__ == "__main__":
    unittest.main()
