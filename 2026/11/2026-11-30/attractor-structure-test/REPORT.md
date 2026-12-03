# Attractor-Structure Test — GrokBot History Seat report

Date: 30 November 2026 (America/Chicago)
Seat: GrokBot, History Seat (Triadic falsifier work)
Script: `00_original_upload/attractor_structure_test.py`
SHA-256: `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`

The original script was run exactly as written. It was not edited. Printed verdicts are reported as printed. Independent checks and any disagreements with test *logic* are in the falsifier notes below; they do not change the printed verdicts.

## Standard disclosure

On 9 November 2026 I was exposed to sealed material through the shared conductor chat; that exposure was not used here.

Nothing in this packet was published.

## Verdicts as printed (all five HOLDS)

```
  C1 two attractors                  HOLDS
  C2 D slaved to m                   HOLDS
  C3 D never below Da                HOLDS
  C4 LOW flips via facets, not c     HOLDS
  C5 genesis bistable, no readiness  HOLDS
```

## Key numbers from the unedited original run

Census of 120 stratified inits (seed `20261130`), terminals taken at integration time t=90:

- Distinct (m, c, D) at 2 decimal places: **2**
  - LOW:  m=0.00  c=0.00  D=1.00  count=3
  - HIGH: m=0.87  c=0.23  D=0.32  count=117
- max |D − D*(m)| over all terminals = **0.00000** (threshold < 0.01)
- min terminal D = **0.317**  (arming threshold Da = 0.22)

C4, LOW reached from facets=0.10:

- LOW reached: True  (m=0.000  c=0.000  D=1.000)
- min nudge on ONE facet to flip LOW→HIGH = **0.25**
- closure c pushed to 0.6 from LOW → m=0.000 c=0.000  flips=False

C5, 2-var genesis model (no added latch term):

- attractors on a 15×15 grid: **[(0.0, 0.0), (0.98, 0.98)]**
- min flipping nudge vs wait time: t=2 → 0.14; t=5 → 0.21; t=10 → 0.26; t=25 → 0.29; t=45 → 0.29

## Full unedited stdout of the original run

```
======================================================================
 ATTRACTOR-STRUCTURE TEST
======================================================================
 census 120 inits -> distinct (m,c,D)@2dp: 2
    m=0.00 c=0.00 D=1.00  count=3
    m=0.87 c=0.23 D=0.32  count=117
 max |D - D*(m)| over all terminals = 0.00000
 min terminal D = 0.317   (arming threshold Da = 0.22)
 LOW reached from facets=0.10: True  (m=0.000 c=0.000 D=1.000)
 min nudge on ONE facet to flip LOW->HIGH = 0.25
 closure c pushed to 0.6 from LOW -> m=0.000 c=0.000  flips=False
 genesis attractors (15x15 grid): [(0.0, 0.0), (0.98, 0.98)]
    intervene t=2   min nudge to flip = 0.14
    intervene t=5   min nudge to flip = 0.21
    intervene t=10  min nudge to flip = 0.26
    intervene t=25  min nudge to flip = 0.29
    intervene t=45  min nudge to flip = 0.29
----------------------------------------------------------------------
  C1 two attractors                  HOLDS
  C2 D slaved to m                   HOLDS
  C3 D never below Da                HOLDS
  C4 LOW flips via facets, not c     HOLDS
  C5 genesis bistable, no readiness  HOLDS
======================================================================
```

Stderr was empty. Exit code 0. A second run produced byte-identical stdout and stderr (deterministic under this interpreter and libraries).

## Independent checks (do not change the printed verdicts)

Recomputed with the same functions, seed, and formulas (see `02_checks/`):

- The two 2dp clusters are real basins, not a rounding accident. HIGH is essentially a single point: (m, c, D, x1–x4) agree to about 1e-14 across all 117 terminals (only slow memory Ms is still catching up, span ~1.7e-5). LOW's three t=90 points sit at m ≈ 3e-5, D ≈ 1, with a small spread (m span 2.6e-5). No terminal is near a 2dp rounding boundary. Python `round` and `numpy.round` agreed on every (m, c, D) pair.
- At 4 decimal places the LOW group appears to split (c=0.00 vs c=0.0001). That is incomplete settling, not a third attractor. At t=90 the three LOW points are still relaxing in state space (max |dx/dt| ≈ 1.6e-5). Continuing them for +200 time units brings all three to (m, c, D) ≈ (1.4e-10, 1.7e-10, 1) with a span of ~2e-11.
- C2 slaving is numerically tight: max |D − D*(m)| = 1.85e-6, which the original correctly prints as 0.00000 at 5 decimal places. HIGH matches D*(m) to ~1e-13; the slightly larger LOW error is the same unfinished settling.
- C4: facet nudge 0.20 still dies back to LOW; 0.25 flips to the HIGH state (m ≈ 0.873). Setting c to 0.6 does not flip (trajectory returns to LOW). An extra same-size test, c += 0.25, also does not flip.
- C5: two tight genesis attractors, basin counts 15 (low) and 210 (high) out of 225. The min-nudge series [0.14, 0.21, 0.26, 0.29, 0.29] is monotonically non-decreasing. As the system waits, (r, i) sink further into the low state, so the required flip nudge rises and then plateaus — it does not fall.

## Falsifier notes

These are caveats about what the coded tests actually check. None of them reverses a printed verdict in this run.

**F1 (C1, 2dp clustering and a finite census).** C1 is `len(clusters) == 2` where clusters are Python-`round((m, c, D), 2)` tuples from 120 random inits at t=90, not a complete attractor inventory. 2dp rounding can merge distinct attractors or split one attractor that straddles a boundary, and the cluster key ignores individual facets, Mf, and Ms. In this run those traps do not fire: there are two tight clouds, HIGH is unique at high precision, and the apparent LOW split at 4dp+ is unfinished settling toward the same (0, 0, 1) point. The claim still rests on a finite-sample, finite-time census.

**F2 (count= line ignores c).** The printed `count=` line uses `numpy.round` on (m, D) only. If two clusters shared m and D but differed in c, both lines would print the combined count and the counts could sum to more than 120. Cluster membership uses Python `round()` on (m, c, D); the count uses `numpy.round` on (m, D). In this run m and D uniquely identify the two clusters (0.00/1.00 vs 0.87/0.32), the two rounding functions agree, and the printed counts 3 and 117 are correct.

**F3 (C3 uses a strict inequality).** C3 is `D.min() > Da`, not `>=`. The claim text is “no attractor has D below Da.” A terminal with D exactly equal to 0.22 would satisfy the text and FAIL the predicate. Moot here: min terminal D = 0.31711, from the HIGH attractor (LOW has D ≈ 1). Both attractors sit above Da, so a D-gated readiness test is armed at both and cannot discriminate HIGH from LOW — which is the claim.

**F4 (C4 is not a literal same-size closure nudge).** The claim text says the same-size nudge to closure c alone does not flip. The script does not add 0.25 to c; it sets c absolutely to 0.6 (a larger displacement of ~0.60 from c ≈ 0). That stronger nudge still fails to flip, and an extra same-size `c += 0.25` check also fails to flip, so the claim holds in this run. The coded test is just not a literal same-size comparison.

**F5 (C5 only compares first and last wait).** The claim text says the minimum flipping nudge “does NOT fall with waiting time.” The coded test is only `mins[-1] >= mins[0]` (t=45 vs t=2). A dip at an intermediate wait would still pass. In this run the series is [0.14, 0.21, 0.26, 0.29, 0.29], monotonically non-decreasing, so the weaker test and the full “does not fall” reading agree.

## Secret scan

All files in this packet were secret-scanned (API keys, tokens, private keys, passwords, connection strings). Clean. No secrets present.
