# Post-Merge Paris cohort feasibility audit — 2026-11-02

## Decision

There is a technically plausible, sharply bounded backend extension for Ethereum mainnet's Paris era, from the first proof-of-stake block (15,537,394) through the last pre-Shanghai block (17,034,869). It would be a separately registered exploratory cohort, not an extension of the current pre-Merge estimand. No case is admitted by this audit, and no replay or counterfactual was run.

Transaction and full-block availability for the sampled ArbiNet interval is demonstrated via public RPC. Archive parent-state proof feasibility remains **OPEN / NOT YET DEMONSTRATED**: no RPC environment variable is configured, and later read-only receipt requests were rate-limited (HTTP 429/403). No EIP-1186 parent proofs or replay were produced for this source. An archive-capable endpoint and one complete original replay are required before admitting any case.

## Local implementation evidence

The pinned environment uses `py-evm 0.12.1b1`. Its installed `MainnetChain.vm_configuration` maps block 15,537,394 to `ParisVM` and block 17,034,870 to `ShanghaiVM`; `ParisVM` is present locally. The project nevertheless rejects every block at or after 15,537,394 in `src/sandwich_verification/replay/ethereum.py::vm_class`.

The existing RPC-header parser selects `LondonBlockHeader` whenever `baseFeePerGas` is present. The installed London header has the 16 fields used by the Paris execution payload. The first Shanghai block adds `withdrawalsRoot`; therefore the existing parser must not be used beyond the Paris boundary without implementing and validating Shanghai's added header/body fields and withdrawal processing.

Paris also changes header-field semantics. Before any Paris replay is admitted, source validation must enforce EIP-3675's post-Merge constants: empty ommers hash, zero difficulty, zero nonce, and `extraData` no longer than 32 bytes. EIP-4399 assigns the header `mixHash` field the `PREVRANDAO` value consumed by the EVM. The EVM context must retain that value exactly. Header hash and parent linkage checks alone do not validate proof-of-stake consensus or canonicality; those limits must remain explicit in every report.

## Boundary and protocol implications

- The Merge transition is selected by consensus total difficulty, not a predetermined block number. Block 15,537,394 is the configured canonical mainnet transition boundary in the pinned execution-client configuration; EIP-3675 defines `TRANSITION_BLOCK` as the first canonical PoS block.
- Shanghai activated at timestamp 1,681,338,455. The pinned local mainnet execution schedule maps Shanghai to block 17,034,870, so this audit's candidate interval ends at 17,034,869 inclusive.
- Shanghai withdrawals are state changes after user transactions. They do not alter a victim's within-block transaction prefix, but a full block-state claim would need to process them. Later forks add more system-level state transitions and are outside this Paris-only proposal.
- All post-Merge cases must be kept separate from the frozen pre-Merge study and from its holdout counts. Candidate sampling, leakage keys, scope criteria, victim horizon, and any confirmatory claim require a versioned protocol before data collection.

## Candidate source status

The pinned public [ArbiNet source](https://github.com/etelpmoc/arbinet) now provides an acquired Paris-era detector nomination pool. A deterministic 500-positive sample resolved to 489 blocks and emitted 439 Router02 position-only leads. A bounded receipt/route prefilter of 32 leads found no shared V2 Swap pair and no fully source/runtime-reviewed route. The other 407 leads remain receipt-unchecked; ArbiNet labels are detector-generated, and no lead is a human-labeled holdout. See the [source audit](arbinet-candidate-source-audit-2026-11-02.md). No case has been admitted from this source; the full frozen scope gate and Paris cohort leakage audit remain NOT RUN.

## Required gates before a first case

1. Freeze a separate Paris-cohort protocol and seed/window frame. Keep all cases marked exploratory until independent labels and the registered sample design exist.
2. Continue same-pool screening of the ArbiNet position leads (or another reproducible Paris-era source), then apply block/signer/pool/transaction/component overlap checks and the current scope gate.
3. Add explicit Paris activation and EIP-3675 header-field validation; retain the current fail-closed Shanghai boundary.
4. Use an archive RPC or local archive node to collect the complete block, receipts, parent header, parent-state proofs, and token code/runtime evidence.
5. Run original replay first and record every checked/unchecked field. Run remove-suspects only after exact original match and scope approval.

Until these gates are met, the current pre-Merge results remain the only replay cohort and the paper must not claim a post-Merge result.

## Primary sources

- [EIP-3675: Upgrade consensus to Proof-of-Stake](https://eips.ethereum.org/EIPS/eip-3675) defines the transition by total difficulty, the first canonical PoS block, and deprecated-field validity rules.
- [EIP-4399: Supplant DIFFICULTY opcode with PREVRANDAO](https://eips.ethereum.org/EIPS/eip-4399) defines the post-Merge meaning of the header randomness field and opcode.
- [EIP-4895: Beacon chain push withdrawals as operations](https://eips.ethereum.org/EIPS/eip-4895) defines Shanghai withdrawals and the added header root.
- [EIP-6953: Network Upgrade Activation Triggers](https://eips.ethereum.org/EIPS/eip-6953) records the Shanghai activation timestamp.
- The local, locked `py-evm` mainnet VM configuration is the reproducible source for the block-height fork boundaries recorded above.
