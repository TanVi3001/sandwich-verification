"""Small read-only JSON-RPC client; endpoint credentials never enter artifacts."""
import json
import urllib.error
import urllib.parse
import urllib.request
from itertools import count


class RpcError(Exception):
    pass


class RpcClient:
    METHODS = frozenset({"eth_call", "eth_chainId", "web3_clientVersion", "eth_getTransactionByHash",
                         "eth_getTransactionReceipt", "eth_getBlockReceipts", "eth_getBlockByHash", "eth_getBalance",
                         "eth_getCode", "eth_getProof", "eth_getStorageAt",
                         "eth_getRawTransactionByHash", "debug_traceTransaction"})

    def __init__(self, endpoint: str, timeout: float = 20):
        parts = urllib.parse.urlsplit(endpoint)
        if parts.scheme != "https" and not (
            parts.scheme == "http" and parts.hostname in {"localhost", "127.0.0.1", "::1"}
        ):
            raise ValueError("RPC must use HTTPS, or HTTP on loopback")
        if not parts.hostname:
            raise ValueError("RPC needs a hostname")
        self.endpoint, self.timeout = endpoint, timeout
        self.source = f"{parts.scheme}://{parts.hostname}"  # no userinfo, path or query
        self.calls = 0
        self.bytes_received = 0

    def call(self, method: str, params: list):
        if method not in self.METHODS:
            raise RpcError("RPC method is outside the read-only allowlist")
        self.calls += 1
        request = urllib.request.Request(self.endpoint,
            data=json.dumps(dict(jsonrpc="2.0", id=self.calls, method=method, params=params)).encode(),
            headers={"Content-Type": "application/json", "User-Agent": "NCKH_BlockChain/0.1"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = response.read(16 * 1024 * 1024 + 1)
            self.bytes_received += len(payload)
            if len(payload) > 16 * 1024 * 1024:
                raise RpcError("RPC response exceeds 16 MiB limit")
            data = json.loads(payload)
        except (OSError, ValueError, urllib.error.URLError):
            # Raw exception text and server messages can echo API credentials.
            raise RpcError(f"RPC transport or JSON error for {method}") from None
        if not isinstance(data, dict) or data.get("id") != self.calls or data.get("jsonrpc") != "2.0":
            raise RpcError(f"Invalid RPC envelope for {method}")
        if "error" in data:
            code = data["error"].get("code") if isinstance(data["error"], dict) else None
            safe_code = code if type(code) is int else "unknown"
            raise RpcError(f"RPC rejected {method} (code {safe_code})")
        if data.get("result") is None:
            raise RpcError(f"RPC returned no result for {method}")
        return data["result"]


class RpcPool:
    """Round-robin read-only endpoints with per-call failover."""

    def __init__(self, clients):
        if not clients:
            raise ValueError("RPC pool needs at least one endpoint")
        self.clients = tuple(clients)
        self._next = count()

    @property
    def calls(self):
        return sum(client.calls for client in self.clients)

    @property
    def bytes_received(self):
        return sum(client.bytes_received for client in self.clients)

    @property
    def source(self):
        return ";".join(client.source for client in self.clients)

    def call(self, method: str, params: list):
        first = next(self._next) % len(self.clients)
        last_error = None
        for offset in range(len(self.clients)):
            client = self.clients[(first + offset) % len(self.clients)]
            try:
                return client.call(method, params)
            except RpcError as error:
                last_error = error
        raise last_error
