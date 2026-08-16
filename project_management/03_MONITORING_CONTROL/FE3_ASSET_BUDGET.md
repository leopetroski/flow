# FE-3 Asset and Scene Budget

**Gate result:** PASS — PROCEDURAL / EXISTING-ASSET PATH SELECTED

FE-3 adds no downloaded model, texture, image, audio or font. This avoids new
license, redistribution, network-request and texture-memory exposure.

## Authorized scene additions

Golden Cove:

1. One compact weathered pier assembly.
2. One partial fictional ruin assembly.
3. One partially covered stone path cluster.
4. One small evidence/parchment marker used by the discovery reveal.

Storm Reef:

1. One compact wreck-remnant assembly.
2. One exposed reef/rock cluster supplement.
3. One small evidence marker used by the discovery reveal.

## Runtime controls

- Reuse built-in Three.js primitives and existing materials/colors.
- No new external requests or texture allocations.
- No rigid-body physics, volumetric simulation or post-processing stack.
- Discovery reveal runs once for approximately 1–2 seconds and settles.
- Reduced motion disables reveal animation and continuous clue particles.
- Scene decoration remains behind the analytical drawer and cannot capture
  pointer events.

## Product-language control

The reveal means only `evidence discovered`. It must not depict profit,
winning, APR celebration, loot value or a capital recommendation. If atmosphere
and analytical clarity conflict, analytical clarity wins.
