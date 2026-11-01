# EigenPhi DeFi-Behavior demo archive audit - 2026-11-01

## Source and acquisition

The EigenPhi Data Team announced a public demo with transaction-level JSON, role tags, and a CC-BY-SA 4.0 license. The Google Drive folder listed `07-28.zip` (46M), modified 2025-07-29. The forum announcement describes Ethereum transactions, token flows, and source-supplied labels. The compressed archive is retained locally at the ignored path `data/raw/eigenphi-defi-behavior-2025/07-28.zip`; it is not committed. SHA-256: `8a439ae207e8a13202c6e5232e0c5aaa9e464434c7dad9efecffbaaac4353514`.

## Reproducible archive audit

[`audit_eigenphi_demo_archive.py`](../scripts/audit_eigenphi_demo_archive.py) reads the zip in place without extracting its files. The audit passed all structural checks:

- 27,009 JSON records; all 27,009 source transaction-hash fields are unique and match their filenames. This is a structural consistency check, not canonical RPC verification.
- All 27,009 records identify Ethereum chain ID 1.
- Block range 23,013,926-23,021,075; timestamps span 2025-07-27 23:59:59 through 2025-07-28 23:59:59 UTC.
- Source labels include `Sandwich` (3,003), `PartialSandwich` (10,061), and other MEV types. The source's role field includes front-run, back-run, victim, and `VirtualTotal`; that provider-defined role is preserved as source metadata, not interpreted as a separately validated transaction role.
- Expanded JSON size is 293,991,500 bytes. No files were extracted into the repository.

Machine-readable counts and the hash are in the [audit manifest](../data/manifests/eigenphi-defi-behavior-demo-audit-20261101.json). Re-run with:

```powershell
uv run python scripts/audit_eigenphi_demo_archive.py
```

## Decision and scope

This is an externally published, provider-curated sample, not independent ground truth: EigenPhi supplies the role and event labels. All records fall after Ethereum's Merge boundary and outside both the project's frozen pre-London cohort and the supported pre-Merge replay backend. The archive therefore contributes **zero** eligible primary/external holdout cases. No scope gate, original replay, or counterfactual was run; none is valid under the current protocol for these blocks.

The source may support a separately preregistered post-Merge transportability project if post-Merge execution semantics and a label-validation plan are added. It must not be mixed into current pre-Merge estimates. The public announcement states the license and data description [here](https://discuss.huggingface.co/t/new-demo-dataset-defi-behavior-0728-real-on-chain-trading-episodes-already-labeled/164993); the public folder is [here](https://drive.google.com/drive/folders/1aAGfAGOsj2aM2YNWmWi50RVpWh7UTu9i?usp=sharing).
