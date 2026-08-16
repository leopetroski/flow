# Treasure Hunter Front-end Project Management Plan

## 1. Purpose and control model

This plan governs the Treasure Hunter front-end as a dedicated project stream
inside the existing repository. It is based on PMBOK-style integration, scope,
schedule, cost, quality, resource, communications, risk, procurement and
stakeholder controls, adapted to an iterative product-design workflow.

It preserves the complete analytical project history and does not replace the
accepted V0.7 baseline, the active M13 boundary, or any safety gate. Visual work
may display approved analytical outputs but may not change their formulas or
interpretation.

## 2. Product objective

Deliver a read-only Web3 analysis experience that feels like a cinematic
Caribbean treasure expedition. The player navigates a believable pirate world,
discovers analytical opportunities represented as treasures, inspects evidence,
and chooses an analytical interaction such as Fight, Wait, or Sail Away. These
interactions never connect a wallet, execute a transaction, move capital, or
promise future performance.

Primary visual references: every file under `images/`.

## 3. Current baseline

### Functional baseline — retained

- Next.js, React, TypeScript, Tailwind and React Three Fiber application;
- dashboard, pools, pool detail, islands, activity, vaults, notifications,
  profile and settings routes;
- three selectable island risk environments;
- mission drawer and Fight / Wait / Sail Away interaction concept;
- animated ocean, camera focus, reduced-motion path and GLB loading pipeline;
- read-only mock/provider boundary separated from validated Python analytics;
- development server on port 3001.

### Visual baseline — technically valid, not accepted as final

- original stylized Blender islands and ship prove the pipeline;
- the user accepted the functional direction but rejected low-poly fidelity;
- the accepted new direction is `Caribbean Realism`;
- Poly Haven CC0 HDRI, sand PBR and shoreline-rock source assets are acquired;
- the realistic hero ship and the rebuilt Golden Cove remain pending.

## 4. Governance and responsibilities

| Role | Responsibility |
|---|---|
| Leonardo / Product Owner / Project Manager | Defines vision, authorizes scope, reviews previews, accepts or rejects gates |
| Codex / Delivery lead | Plans, implements, verifies, records evidence and stops at approval gates |
| Money Bag / analytical authority | Confirms financial milestone and interpretation boundaries when applicable |
| Repository | Authoritative project memory for state, history, decisions, risks and evidence |

No visual approval authorizes a new analytical milestone. No analytical result
automatically authorizes a visual claim, recommendation or capital action.

### M16 delivery responsibility split

M16 owns typed M14/M15 delivery contracts, deterministic presentation models,
notification identity/lifecycle, bounded local retention, lineage, auditability,
and delivery validation. The FE stream continues to own the island world,
Golden Cove, Storm Reef, mission UX, animations, responsive visual design,
narrative presentation, and Captain's Journal. There is one Treasure Hunter
frontend; UI components must not recreate authoritative economics or
traffic-light rules.

## 5. Front-end lifecycle

Every phase follows this controlled workflow:

`VISION → SCOPE → REFERENCE REVIEW → IMPLEMENT → TECHNICAL VERIFY → VISUAL REVIEW → PRODUCT OWNER DECISION → RECORD → CONTINUE / CORRECT / STOP`

Allowed Product Owner decisions:

- **ACCEPTED** — phase baseline is frozen and the next authorized phase may start;
- **ACCEPTED WITH CONDITIONS** — baseline may continue with listed corrections;
- **CORRECTION REQUIRED** — remain in the current phase;
- **DEFERRED** — preserve work and stop until resumed;
- **REJECTED** — retain history, document why, and define a replacement direction.

Silence, a successful build, or Codex's own assessment is never product
acceptance.

## 6. Work breakdown and approval gates

### FE-0 — Historical consolidation and governance

Deliverables:

- this management plan;
- front-end state, change and decision records;
- traceable visual requirements and acceptance process.

Exit criteria:

- historical prototype remains documented;
- financial and visual workstreams remain separated;
- Leonardo confirms the governance model.

### FE-1 — Caribbean Realism Golden Cove vertical slice

Deliverables:

- realistic HDR lighting and tropical sky;
- turquoise animated water with depth, reflection and shoreline foam;
- physically credible sand, coast, rock and vegetation;
- one complete Golden Cove composition matching the reference mood;
- unchanged island selection and mission interaction.

Exit criteria:

- typecheck and production build pass;
- `/app` and `/island/yellow` render without blocking errors;
- desktop interaction remains responsive;
- reduced-motion behavior remains available;
- Leonardo accepts visual direction before expansion.

### FE-2 — Hero ship and expedition movement

Deliverables:

- licensed realistic pirate ship with recorded attribution;
- optimized geometry and textures;
- buoyancy, heading, wake and approach animation;
- camera sequence that preserves dashboard readability.

Exit criteria:

- asset license and provenance recorded;
- payload and triangle budgets measured;
- no copyrighted film production asset is used;
- Leonardo accepts ship scale, fidelity and movement.

### FE-3 — Treasure, ruins and mission atmosphere

Deliverables:

- ruins, docks, cave, chest, vegetation and atmospheric set dressing;
- treasure-discovery state and controlled cinematic reveal;
- dark wood/parchment UI harmonized with the bright Caribbean scene;
- analytical disclaimer and state language retained.

Exit criteria:

- mission states remain read-only analytical interactions;
- keyboard, pointer and reduced-motion paths work;
- Leonardo accepts atmosphere and information hierarchy.

### FE-4 — Remaining islands and design system

Deliverables:

- Safe Harbor and Ember Peak rebuilt in the accepted visual universe;
- common materials, vegetation, props, lighting and scale rules;
- risk distinction without traffic-light investment recommendations;
- responsive layout and reusable UI tokens.

Exit criteria:

- representative routes pass regression checks;
- all three islands are distinct but cohesive;
- Leonardo accepts the complete world composition.

### FE-5 — Optimization, accessibility and MVP acceptance

Deliverables:

- lazy loading, compression and quality tiers;
- accessible labels, contrast, keyboard use and reduced motion;
- final route, responsive and interaction verification;
- known-issue and residual-risk record;
- front-end MVP acceptance record.

Exit criteria:

- verification matrix is complete;
- unresolved issues have explicit owners/disposition;
- no secret, wallet or transaction capability exists;
- Leonardo records final acceptance.

## 7. Requirements traceability

| ID | Requirement | Source | Verification | Gate |
|---|---|---|---|---|
| FE-R001 | Use all `images/` files as primary visual reference | Leonardo | Reference audit record | FE-0 |
| FE-R002 | Caribbean paradise with beaches and tropical vegetation | Product vision | Visual review | FE-1 |
| FE-R003 | Moving turquoise sea with depth and foam | Product vision | Runtime and visual review | FE-1 |
| FE-R004 | More realistic pirate ship | Product vision | License, asset and visual review | FE-2 |
| FE-R005 | Cinematic pirate-adventure mood without copying film assets | Product vision / copyright boundary | Provenance review | FE-1–FE-3 |
| FE-R006 | Preserve existing functionality and architecture | Leonardo | Route and interaction regression | Every gate |
| FE-R007 | Never connect wallets or execute transactions | AGENTS.md | Code scan and interaction review | Every gate |
| FE-R008 | Preserve analytical formulas and safety language | AGENTS.md | Diff review and analytical tests when relevant | Every gate |
| FE-R009 | Support reduced motion | Existing baseline | Runtime interaction review | FE-1–FE-5 |
| FE-R010 | Maintain acceptable browser performance | Quality objective | Payload/FPS measurement | FE-2–FE-5 |

## 8. Verification process

### Per meaningful implementation increment

1. Confirm authorized scope and affected requirements.
2. Inspect existing working-tree changes and preserve unrelated work.
3. Implement the smallest reviewable slice.
4. Run TypeScript validation.
5. Run the production build using a build directory separate from the live
   development cache.
6. Verify the affected routes return without blocking runtime errors.
7. Verify primary interactions and reduced-motion behavior when affected.
8. Compare the result with the complete reference set.
9. Review asset license/provenance and payload budgets.
10. Review diffs and scan tracked changes for secrets before a commit.
11. Record result, issues, evidence and Product Owner decision.

### Build/cache rule

The live development server owns `.next`. Production verification must use the
configured `.next-build` directory. If the live cache becomes corrupt, stop the
confirmed project server, remove only the project `.next` cache, restart on port
3001, and verify HTTP 200 before continuing.

## 9. Quality baseline

| Dimension | Minimum control |
|---|---|
| Functional | Existing routes and mission interactions do not regress |
| Visual | Result is checked against the full reference set, not memory alone |
| Performance | 30 FPS minimum target; 60 FPS preferred on target desktop |
| Assets | Hero textures normally ≤2K; geometry and payload measured |
| Accessibility | Keyboard path, labels, contrast and reduced motion |
| Reliability | Typecheck, production build and runtime route checks |
| Safety | No wallet, signing, transaction or capital path |
| Provenance | External asset source, license and attribution recorded |
| Analytics | No formula change or recommendation inflation through UI language |

## 10. Risk and response controls

| Risk | Response |
|---|---|
| Photorealistic assets exceed browser budgets | Build one vertical slice, decimate, compress and measure before expansion |
| Visual polish obscures analytical information | Preserve hierarchy and test at dashboard scale |
| External asset license is unclear | Do not incorporate until provenance is confirmed |
| Film inspiration becomes copyright copying | Use atmosphere only; exclude characters, logos, music and production assets |
| Live dev and production caches conflict | Separate `.next` and `.next-build`; follow cache recovery procedure |
| Front-end work changes validated formulas | Keep provider boundary; run analytical tests for any overlapping diff |
| Scope expands before visual acceptance | Golden Cove acceptance gates all remaining island production |

## 11. Communications and project memory

After every meaningful event, update only the applicable records:

- current state: `PROJECT_STATE.md`;
- product direction: `PRODUCT_VISION.md`;
- plan/baselines: `project_management/02_PLANNING/`;
- change: `project_management/03_MONITORING_CONTROL/CHANGE_LOG.md`;
- decision: `project_management/03_MONITORING_CONTROL/DECISION_REGISTER.md`;
- issue: `project_management/03_MONITORING_CONTROL/ISSUE_LOG.md`;
- verification evidence: `VALIDATION.md` or the validation register;
- formal acceptance: `project_management/04_CLOSURE/PROJECT_ACCEPTANCE.md`;
- chronology: `project_management/00_HISTORY/PROJECT_HISTORY.md`.

Rejected and superseded work remains in history. Current-state documents may
summarize it but may not rewrite it as if it never occurred.

## 12. Current authorization

FE-0, FE-1 and FE-2 were accepted by Leonardo on 2026-08-16. Leonardo authorized
FE-3 Treasure, Ruins and Mission Atmosphere with asset-budget, reveal-restraint
and interaction-first guardrails. The bounded FE-3 candidate is implemented and
technically validated pending Product Owner review. FE-4 and FE-5 remain locked.
This work does not unlock any financial, monitoring, wallet, transaction,
gameplay/economic, or capital feature.
