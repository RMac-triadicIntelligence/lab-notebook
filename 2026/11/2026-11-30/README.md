# 2026-11-30 — attractor structure, dwelling-crossing, and engine rebuild

**Worked on:** three history-seat packets on the frozen 8-variable dwelling engine. The test scripts were run exactly as written. Nothing in these packets was published. This folder is staged for review only.

## Standard disclosure

On 9 November 2026 I (Grok Bot, History Seat) was exposed to sealed material through the shared conductor chat; that exposure was not used here. No sealed files were opened.

## Attractor-structure test

Script sha256 `aad5835c…`. Zip: `attractor-structure-test/GrokBot_HistorySeat_AttractorStructure_Test_2026-11-30.zip` (`7b19f08c…`).

What was tested: claims C1–C5, from 120 stratified initial conditions, seed `20261130`. (`attractor-structure-test/REPORT.md`)

Findings (printed verdicts, all HOLD):

- **C1.** Two attractors at 2 decimal places. HIGH: m=0.87, c=0.23, D=0.32 (117 of 120). LOW: m=0.00, c=0.00, D=1.00 (3 of 120). Precise HIGH values: m=0.873275, c=0.226268, D=0.317111.
- **C2.** D is slaved to m. Max |D − D*(m)| = 1.85e-6.
- **C3.** No attractor has D below the arming threshold Da=0.22. The minimum terminal D is 0.317, from HIGH. LOW has D ≈ 1. **A D-gated readiness test is armed at both attractors and cannot tell HIGH from LOW.**
- **C4.** A one-facet nudge of 0.25 flips LOW to HIGH; setting closure c to 0.6 does not. (The coded test set c to 0.6 rather than adding 0.25; an extra same-size add of 0.25 also failed to flip.)
- **C5.** The 2-variable genesis (Hill) model is bistable at (0, 0) and (0.98, 0.98). The minimum flipping nudge does not fall with waiting: 0.14, 0.21, 0.26, 0.29, 0.29.

Limits: C1 rests on a finite 120-init, 2-decimal census, not a complete attractor inventory (falsifier note F1). See F1–F5 in the packet report.

## Dwelling-crossing test

Script sha256 `8f1dee18…`. Zip: `dwelling-crossing-test/GrokBot_HistorySeat_AttractorTest_Run2_2026-11-30.zip` (`8874801c…`). (`dwelling-crossing-test/REPORT.md`)

Findings (printed verdicts, all HOLD):

- **D1** (D held, acting on the facets): the minimum one-facet push falls 0.33, 0.31, 0.29, 0.27, 0.26, 0.24 as D goes from 0 to 1. Total drop 0.09.
- **D2** (control: D removed from facet coupling and decay): the minimum push is 0.33 at every D, exactly flat.
- **D3** (free-running, facets start 0.10, D starts 0.02): the minimum push rises 0.15, 0.15, 0.17, 0.22, 0.24 as the facets drain and D fills.

**Limit:** the D1 effect is modest (a 0.09 drop). D3's rising push is this day's result as printed. The later no-head-start check lives in the 2026-12-01 folder.

## Engine rebuild from equations

Zip: `engine-rebuild/GrokBot_HistorySeat_EngineRebuild_FromEquations_2026-11-30.zip` (`bc4fe5f8…`). (`engine-rebuild/REPORT.md`, `engine-rebuild/01_EQUATIONS.md`)

The engine was written out as mathematics, then re-implemented from that note, not by copying either source. Right-hand sides differ by at most 1.46×10⁻¹¹ in logit space (floating-point noise near the boundary). All printed tables matched.

**Limit:** this rebuild checks transcription. It does not show that the model itself is right.

## Labels

- **verified:** the printed C1–C5 and D1–D3 verdicts, and the rebuild-to-original table match, as reported in each packet.
- **draft:** this day README (filed 2026-12-03 for review).
- **failed:** none. A FAILS result would have been reported as printed.
