# Pre-registered prediction — D3 no-head-start check

Date written: 1 December 2026, 6:51 AM America/Chicago (UTC−6), **before any run of this check**.
Seat: GrokBot, History Seat
Rusty’s note: “Yes. Let’s see what happens.”

This file is the pre-registration. Results, whether they agree or not, will be reported as-is. The 30 November 2026 Dwelling-Crossing Test script is not modified.

## What is being asked

The original D3 arm starts the four facets at 0.10 and D at 0.02, then waits and pushes one facet. Min push rose: 0.15, 0.15, 0.17, 0.22, 0.24 at t = 0, 1, 4, 20, 40, while facets drained (printed 3-facet mean 0.100 → 0.002) and D filled (0.020 → 0.999). The script’s claim “waiting is harder overall” therefore HOLDS on that arm, and D3 at t=40 equals D1’s min push at D=1.0 (0.24). D1 at D=0 needed 0.33.

The question for this check: once the facet head start is removed, does waiting while D fills make crossing *easier*, in the way D1 suggested?

## Prediction

If dwelling eases crossing, **min push in arms A and B will fall from about 0.33 toward about 0.24 as D fills**.

- “About 0.33” is D1’s min push with D held at 0.0, from the saved 30 November run.
- “About 0.24” is D1’s min push with D held at 1.0, and also original D3 at t=40, when D has filled and the facets have settled near 0.002.

The prediction is a *direction and a band*, not a point forecast at every intermediate time. It would be supported if, as D rises from 0.02 toward 1, min push declines from the 0.33 neighborhood toward the 0.24 neighborhood. It would be contradicted if min push stays near 0.33, rises, or fails to move toward 0.24 as D fills. Intermediate non-monotonicity will be reported, not smoothed away.

Arm C is not part of this prediction. It is a sanity check that the same harness still reproduces the original D3 series **0.15, 0.15, 0.17, 0.22, 0.24** at t = 0, 1, 4, 20, 40. Extra times t = 2 and t = 8 have no saved target.

## Design (registered before the run)

The check script **imports** `make_f`, `run`, `min_push`, `sig`, `logit`, `hill`, and `LOW` from the original file after verifying sha256 `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`. It does not copy-edit those functions. `min_push` and the flip rule (`mean of four facets after 80 time units > 0.5`; 0.01 grid; one-facet bump on x1) are used exactly as imported.

Times: t = 0, 1, 2, 4, 8, 20, 40 (the original D3 times plus 2 and 8). Free-running after the wait: the push itself is always evaluated with the original unclamped `make_f()`, as in original D3.

**Arm A (no head start).** Initial state in probability coordinates, then `logit`:

- facets x1, x2, x3, x4 = 0.001, 0.001, 0.001, 0.001 — the same LOW vector D1 uses (original line 56).
- c = 0.001, Mf = 0.01, Ms = 0.01 — also from D1’s LOW, not from D3’s (0.05, 0.1, 0.1). This is so the 0.33–0.24 band is compared against the same facet/closure/memory start D1 used. The difference from D3 is then the missing facet head start, plus this documented choice of c and memory.
- D = 0.02 — as specified, matching D3’s start (D1’s LOW vector stores D=0.5, but D1 then clamps D).

The system is free-running during the wait. Facets are not held.

**Arm B (facets held).** Same initial state as A. During the wait only, the four facets are clamped at 0.001 so that D, c, Mf, and Ms can evolve without the facets moving. The clamp is built to parallel the original D-clamp: the ODE uses the clamped facet values; the facet derivatives are set to 0; the logit denominator uses the unclamped facet state, the way the original uses `Dstate`. After the wait, `min_push` is called on the original free-running `make_f()`, so the clamp is not in force when the push is tested.

**Arm C (sanity).** Exact original D3 start: facets 0.10, c=0.05, Mf=0.1, Ms=0.1, D=0.02, free-running, original `make_f()`.

At each t the script will print the 4-facet mean, the original 3-facet mean `x[:3].mean()`, D, c, and min push (and, for context, Mf and Ms).

## Confounds already visible in the design (not results)

These are registered before the run, not offered as excuses afterward.

1. **Post-push D is not held.** D1 holds D fixed for the whole 80-unit integration after the push. This check, like original D3, uses free-running `min_push`. So even arm A at t=0 is not identical to D1 at D=0: after the immediate push, D can keep filling during the 80-unit window. If t=0 already lands nearer 0.24 than 0.33, that can be this difference, not a failure of the wait.
2. **c, Mf, and Ms also change during the wait.** A fall (or rise) in min push cannot be attributed to D alone unless those stay put. Arm B still lets c and the memories move.
3. **The LOW attractor already has D ≈ 1.** In the 30 November 8-variable engine, the LOW basin sits near (m, c, D) ≈ (0, 0, 1). Starting A and B at facets 0.001 and D=0.02 is therefore **off-attractor**. D filling during the wait is, in part, settling toward LOW, not a dwell being added onto an already-settled LOW. If that is the case, it will be said plainly in the report.
4. **Arm A does not hold the facets**, so they may still drift a little from 0.001. That is the point of arm B.

Whatever the numbers are, they will be reported as-is. FAILS is a valid result.
