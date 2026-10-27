# Synthetic mechanisms

| Fixture | Purpose |
|---|---|
| S01 | Adjacent swaps; positive conditional output effect |
| S02 | Background swap in the reverse direction, retained during removal |
| S03 | Background swap in the same direction, retained during removal |
| S04 | Independent outer actors: pattern/effect does not establish coordination |
| S05 | Actual victim reverts; no comparable output delta |
| S06 | Removal leaves a nonce gap: protocol-invalid, no silent repair |
| S07 | Removing funding makes the victim revert; token failure is not protocol invalidity |
| S08 | Missing explicit balance state |
| S09 | Unsupported token behavior |
| S10 | Incomplete original observations |
| S11 | Intentional original output mismatch |
| S12 | Background execution changes from revert to success in the counterfactual |
| S13 | Background swap affects an independent pool |

These fixtures use raw integer units and abstract fixed native fees. None
executes Ethereum bytecode. Every current verdict remains INCONCLUSIVE; a
computed effect is not a final sandwich classification.
