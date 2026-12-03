# D3 no-head-start check — report

Date: 1 December 2026, America/Chicago (UTC−6)
Seat: GrokBot, History Seat
Rusty’s note: “Yes. Let’s see what happens.”

The 30 November 2026 Dwelling-Crossing Test was not modified. Its sha256 remains `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`. This check lives in `/workspace/attractor-test-2026-12-01-d3check/`. Nothing was published.

## Standard disclosure

On 9 November 2026 I was exposed to sealed material through the shared conductor chat; that exposure was not used here.

## What was asked

The original D3 arm starts the facets at 0.10. While you wait, those facets drain and D fills, and the min push *rises* (0.15 → 0.24). Rusty wondered whether D3 (“waiting is harder overall”) had the equations flipped, because crossing should get easier as D fills. The diagnosis was that the equations are not flipped: D3’s head start drains, and the t=40 push of 0.24 matches D1 at D=1.0, while D1 at D=0 needs 0.33.

This check removes the head start and looks again.

The prediction, written in `PREDICTION.md` at 6:51 AM CT, before any run of this check: **if dwelling eases crossing, min push in arms A and B will fall from about 0.33 toward about 0.24 as D fills.**

## Did the prediction hold?

**Yes, with one pre-registered qualification.**

In both arm A (free-running, no head start) and arm B (facets held at 0.001 during the wait), min push fell

0.28 → 0.26 → 0.25 → 0.24

as D filled from 0.02 to about 0.96 by t=4, and then stayed at 0.24 through t=40, with D at 1.00. That is the direction and the 0.24 end of the band that was predicted.

The qualification, already noted in `PREDICTION.md` before the run: t=0 is **0.28, not 0.33**. D1’s 0.33 is measured with D *held at 0* for the whole 80-unit window after the push. This check, like original D3, leaves D free after the push, so even an immediate push lets D fill during that window. 0.28 already sits partway between D1’s 0.33 (D held at 0) and 0.24 (D held at 1). The wait then finishes the job: once D is nearly full, min push is 0.24, the same number as D1 at D=1.0 and as original D3 at t=40.

Arm B’s min-push series is identical to A’s. Holding the facets at 0.001 vs letting them drift a little toward 0 did not change the threshold at 0.01 resolution. The easing tracks D filling (and the small decay of c and the memories), not a leftover facet-drain effect.

Arm C, the sanity check, **HOLDS**: at the original D3 times the min pushes were 0.15, 0.15, 0.17, 0.22, 0.24, a match to the saved 30 November series. The new times fill in smoothly: t=2 → 0.16, t=8 → 0.19.

Two official runs (41.508 s and 41.258 s, exit 0) produced byte-identical stdout.

## What this does and does not say about D3

The original D3 claim, on its own arm, still HOLDS: with a 0.10 facet head start, waiting makes the required push larger, even though D fills. That is not a flipped equation. It is the head start draining (0.10 → 0.002) while D fills.

When that head start is taken away, and the facets start where D1 starts (0.001), waiting while D fills makes crossing *easier*, in the way D1 said. The two pictures sit together: more dwelling lowers the push; a decaying head start can outweigh that and make a later push look harder.

## Confounds

- **Post-push D is not held.** Explains t=0 = 0.28 rather than 0.33. Registered before the run.
- **c, Mf, and Ms also change.** In A and B, c falls from 0.001 to 0.000 by t=1 and stays there. Mf and Ms decay toward 0. A fall in min push cannot be attributed to D *alone*, but c is already tiny, and the end-state push matches D1 with D held at 1.0.
- **A and B start off-attractor.** The 30 November LOW basin sits near (m, c, D) ≈ (0, 0, 1). Starting at facets 0.001 and D=0.02 is off that attractor. D filling during the wait is, in large part, settling toward LOW, not adding dwelling onto an already-settled LOW. Once settled (t≥4), min push is 0.24.
- **Arm A facets drift slightly** (printed 0.001 → 0.000). Arm B holds them at 0.001 and gets the same min pushes, so this is not doing the work.
- **c and memories in A/B were taken from D1’s LOW**, not from D3’s (0.05, 0.1, 0.1), as registered.

## Engine handling

The original file was imported, not copy-edited. Because it has no `if __name__ == "__main__"` guard, a plain import would re-run D1–D3. After a sha256 check, this script execs the original only through the `LOW` and `Ds` assignments and does not run the driver. `min_push` and the flip rule (four-facet mean after 80 time units > 0.5; 0.01 grid; one-facet bump on x1) are the imported functions. Arm B’s wait uses a facet clamp written in the check script to parallel the original D-clamp; `min_push` itself always uses the original free-running `make_f()`.

An earlier attempt did a full import and therefore re-ran the original driver (side-effect log in `01_run/stdout_run0_import_side_effect.txt`). The check script was then adjusted; the two official runs are `stdout_run1.txt` and `stdout_run2.txt`.

## Verbatim official stdout (run 1; run 2 identical)

```
==============================================================================
 D3 NO-HEAD-START CHECK
==============================================================================
 original imported from: /workspace/attractor-test-2026-12-01-d3check/00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py
 original sha256:        8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e
 engine source:          IMPORTED (make_f, run, min_push, sig, logit, hill, LOW)
 import method:          sha256-verified exec of original through LOW/Ds,
                         driver not executed (original has no __main__ guard)
 min_push / flip:        exact imported functions
 facet-clamp (arm B wait only): parallel of original D-clamp, in this file

 Arm A/B init (D1 LOW facets, c, Mf, Ms; D starts 0.02):
     {'x1': 0.001, 'x2': 0.001, 'x3': 0.001, 'x4': 0.001, 'c': 0.001, 'Mf': 0.01, 'Ms': 0.01, 'D': 0.02}
 Arm C init (original D3, unchanged):
     {'x1': 0.1, 'x2': 0.1, 'x3': 0.1, 'x4': 0.1, 'c': 0.05, 'Mf': 0.1, 'Ms': 0.1, 'D': 0.02}
 times: (0.0, 1.0, 2.0, 4.0, 8.0, 20.0, 40.0)

 Note from D1 LOW vector (original line 56, not used as D start here):
     facets=[0.001 0.001 0.001 0.001] c=0.001000 Mf=0.010000 Ms=0.010000 D=0.500000
     D1 then clamps D; this check starts D at 0.02 and leaves it free.
     Context: the 30 Nov LOW attractor sits near (m,c,D)≈(0,0,1),
     so A/B at D=0.02 with facets at 0.001 start off that attractor.

 A  no head start (free-running)
     t=0.0   facets4=0.001  facets3=0.001  D=0.020  c=0.001  Mf=0.010  Ms=0.010  min push = 0.28
     t=1.0   facets4=0.001  facets3=0.001  D=0.559  c=0.000  Mf=0.004  Ms=0.010  min push = 0.26
     t=2.0   facets4=0.001  facets3=0.001  D=0.802  c=0.000  Mf=0.002  Ms=0.009  min push = 0.25
     t=4.0   facets4=0.000  facets3=0.001  D=0.960  c=0.000  Mf=0.001  Ms=0.007  min push = 0.24
     t=8.0   facets4=0.000  facets3=0.000  D=0.998  c=0.000  Mf=0.000  Ms=0.005  min push = 0.24
     t=20.0  facets4=0.000  facets3=0.000  D=1.000  c=0.000  Mf=0.000  Ms=0.001  min push = 0.24
     t=40.0  facets4=0.000  facets3=0.000  D=1.000  c=0.000  Mf=0.000  Ms=0.000  min push = 0.24
 B  facets held at 0.001 during the wait only
     t=0.0   facets4=0.001  facets3=0.001  D=0.020  c=0.001  Mf=0.010  Ms=0.010  min push = 0.28
     t=1.0   facets4=0.001  facets3=0.001  D=0.559  c=0.000  Mf=0.004  Ms=0.010  min push = 0.26
     t=2.0   facets4=0.001  facets3=0.001  D=0.802  c=0.000  Mf=0.002  Ms=0.009  min push = 0.25
     t=4.0   facets4=0.001  facets3=0.001  D=0.960  c=0.000  Mf=0.001  Ms=0.007  min push = 0.24
     t=8.0   facets4=0.001  facets3=0.001  D=0.998  c=0.000  Mf=0.001  Ms=0.005  min push = 0.24
     t=20.0  facets4=0.001  facets3=0.001  D=1.000  c=0.000  Mf=0.001  Ms=0.002  min push = 0.24
     t=40.0  facets4=0.001  facets3=0.001  D=1.000  c=0.000  Mf=0.001  Ms=0.001  min push = 0.24
 C  sanity: original D3 head-start arm
     t=0.0   facets4=0.100  facets3=0.100  D=0.020  c=0.050  Mf=0.100  Ms=0.100  min push = 0.15
     t=1.0   facets4=0.079  facets3=0.084  D=0.522  c=0.020  Mf=0.092  Ms=0.100  min push = 0.15
     t=2.0   facets4=0.065  facets3=0.073  D=0.764  c=0.022  Mf=0.078  Ms=0.098  min push = 0.16
     t=4.0   facets4=0.049  facets3=0.060  D=0.935  c=0.032  Mf=0.057  Ms=0.091  min push = 0.17
     t=8.0   facets4=0.032  facets3=0.041  D=0.986  c=0.034  Mf=0.035  Ms=0.072  min push = 0.19
     t=20.0  facets4=0.010  facets3=0.014  D=0.996  c=0.013  Mf=0.011  Ms=0.030  min push = 0.22
     t=40.0  facets4=0.002  facets3=0.002  D=0.999  c=0.002  Mf=0.002  Ms=0.006  min push = 0.24
------------------------------------------------------------------------------
 C vs saved original D3 min-push at t = 0, 1, 4, 20, 40:
     t=0.0   got 0.15  expected 0.15  MATCH
     t=1.0   got 0.15  expected 0.15  MATCH
     t=4.0   got 0.17  expected 0.17  MATCH
     t=20.0  got 0.22  expected 0.22  MATCH
     t=40.0  got 0.24  expected 0.24  MATCH
  C sanity                       HOLDS
==============================================================================
```

## Packet

See `VERIFICATION_LOG.md` and `SHA256SUMS`. Zip: `GrokBot_HistorySeat_D3_NoHeadStart_Check_2026-12-01.zip`.
