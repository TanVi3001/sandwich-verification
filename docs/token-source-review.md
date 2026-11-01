# Token source/runtime review ? 2026-10-28

## Qualification rule

A token is eligible for the strict one-hop pilot only when its verified source shows ordinary exact-amount transfer behavior, the explorer marks the source as an exact match, the parent-root code proof agrees with the reviewed runtime hash, and the victim receipt's output `Transfer` agrees with the Uniswap V2 `Swap` event. The gate pins the approved runtime hash; registry membership alone is not enough.

The versioned registry is [`data/manifests/token-scope-registry.json`](../data/manifests/token-scope-registry.json). It contains the source URL, transfer review, expected runtime hash, and SHA-256 values for archived Solidity source files. The ten newly reviewed source sets are archived under [`data/research/token-sources/`](../data/research/token-sources/). Parent-state code/proof snapshots and per-case scope witnesses remain under ignored `data/raw/` and are referenced by their manifests.

## Newly qualified tokens

| Token | Transfer review |
|---|---|
| BabyStarLink | OpenZeppelin ERC-20 burnable extension; ordinary inherited transfer. |
| Star Foxx | OpenZeppelin ERC-20 burnable extension; ordinary inherited transfer. |
| PHA | Direct balance movement and `Transfer` event; no transfer fee. |
| MuskCoin | OpenZeppelin ERC-20 transfer implementation. |
| Super Heavy Booster 4 | Standard ERC-20 transfer implementation. |
| BONDLY | OpenZeppelin ERC-20 transfer implementation. |
| DAO Maker DAO | Direct exact-amount balance movement and `Transfer` event. |
| Blank Token | Standard ERC-20 transfer implementation. |
| Basis Cash BAS | Inherits standard ERC-20. The apparent `Cash` transfer hook is commented out. |
| MUSH | Inherits standard ERC-20 and has an empty transfer hook. |

The registry also retains WETH, USDC, DAI, UNI, and WBTC. USDC remains separately checked as a proxy: the parent EIP-1967 implementation slot and implementation runtime hash must match the pinned FiatTokenV2 implementation.

## Excluded pending stronger evidence

- TINKU, Baby Shiba, and POGE contain fee/reflection transfer logic; Tiger King burns a fraction on transfer.
- TORN has pause/recipient allowlist behavior; BCUG can pause/freeze transfers; MUSE and HAPI are pausable. These were kept out of the strict ordinary-transfer registry rather than relying on current or parent flags.
- VGX has transfer lock/whitelist conditions; DMG adds amount-width and voting/delegation behavior.
- PAID's proxy implementation source was not verified. CARD and ASKO require separate proxy implementation review before promotion.
- Tuna Inu and MP3 do not have source/runtime exact-match confirmation.
- ZERO and SENT have special recipient/self-transfer restrictions, so they were excluded from the conservative registry even though the reviewed code does not levy a fee.

These decisions keep the screening set conservative. A token omitted here may be reviewable later with implementation-slot proofs and parent-state checks; omission is not a claim that it is malicious.

## Scope sample

The corrected rescope selected 10 candidates per structural stratum from paths composed only of registry tokens. Registry-approved availability in the pinned shard was 36 adjacent, 12 background-same-pool-swap, and 17 disagreement/revert/ambiguous candidates. The corrected scope gate passed all 30 selected cases (10 per stratum).

The earlier 23/30 result was a gate false negative for seven `swapExactTokensForETH` cases. The gate had required a token `Transfer` directly to the recipient, but canonical Router02 receives WETH from the pair, withdraws it, and transfers native ETH to the recipient. The corrected gate checks the pair-to-Router WETH `Transfer` and Router02 `Withdrawal` amounts against the pair `Swap` output. This matches the [Router02 implementation](https://github.com/Uniswap/v2-periphery/blob/master/contracts/UniswapV2Router02.sol) and [WETH9 event/withdraw implementation](https://github.com/Uniswap/v2-periphery/blob/master/contracts/test/WETH9.sol). Token runtime hashes and the pair runtime hash remain pinned and parent-proof checked. Scope pass establishes the canonical pool/router relation and observed transaction conditions; source detector roles remain hypotheses, not ground truth or attacker identity.

The corrected evidence is in the [scope run manifest](../data/manifests/rolling-shadows-expanded-run-20261028T055740Z_token_scope.json), [selected sample](../data/manifests/rolling-shadows-expanded-sample-20261028T055740Z_token_scope.csv), and [scope results](../data/manifests/rolling-shadows-expanded-scope-20261028T055740Z_token_scope.jsonl). The earlier run remains preserved for provenance.

## Additional source/runtime review ? 2026-10-29

Fifteen additional canonical token contracts were collected from Sourcify API v2 and archived with complete source files, compiler metadata, on-chain runtime snapshots, Keccak runtime hashes, and per-file SHA-256 values. Source/runtime identity was confirmed against the public BlastAPI Ethereum endpoint during collection. The archived contract manifests are under `data/research/token-sources/sourcify-*/`; the full decision/hash index is the [batch source/runtime review manifest](../data/manifests/token-source-runtime-review-expansion-20261029.json), and the allowlist additions are recorded in registry version `2026-10-29.5`.

## SHIB/USDT follow-up — 2026-11-01

SHIB was reviewed for the pinned Rolling in the Shadows shard 3 screen and added to registry version `2026-11-01.1` after the archived source and runtime matched and the ordinary transfer path was checked. The full evidence is in the [source/runtime index](../data/manifests/token-source-runtime-review-20261101T061025Z.json) and [screening disposition](../data/manifests/token-source-runtime-screening-shard3-20261101.json). This is a token-level allowlist decision; every candidate still needs parent-state code proofs and scope verification.

USDT was also reviewed and remains excluded: its source includes configurable transfer fees, pause/blacklist controls, and a replaceable transfer path, which violates the frozen ordinary-transfer rule. Its source and runtime snapshots are archived beside SHIB. These reviews did not produce a newly eligible shard 3 case after component leakage checks.

Four tokens qualified for candidate generation after transfer-path inspection:

| Token | Decision and transfer-path evidence |
|---|---|
| GNO | `GnosisToken.transfer` and `transferFrom` debit and credit the exact requested value and emit `Transfer`. |
| GRT | `GraphToken` inherits OpenZeppelin ERC20; `_transfer` moves the exact value and the inherited transfer hook is empty. Governance minting is separate. |
| LRC | `LRC_v2` moves the exact requested amount for nonzero recipients. Transfer to the zero address intentionally burns, while Router02 pair token addresses are nonzero. |
| RPL | `RocketTokenRPL` inherits OpenZeppelin ERC20Burnable and does not override ordinary transfers or the transfer hook. Inflation and legacy-token migration are separate. |

Each selected candidate still has to prove its token code hash at the block parent state root. A Sourcify current-runtime match does not replace historical proof or the transaction-level scope gate.

The following contracts were reviewed and excluded from this strict scope:

| Token | Exclusion reason |
|---|---|
| AAVE, AUDIO | Proxies; the implementation and implementation-specific transfer path are unresolved in this review. |
| BNT | Owner can disable transfers; transfer to the token contract destroys supply. |
| ENJ | Ordinary transfers are conditional on transfer-allowance/time state, with special privileged senders. |
| MANA, OGN, RSR | Owner/pauser-controlled pause can affect ordinary transfers. |
| MKR | Global stop mechanism gates token operations. |
| NMR | Emergency-stop modifier gates `transferFrom`. |
| RLC | Ordinary transfers are conditional on the token's lock state. |
| SAND | Super-operator privileges add nonstandard authority to move balances. |

These exclusions are conservative scope decisions, not claims about maliciousness or behavior at every historical block. Runtime/code changes still fail the parent-root hash gate. The collector's archived runtime is only a source-review reference; candidate-specific historical identity is established by the scope witness.
