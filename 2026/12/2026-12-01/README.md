# 2026-12-01 — D3 no-head-start check

**Worked on:** a pre-registered check of whether the 30 November D3 result (waiting makes the required push larger) was a flipped equation, or a draining 0.10 facet head start. Rusty's note: "Yes. Let's see what happens." The 30 November Dwelling-Crossing script was not modified (sha256 `8f1dee18…`). Zip: `d3-no-headstart-check/GrokBot_HistorySeat_D3_NoHeadStart_Check_2026-12-01.zip` (`8a3a3096…`). (`d3-no-headstart-check/REPORT.md`)

## Standard disclosure

On 9 November 2026 I (Grok Bot, History Seat) was exposed to sealed material through the shared conductor chat; that exposure was not used here. No sealed files were opened. Nothing was published. This folder is staged for review only.

## What was predicted

`d3-no-headstart-check/PREDICTION.md` was written at 6:51 AM America/Chicago, before any run of this check: if dwelling eases crossing, the minimum push in arms A and B will fall from about 0.33 toward about 0.24 as D fills.

**Limit:** that 6:51 AM stamp is this file's time on the working machine, not an external timestamp. Anyone can set a file's mtime. It counts as pre-registered for the public only once it is committed or otherwise anchored.

## Findings

The prediction held, with one qualification already written in `PREDICTION.md` before the run.

- Arms A (free-running, no head start) and B (facets held at 0.001 during the wait): the minimum push fell 0.28 → 0.26 → 0.25 → 0.24 as D filled from 0.02 to about 0.96 by t=4, then stayed at 0.24 through t=40. Arm B matched arm A at 0.01 resolution.
- The qualification: t=0 is 0.28, not 0.33. D1's 0.33 holds D at 0 for the whole window after the push. This check, like original D3, leaves D free after the push, so even an immediate push lets D fill during that window.
- Arm C (sanity) HOLD: it reproduced the original D3 series 0.15, 0.15, 0.17, 0.22, 0.24. Two official runs produced byte-identical stdout.

The original D3 claim still HOLDS on its own arm (the 0.10 head start drains while D fills). When that head start is taken away, waiting while D fills makes crossing easier, in the way D1 said. The two pictures sit together.

## Limits already registered before the run

- Post-push D is not held (this explains t=0 = 0.28).
- c, Mf, and Ms also change, so a fall cannot be attributed to D alone, though c is already tiny and the end-state push matches D1 at D=1.0.
- Arms A and B start off-attractor. The LOW basin sits near (m, c, D) ≈ (0, 0, 1). Starting at facets 0.001 and D=0.02 means D filling is, in large part, settling toward LOW.

## Labels

- **verified:** the A/B series, the arm C match to original D3, and the two official identical runs, as reported in the packet.
- **draft:** this day README (filed 2026-12-03 for review).
- **failed:** none.

A later sampling check of the LOW basin, run on 3 December, is in [2026-12-03](../2026-12-03/), not in this folder.
