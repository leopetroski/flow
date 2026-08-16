# Third-party visual assets

These assets support the Caribbean Realism visual prototype only. They do not
change the validated analytical engine or authorize wallet/transaction features.

## Poly Haven — CC0

Poly Haven publishes its assets under CC0. Attribution is not required, but the
sources are recorded here for provenance and reproducibility.

| Asset | Use | Source | Runtime policy |
| --- | --- | --- | --- |
| Secluded Beach | Caribbean daylight HDRI | https://polyhaven.com/a/secluded_beach | 1K HDR environment |
| Coast Rocks 01 | Natural shoreline rock kit | https://polyhaven.com/a/coast_rocks_01 | Decimate and export optimized GLB |
| Aerial Beach 03 | Sand PBR material | https://polyhaven.com/a/aerial_beach_03 | 2K diffuse, normal and ARM |

License: https://polyhaven.com/license

Downloaded source files stay under `assets-src/external/polyhaven/`. Only
optimized web-ready derivatives belong under `public/`.

## Pirate ship — incorporated under CC BY

The current preferred replacement for the prototype ship is MatthewBlake's
"Pirate ship" on Sketchfab:

https://sketchfab.com/3d-models/pirate-ship-58dc459da0f6454abcc2b9a13eb00954

Creator: MatthewBlake. The listing specifies CC BY. Leonardo supplied the
original source download on 2026-08-16. The untouched archives and FBX source
are preserved under `assets-src/external/ship/`; the optimized runtime derivative
is `public/models/pirate-ship-realistic.glb`. Creator attribution and a link to
the original listing are also shown in the application's Settings credits.

Optimization record: 93,328 source triangles, five PBR materials, 425 imported
objects consolidated into one runtime mesh, textures capped at 2K, and final
GLB payload approximately 3.61 MB.

## Copyright boundary

The project may evoke cinematic Caribbean pirate adventure, but it must not use
copied film characters, logos, music, dialogue, or production assets.
