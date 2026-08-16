# FE-2 Hero Ship Asset Gate

**Gate result:** PASS — SUITABLE FOR CONTINUED PROJECT USE

## Provenance and rights

- Asset: `Pirate ship`
- Creator: MatthewBlake
- Source: https://sketchfab.com/3d-models/pirate-ship-58dc459da0f6454abcc2b9a13eb00954
- License recorded at acquisition: Creative Commons Attribution (CC BY)
- Original source supplied by Leonardo on 2026-08-16.
- Preserved sources: `assets-src/external/pirate-ship.zip` and
  `assets-src/external/ship/source/Ship1.zip`.
- Runtime derivative: `public/models/pirate-ship-realistic.glb`.

CC BY permits commercial use, modification and redistribution of derivatives.
Treasure Hunter must retain creator attribution, the source link and the CC BY
license notice, and must identify that the runtime asset was optimized. The
asset may not be redistributed as if it were original Treasure Hunter work or
without the required attribution. Application credits already identify the
creator and license in Settings.

## Technical footprint

- Source FBX: 7,260,208 bytes.
- Source geometry audit: 93,328 triangles; 425 imported objects.
- Source materials: five PBR materials.
- Extracted working textures: 21 files; 79,251,837 bytes (75.58 MiB).
- Runtime derivative: one consolidated runtime mesh.
- Runtime GLB: 3,607,136 bytes (3.44 MiB).
- Runtime texture policy: embedded textures capped at 2K.

## Suitability decision

The optimized GLB is suitable for FE-2. Its existing consolidation and payload
avoid a new destructive asset-processing pass. FE-2 may animate the model as a
single player-presence group and add lightweight procedural wake geometry. No
complex rigid-body or sailing simulation is required or authorized.

## Continuing controls

- Preserve the attribution in Settings and this provenance record.
- Do not replace the runtime derivative with an unverified asset.
- Do not use copied film production assets, characters, logos, music or dialogue.
- Re-measure payload and runtime behavior if the GLB or textures change.
