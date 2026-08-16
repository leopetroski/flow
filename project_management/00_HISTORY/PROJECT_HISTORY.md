# Project History

Treasure Hunter began as the **Base LP Opportunity Radar / Guardian** and was
later renamed **Treasure Hunter — Finding the hidden treasures.** Human approval
has always remained mandatory. This record preserves failures and corrections
because they are validation evidence, not blemishes to erase.

## Evolution

| Stage | What changed | Failure / discovery | Correction / evidence |
|---|---|---|---|
| Early architecture | Market → Sensor → Controller → Parameters → Decision → Human → future actuator → feedback | Pool metrics alone could not answer position economics | Kept the human decision gate and separated sensing from future execution |
| V0.1 | First live Uniswap V3 test on Base | Wrong V3 Factory configuration; public RPC returned 429 responses | Correct Factory, chain ID 8453 check, retry and fallback RPC behavior |
| V0.2 | Live WETH/USDC price, range, swaps, TVL, fee proxy, and gas | Percentage acceleration exploded when prior activity approached zero | Replaced unstable percentage behavior in V0.3 |
| V0.3 | Categorical fee momentum and scoring guard | Single-pool scoring was not meaningful | Added `LOW_ACTIVITY`, `NEW_BURST`, `RISING`, `SURGING`, `STABLE`, `FALLING`, `FALLING_FAST`; required comparison set |
| V0.4 | Multi-fee-tier WETH/USDC screening and traffic lights | A relative winner could score 100/100 without good absolute economics | Declared traffic lights screening-only; separated relative rank from absolute opportunity quality |
| V0.5 | Base RPC ↔ The Graph validation with Revert as visual third check | Asynchronous source comparison was misleading | Made exact pool/block/window alignment mandatory |
| V0.5.1–V0.5.2 | Protected Graph credentials and native V3 schema | Incompatible Graph schema selection | Moved `GRAPH_API_KEY` to protected environment/Colab Secrets and selected compatible schema |
| V0.5.3 TVL Proof | Same-block balance, quantity, protocol-fee, price, and TVL investigation | Graph TVL differed by about 3.3% | Price/protocol fees were negligible; token quantity/indexing difference identified; on-chain balances retained as primary TVL |
| V0.6 | Historical $1,000 Fee Capture Simulator | Pool fee activity was not position fee capture | Added initialized ticks, liquidity math, `feeGrowthInside`, attributable fees, and marginal self-impact |
| V0.7 | Full Cycle Cost + Break-even | Gross fees omitted entry/exit economics | Added swap quotes/friction, LP costs, empirical Base receipt costs, balanced and USDC round-trip scenarios, break-even |
| Engineering migration | Colab replaced as primary engineering environment | Mechanical extraction initially omitted dataclass decorators, a constant, and a standard-library import | Added import/live checks and regression coverage; Python/Git baseline accepted in `9f91c82` |
| M10 closure | Local Base ↔ Graph Validation | Exact-block run retained a `3.3437%` indexed TVL difference | `PASS_WITH_TVL_INDEX_WARNING` formally accepted; R-008 accepted and monitored; on-chain balances remain authoritative |
| M11 closure | Concentrated-liquidity Impermanent Loss | IL had not been isolated from fees and costs | Reused V0.6 liquidity math; added LP-vs-HODL valuation, 9 deterministic tests, and exact-block $1,000 replay; technical result PASS and PM accepted |
| M12 closure | Net Opportunity aggregation | Validated fees, costs, and IL were separate and IL used a negative sign | Added sign-safe aggregation, distinct M7 scenarios, strict reconciliation, 12 tests, and one same-window analytical replay; technical result PASS and subsequently PM accepted |
| M13 closure | Reproducible historical replay | A historical range selected from both endpoints would contain look-ahead | Pre-registered fixed schedule/range/capital; 100 IDs accounted; 95 valid; 5 methodological invalid; recovery audited; technical PASS and PM accepted without economic/capital approval |
| M14 closure | Relative rank could select the least-negative candidate | Best available is not necessarily economically attractive | Added scenario-separated absolute quality, explicit no-qualification and insufficient-evidence states, deterministic theses, and fail-closed controls; technical PASS and PM accepted without capital approval |
| M15 closure | Production colors could obscure economic versus operational meaning | Uncertainty is not economic rejection, and GREEN is not capital approval | Frozen supplied-snapshot GREEN/YELLOW/RED taxonomy; no live sensing or margin; scenario-separated fail-closed mapper technically validated and PM accepted |
| M16 technical candidate | Analytical states needed safe product delivery without duplicating the frontend or engine | Notifications can become stale, duplicated, or mistaken for current/capital state | Added existing-app supplied-snapshot presentation, deterministic local change history, deduplication, lineage, and 100-record retention without live/external delivery |
| Front-end functional prototype | Next.js dashboard, three interactive islands, mission states, animated ocean and original GLBs | The interaction concept was accepted, but the low-poly design did not reach the requested cinematic realism | Preserved the implementation as a technical baseline and recorded the superseding Caribbean Realism direction |
| Caribbean Realism initiation | Full reference-image audit, licensed asset research and initial CC0 environment acquisition | Browser realism requires stronger lighting, materials, coastline, vegetation and a credible hero ship | Created a gated front-end PM stream; FE-1 Golden Cove vertical slice became active while financial logic remained unchanged |
| FE-0 acceptance and ship acquisition | Leonardo approved the front-end governance model and supplied the selected CC BY pirate-ship package | The downloaded archive used a nested source package and high-resolution PBR textures | Preserved the original archives, extracted into a controlled source folder, and began geometry/material audit before web optimization |
| FE-1 correction review | First combined HDR, procedural islands, sand discs and realistic-ship candidate was reviewed in the live dashboard | The result mixed incompatible fidelity levels; the HDR horizon, circular shore treatment and ship framing produced an artificial composition | Leonardo marked the slice unsatisfactory; status recorded as `CORRECTION REQUIRED` and the visibly broken additions were removed before rebuilding Golden Cove |
| FE-1 closure | Golden Cove and Storm Reef completed the shared read-only mission grammar and visual/interaction review | The journal hydration order initially overwrote newly stored missions during navigation | Gated persistence until hydration, reran both biome paths and expired review without console errors, and recorded Leonardo's `COMPLETE / ACCEPTED` decision |
| FE-2 closure | The licensed hero ship became the Captain's visual expedition presence between map selection and mission investigation | Full sailing physics would add complexity without improving the analytical journey | Retained the optimized single-mesh CC BY asset, added bounded heading, approach, buoyancy and wake behavior with a reduced-motion path, passed technical validation, and recorded Leonardo's `COMPLETE / ACCEPTED` decision |
| FE-3 candidate | Arrival needed to feel like discovering a hidden analytical clue rather than merely opening a panel | Generic prop volume, golden celebration and scenery-first design could harm performance or imply profit | Reused existing assets, added a few procedural story elements per accepted biome, introduced a restrained evidence-only reveal and preserved analytical hierarchy; technical PASS pending owner review |

## Current boundary

M12 through M15 are accepted. M16 Dashboard + Notifications is technically
ready for owner acceptance; monitoring and execution remain locked. The current
strategy is not validated for capital deployment.
See [MILESTONES.md](../02_PLANNING/MILESTONES.md).
