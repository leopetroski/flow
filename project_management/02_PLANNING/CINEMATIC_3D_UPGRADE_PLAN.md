# Treasure Hunter Cinematic 3D Upgrade Plan

## Control status

This is a visual and interaction upgrade for the existing read-only front-end.
It does not authorize a new financial milestone, change validated formulas, or
add transaction or capital-management capabilities.

## Objective

Evolve the current procedural low-poly dashboard into a performant stylized
cinematic pirate world using original GLB assets, PBR-ready materials, improved
water, lighting, atmosphere, and camera direction.

## Visual target

The target is `stylized cinematic realism`:

- premium strategy-game diorama;
- cinematic pirate exploration;
- readable modern financial interface;
- original Treasure Hunter identity;
- browser performance suitable for regular dashboard use.

Photorealism is not required. The world should feel authored, detailed, and
cohesive rather than assembled from primitive shapes.

## Scope

### Included

- Blender-authored original environment assets;
- GLB export and loading pipeline;
- Golden Cove quality prototype;
- player ship prototype;
- PBR-ready materials and texture slots;
- improved ocean and shoreline treatment;
- cinematic lighting and restrained post-processing;
- treasure-discovery camera sequence;
- responsive quality and reduced-motion controls;
- performance measurement and asset budgets;
- preservation of all existing analytical interactions.

### Excluded

- financial formula changes;
- blockchain queries inside visual components;
- wallet signing or transaction execution;
- automatic capital movement;
- copyrighted film characters, logos, music, or copied production assets;
- production of Green Island and Ember Peak before prototype acceptance.

## Delivery stages

### Stage 1 — Environment and pipeline

Deliverables:

- confirmed Blender runtime;
- `assets-src/blender/` source structure;
- `public/models/` optimized runtime structure;
- repeatable GLB export script;
- typed React Three Fiber model loader;
- fallback behavior when an asset cannot load.

Gate:

- a sample GLB loads in the application without changing financial behavior.

### Stage 2 — Golden Cove vertical slice

Deliverables:

- authored Golden Cove terrain;
- cliffs, paths, vegetation, rocks, ruins, and treasure location;
- authored player ship;
- improved ocean and shoreline foam;
- treasure beacon and atmospheric lighting;
- existing island click and mission drawer integration.

Gate:

- the scene clearly communicates cinematic pirate exploration;
- the treasure remains discoverable and the financial information readable;
- the user approves the visual direction before the other islands are built.

### Stage 3 — Treasure discovery sequence

Deliverables:

- ship-route animation;
- camera approach to Golden Cove;
- treasure reveal;
- `Fight for Treasure`, `Wait`, and `Sail Away` analytical states;
- reduced-motion alternative.

Gate:

- no decision triggers a transaction or implies guaranteed performance;
- the sequence can be replayed without refreshing the application.

### Stage 4 — Remaining world

Deliverables:

- Safe Harbor environment;
- Ember Peak environment;
- common world kit for towers, ports, rocks, trees, ruins, and props;
- consistent materials, scale, lighting, and interaction states.

Gate:

- all three islands belong to the same visual universe;
- risk differences are visible without becoming traffic-light recommendations.

### Stage 5 — Optimization and acceptance

Deliverables:

- compressed meshes and textures;
- desktop and responsive quality levels;
- lazy loading and progress states;
- accessibility and reduced-motion validation;
- type, lint, build, and route verification;
- final visual acceptance review.

Gate:

- no blocking runtime error;
- acceptable interaction responsiveness on the target desktop;
- all safety and milestone boundaries remain intact.

## Initial performance budgets

- Golden Cove GLB target: at most 8 MB before additional compression work;
- ship GLB target: at most 3 MB;
- initial visible triangles: target below 250,000;
- texture resolution: 2K maximum for hero materials, lower for props;
- decorative particles: bounded and disabled or reduced on lower quality;
- stable interaction target: 30 FPS minimum, 60 FPS preferred on target desktop.

Budgets may be tightened after the first measured prototype.

## Verification checklist

Each stage requires:

1. source and runtime asset inspection;
2. browser loading check;
3. interaction regression check;
4. TypeScript check;
5. lint check;
6. production build;
7. secret scan;
8. explicit review against the product vision and reference images.

## Continuity rule

Complete and verify one stage before broadening production. The Golden Cove
vertical slice is the visual proof. Safe Harbor and Ember Peak remain pending
until that proof establishes the accepted quality bar.

## Prototype implementation outcome

All five delivery stages are technically complete for the approved MVP visual
slice. The application now uses original Blender-authored GLBs for Safe Harbor,
Golden Cove, Ember Peak, and the captain's ship. The scene includes animated
shader water, shoreline foam, atmospheric effects, camera focus, a replayable
treasure expedition, and a reduced-motion path.

The source generators remain under `assets-src/blender/` and the optimized
runtime assets remain under `public/models/`. Financial formulas, wallet safety,
read-only behavior, and milestone boundaries were not changed.

## Superseding visual review

The prototype proved the interaction and asset pipeline, but its stylized
low-poly quality was not accepted as the final visual direction. Further visual
work is governed by `CARIBBEAN_REALISM_PHASE.md`, with `images/` as the primary
reference set and licensed realistic assets as the new environment baseline.
