# Issue Log

| ID | Issue | Impact / correction | Status |
|---|---|---|---|
| I-001 | Initial incorrect Base Uniswap V3 Factory configuration | Blocked correct pool discovery; corrected and chain-checked | CLOSED |
| I-002 | Public RPC 429 behavior | Interrupted live reads; retry and provider fallback added | MITIGATED |
| I-003 | Near-zero fee acceleration explosion | Produced misleading percentages; replaced with categorical momentum | CLOSED |
| I-004 | Relative 100/100 score appeared economically strong | Exposed rank vs absolute-quality confusion; screening-only interpretation adopted | DESIGN CORRECTED |
| I-005 | Incompatible Graph schema | Prevented valid indexed query; native compatible schema selected | CLOSED |
| I-006 | Graph TVL differs from contract balances by about 3.3% historically | Traced primarily to indexed token quantities; raw balances authoritative | KNOWN WARNING |
| I-007 | Local `GRAPH_API_KEY` unavailable | Blocks M10 local exact-block validation only | OPEN |

Open issue: I-007. Known warning: I-006. Neither authorizes capital action.
