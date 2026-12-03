# Dwelling-Crossing Test — GrokBot History Seat report (run 2)

Date: 30 November 2026 (America/Chicago)
Seat: GrokBot, History Seat (Triadic falsifier work)
Script filename (kept as uploaded): `00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
SHA-256: `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`

The file was copied byte-for-byte from the upload attachment into `00_original_upload/` under its original name. The copy’s SHA-256 matches the source. The script was run exactly as written. It was not edited. Printed verdicts are reported as printed; a FAILS result would have been a valid outcome and would have been reported as-is. Independent checks and any disagreements with test *logic* are in the falsifier notes below; they do not change the printed verdicts.

## What this script tests

**Dwelling-Crossing Test** on the frozen 8-variable engine. LOW = facets off; HIGH = facets on. “Min push” is the smallest bump on a 0.01 grid to one facet that flips LOW → HIGH.

Claims under attack (each can come back FALSE):

- **D1** — With D held fixed and allowed to act on the facets, min push FALLS as D rises (more dwelling = easier crossing).
- **D2** — CONTROL: with D removed from the facet coupling and decay terms, min push does NOT change with D. (If it still falls, D1 is an artifact.)
- **D3** — Free-running (D not held), waiting makes crossing HARDER overall: min push at t=40 is larger than at t=0, even though D has filled.

## Standard disclosure

On 9 November 2026 I was exposed to sealed material through the shared conductor chat; that exposure was not used here.

Nothing in this packet was published.

## Verdicts as printed (all three HOLDS)

```
  D1 more dwelling -> smaller push   HOLDS
  D2 control is flat                 HOLDS
  D3 waiting is harder overall       HOLDS
```

## Key numbers from the unedited original run

D1, D held fixed, D acts on facets:

- D=0.0  min push = 0.33
- D=0.2  min push = 0.31
- D=0.4  min push = 0.29
- D=0.6  min push = 0.27
- D=0.8  min push = 0.26
- D=1.0  min push = 0.24
- Strictly decreasing; total drop 0.09 (threshold ≥ 0.03)

D2, control (D held fixed, D removed from facet coupling/decay):

- min push = 0.33 at every D from 0.0 to 1.0 (exactly flat)

D3, free-running, facets start 0.10, D starts 0.02; one facet pushed at time t:

- t=0.0   facets=0.100  D=0.020  min push = 0.15
- t=1.0   facets=0.084  D=0.522  min push = 0.15
- t=4.0   facets=0.060  D=0.935  min push = 0.17
- t=20.0  facets=0.014  D=0.996  min push = 0.22
- t=40.0  facets=0.002  D=0.999  min push = 0.24
- t=40 push (0.24) > t=0 push (0.15); D did fill; the series never falls

## Full unedited stdout of the original run

```
======================================================================
 DWELLING-CROSSING TEST
======================================================================
 D1  D held fixed, D acts on facets (engine as written):
     D=0.0  min push = 0.33
     D=0.2  min push = 0.31
     D=0.4  min push = 0.29
     D=0.6  min push = 0.27
     D=0.8  min push = 0.26
     D=1.0  min push = 0.24
 D2  CONTROL: D held fixed, D removed from facet coupling/decay:
     D=0.0  min push = 0.33
     D=0.2  min push = 0.33
     D=0.4  min push = 0.33
     D=0.6  min push = 0.33
     D=0.8  min push = 0.33
     D=1.0  min push = 0.33
 D3  free-running: facets start 0.10, D starts 0.02; push one facet at time t:
     t=0.0  facets=0.100 D=0.020  min push = 0.15
     t=1.0  facets=0.084 D=0.522  min push = 0.15
     t=4.0  facets=0.060 D=0.935  min push = 0.17
     t=20.0 facets=0.014 D=0.996  min push = 0.22
     t=40.0 facets=0.002 D=0.999  min push = 0.24
----------------------------------------------------------------------
  D1 more dwelling -> smaller push   HOLDS
  D2 control is flat                 HOLDS
  D3 waiting is harder overall       HOLDS
======================================================================
```

Stderr was empty. Exit code 0. A second run produced byte-identical stdout and stderr (deterministic under this interpreter and libraries).

## Independent checks (do not change the printed verdicts)

Recomputed with the same functions and inits (see `02_checks/`):

- D1/D2/D3 series and all three predicates match the printed run exactly (all HOLDS).
- D1 is strictly decreasing with step diffs [−0.02, −0.02, −0.02, −0.01, −0.02] and total drop 0.09.
- D2 is exactly constant at 0.33. The control zeroes D only in facet coupling and decay; D still enters the closure equation `dc`. That leftover path did not move min-push at 0.01 resolution in this run.
- D3: D filled from 0.020 to 0.999374; all-four facet mean sank from 0.100 to 0.001779 (x4 decays faster than x1–x3 and is left out of the printed `facets=` mean — see F4). The min-push series [0.15, 0.15, 0.17, 0.22, 0.24] is monotonically non-decreasing.
- Binary-search boundaries were checked at D1 (D=0.0, 0.4, 1.0), D2 (D=1.0), and D3 (t=0 and t=40): `flips(p−0.01)` is False, `flips(p)` is True, and probes at p+0.01, p+0.05, and 0.96 stay True. No non-monotonic `flips()` in those probes.
- Context only (not a verdict of this script): D3 at t=0 starts at facets=0.10, and a 0.15 push lifts x1 to 0.25, which matches the earlier attractor-structure C4 one-facet flip threshold. D3 at t=40 and D1 at D=1.0 both report min push 0.24 (both near a fully-dwelt LOW).

## Falsifier notes

These are caveats about what the coded tests actually check. None of them reverses a printed verdict in this run.

**F1 (D1 allows plateaus and requires a 0.03 drop).** D1 is `non-increasing AND a[0]−a[−1] >= 0.03`. A plateau between D-steps would still pass the monotonic test. The 0.03 floor is an effect-size cut, not implied by “falls” alone. In this run the series [0.33, 0.31, 0.29, 0.27, 0.26, 0.24] is strictly decreasing with total drop 0.09, so the weaker test, a strict-fall reading, and the effect-size cut all agree.

**F2 (D2 flatness window and leftover D in closure).** “Does NOT change with D” is tested as `max(b)−min(b) <= 0.01` (one grid step), not exact constancy. A systematic 0.01 slope would still HOLD. In this run b is exactly [0.33, 0.33, 0.33, 0.33, 0.33, 0.33]. Also, the control only zeroes D in `coup` and `dec`. D still enters the closure equation `dc`. That leftover path did not move min-push at 0.01 resolution here, but a flat D2 does not prove D is absent from the engine entirely — only that it is absent from the facet coupling/decay terms at this grid and this LOW init.

**F3 (D3 only compares first and last wait).** The claim text says waiting makes crossing harder overall, “even though D has filled.” The coded test is only `w[-1] > w[0]` (t=40 vs t=0). A dip at an intermediate wait would still pass. In this run the series is [0.15, 0.15, 0.17, 0.22, 0.24], monotonically non-decreasing, so the weaker test and a full “does not get easier” reading agree. D did fill (0.020 → 0.999), and facets sank, which is the intended tension with D1: more dwelling should help, but waiting still raises the required push because the facets decay.

**F4 (D3 printed `facets=` omits x4).** The print uses `x[:3].mean()` (x1, x2, x3 only). x4 has different parameters (weaker coupling 0.05, stronger decay 0.44) and is not in that mean. In this run x4 lags lower at later times (at t=4, printed 0.060 vs all-four mean 0.049, x4=0.017; at t=20, printed 0.014 vs all-four 0.010, x4≈0). That does not change the qualitative picture. The flip test itself correctly uses all four facets (`mean > 0.5`).

**F5 (`min_push` binary search assumes monotonic flips).** The search is on a 0.01 grid and assumes `flips(k)` is monotonic in k. If a larger bump failed while a smaller one succeeded, it could report the wrong threshold. Boundary checks at D1 (D=0.0, 0.4, 1.0), D2 (D=1.0), and D3 (t=0 and t=40) found `flips(p−0.01)` False and `flips(p)` True, and larger probes stayed True. No non-monotonic `flips()` showed up in those probes.

## Secret scan

All files in this packet were secret-scanned (API keys, tokens, private keys, passwords, connection strings). Clean. No secrets present.
