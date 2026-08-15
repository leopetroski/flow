# Requirements Traceability

| Requirement | Components / records | Current evidence | Status |
|---|---|---|---|
| R-01 | `base_rpc.py`, `cli.py` | [VALIDATION.md](../../VALIDATION.md) | PASS |
| R-02 | `uniswap_v3.py`, `sensor.py` | Live scan record in [VALIDATION.md](../../VALIDATION.md) | PASS |
| R-03 | `uniswap_v3.py`, [DECISIONS.md](../../DECISIONS.md) | Architecture review | PASS |
| R-04 | `validation.py`, `tvl_proof.py` | Implementation validated; local keyed run pending | IN PROGRESS |
| R-05 | `fee_capture.py`, `test_fee_capture.py` | Unit and live tests | PASS |
| R-06 | `cycle_cost.py`, [VALIDATION.md](../../VALIDATION.md) | Live V0.7 run | PASS |
| R-07 | Application and scripts | Safety scan | PASS |
| R-08 | Environment key loading, `.gitignore` | Staged secret scan | PASS |
| R-09 | RPC and Graph status handling | Explicit `GRAPH_KEY_MISSING` | PASS |
| R-10 | Charter and stakeholder register | Governance established | PASS |
| R-11 | [NEXT_MILESTONE.md](../../NEXT_MILESTONE.md) | M11 locked | PASS |
