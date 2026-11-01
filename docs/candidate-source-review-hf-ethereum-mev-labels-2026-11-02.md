# Candidate-source review: Ethereum MEV Labels - 2026-11-02

## Source reviewed

Hugging Face lists `dtstready/ethereum-mev-labels` as a Parquet dataset tagged for Ethereum MEV, sandwich attacks, and frontrunning. Its public page says that files require agreement to share contact information; the listed complete dataset contains 2,936 labeled transactions and is offered for purchase at USD 197. The listing shows the `commercial-ai-training` license label. The seller's product description says labels were assigned by Llama 3.2 (3B) and describes the blocks only as recent Ethereum mainnet blocks.

## Eligibility decision

Do not ingest this source into the current research pool. Its artifact is gated behind an account/contact-information agreement or paid purchase; no account was created and no purchase was made. The public description does not establish the block range, Uniswap V2 pool coverage, one-hop exact-input victim role, source labeling protocol, or independent ground truth. Its own description attributes labels to an LLM. The currently accessible metadata is insufficient to determine pre-Merge backend compatibility or leakage against the project's scanned windows.

The source could be reconsidered only if a lawful public artifact and a sufficiently detailed provenance/method card become available. Even then, provider-generated labels would be candidate nominations and would not replace blinded human review or the project's scope and replay gates.

## Outcome

This review adds zero candidate rows, zero holdout cases, and no scope or replay result. It does not change the holdout denominators or resolve the two-reviewer labeling gate. See the [Hugging Face dataset page](https://huggingface.co/datasets/dtstready/ethereum-mev-labels) and the [seller's listing](https://personalizedflow.gumroad.com/l/hvncf).
