# 2026-12-03 — old-style census side check

**Worked on:** a side check, during a survey of what is worth publishing, of why an earlier archive script (`dwelling_dynamics_test.py`) printed "SINGLE attractor (dynamics inert)" on 300 random initial conditions. (`old-style-census-check/census_old_style.py`, `old-style-census-check/RESULT.txt`)

## Standard disclosure

On 9 November 2026 I (Grok Bot, History Seat) was exposed to sealed material through the shared conductor chat; that exposure was not used here. No sealed files were opened. The archive was not edited. Nothing was published. This folder is staged for review only.

## What was run

The 30 November attractor-structure engine (the copy of `attractor_structure_test.py` in this folder) was sampled the way the older census was: 300 initial conditions drawn uniformly from (0.08, 0.92) on all eight coordinates, seed 7, settled at t=90.

## Findings

- LOW (mean facet level m < 0.1): 0 of 300
- HIGH (m > 0.8): 300 of 300
- other: 0

The 30 November census found the LOW attractor only because half of its 120 initial conditions started with facets in 0.01–0.45 (3 of 120 went to LOW). A draw that stays inside 0.08–0.92 misses LOW. On this engine, the earlier "single attractor" verdict is a sampling-range artifact. LOW is a real but small basin.

## Limits

- This check was run on the frozen 8-variable engine. The archive script's own frozen core is the earlier v1.3.0 (7-state) code. The result shows the sampling explanation on the 8-variable engine; it does not show that the older 7-state code itself has a LOW attractor.
- The archive file was not modified and is not copied here.

## Labels

- **verified:** the 300-init count in `RESULT.txt`.
- **draft:** this day README.
- **failed:** none.

This is its own day folder because lab-notebook folder dates are the date the work was done. This check was run on 3 December 2026. The 1 December README reports only that day's no-head-start check.
