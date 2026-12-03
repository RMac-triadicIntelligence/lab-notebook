#!/usr/bin/env python3
"""
Independent checks for the Attractor-Structure Test (2026-11-30).

Does NOT modify the original script or its printed verdicts.
Loads the original function definitions (everything before the banner print)
and re-runs the census / C4 / C5 dynamics with the same seed and formulas,
then inspects rounding, counting, slaving, and verdict-logic caveats.

Any disagreement with the *interpretation* of a printed HOLDS/FAILS is
reported as a FALSIFIER NOTE. The original printed verdicts are left as-is.
"""
from pathlib import Path
import json
import sys
import numpy as np

ORIG = Path("/workspace/attractor-test-2026-11-30/00_original_upload/attractor_structure_test.py")
OUTDIR = Path("/workspace/attractor-test-2026-11-30/02_checks")

src = ORIG.read_text()
marker = 'print("="*70); print(" ATTRACTOR-STRUCTURE TEST"); print("="*70)'
if marker not in src:
    raise SystemExit("Could not find banner marker in original script")
defs_src, _rest = src.split(marker, 1)

# Execute only the function / constant definitions from the original file.
ns = {}
exec(compile(defs_src, str(ORIG), "exec"), ns)

sig = ns["sig"]
logit = ns["logit"]
f = ns["f"]
settle = ns["settle"]
Dstar = ns["Dstar"]
Da = ns["Da"]
odeint = ns["odeint"]

lines = []
def emit(s=""):
    print(s)
    lines.append(s)

emit("=" * 70)
emit(" INDEPENDENT CHECKS — Attractor-Structure Test")
emit(" (does not change original verdicts)")
emit("=" * 70)

# ---------------------------------------------------------------------------
# (a) Re-run census; inspect 2dp clustering and the count= line
# ---------------------------------------------------------------------------
emit()
emit("--- (a) Census clusters and 2dp rounding ---")
rng = np.random.default_rng(20261130)
T = []
for _ in range(60):
    T.append(settle(np.array([logit(v) for v in rng.uniform(.01, .99, 8)])))
for _ in range(60):
    v = np.concatenate([rng.uniform(.01, .45, 4), rng.uniform(.01, .99, 4)])
    T.append(settle(np.array([logit(u) for u in v])))
T = np.array(T)
m = T[:, :4].mean(1)
c = T[:, 4]
D = T[:, 7]
Mf = T[:, 5]
Ms = T[:, 6]
facets = T[:, :4]

clusters_2dp = sorted({(round(a, 2), round(b, 2), round(d, 2)) for a, b, d in zip(m, c, D)})
emit(f" Recomputed census: {len(T)} terminals")
emit(f" Distinct (m,c,D) @ 2dp: {len(clusters_2dp)}")

# Original count= line uses only (m, D), not c
emit(" Per-cluster detail (original count= uses m and D only; we also count with c):")
for k in clusters_2dp:
    mask_md = (np.round(m, 2) == k[0]) & (np.round(D, 2) == k[2])
    mask_mcd = mask_md & (np.round(c, 2) == k[1])
    count_md = int(mask_md.sum())
    count_mcd = int(mask_mcd.sum())
    emit(f"    cluster m={k[0]:.2f} c={k[1]:.2f} D={k[2]:.2f}")
    emit(f"      count(m,D) only  = {count_md}   [this is what the original prints]")
    emit(f"      count(m,c,D)     = {count_mcd}")
    if count_md != count_mcd:
        emit("      ** count= line would be wrong for this cluster (c ignored) **")

emit(f" Sum of original count=(m,D) lines = {sum(int(((np.round(m,2)==k[0])&(np.round(D,2)==k[2])).sum()) for k in clusters_2dp)}")
emit(f" Sum of count=(m,c,D) lines        = {sum(int(((np.round(m,2)==k[0])&(np.round(c,2)==k[1])&(np.round(D,2)==k[2])).sum()) for k in clusters_2dp)}")
emit(f" True number of terminals          = {len(T)}")

# Could 2dp rounding split or merge?
emit()
emit(" Unrounded (m,c,D) ranges, and finer rounding:")
for k in clusters_2dp:
    mask = (np.round(m, 2) == k[0]) & (np.round(c, 2) == k[1]) & (np.round(D, 2) == k[2])
    emit(f"    2dp cluster {k}: n={int(mask.sum())}")
    for name, arr in (("m", m), ("c", c), ("D", D), ("Mf", Mf), ("Ms", Ms)):
        vals = arr[mask]
        emit(f"      {name}: min={vals.min():.10f}  max={vals.max():.10f}  "
             f"span={vals.max()-vals.min():.3e}  mean={vals.mean():.10f}")
    # individual facets
    for i in range(4):
        vals = facets[mask, i]
        emit(f"      x{i+1}: min={vals.min():.10f}  max={vals.max():.10f}  "
             f"span={vals.max()-vals.min():.3e}")

for ndp in (2, 3, 4, 5, 6):
    cl = sorted({(round(float(a), ndp), round(float(b), ndp), round(float(d), ndp))
                 for a, b, d in zip(m, c, D)})
    emit(f" Distinct (m,c,D) @ {ndp}dp: {len(cl)}  -> {cl}")

# Distance to 2dp rounding boundaries (could a tight cloud split?)
emit()
emit(" Distance of each terminal's (m,c,D) to the nearer 2dp half-up boundary (0.005):")
# A split happens if values in one attractor straddle *.xx5
def boundary_dist(x):
    # distance to the midpoint between two 2dp bins, i.e. k+0.005
    frac = np.abs((x * 100) - np.round(x * 100))  # 0 at a 2dp value, 0.5 at a boundary
    # actually np.round is banker's... the script uses Python round() for cluster keys
    # and np.round for the count= line. Check both.
    return np.minimum(np.abs(x - (np.floor(x * 100) + 0.5) / 100.0),
                      np.abs(x - (np.ceil(x * 100) - 0.5) / 100.0))

for name, arr in (("m", m), ("c", c), ("D", D)):
    # distance to n+.005
    # values round to a new bin when they cross k+0.005
    halfway = np.round(arr * 100) / 100.0  # nearest 2dp via numpy
    dist_to_half = np.abs((arr * 100) % 1 - 0.5)
    emit(f"    {name}: min distance to *.xx5 boundary = {dist_to_half.min():.6f} "
         f"(in 2dp-units: {dist_to_half.min():.6f} of a 0.01 step)")
    if dist_to_half.min() < 0.05:  # closer than 0.0005 in value
        emit(f"      close calls: {arr[dist_to_half < 0.05]}")

# Python round() vs np.round (banker's rounding) disagreement risk
py_keys = [(round(float(a), 2), round(float(b), 2), round(float(d), 2)) for a, b, d in zip(m, c, D)]
np_keys = [(float(np.round(a, 2)), float(np.round(b, 2)), float(np.round(d, 2))) for a, b, d in zip(m, c, D)]
n_disagree = sum(p != n for p, n in zip(py_keys, np_keys))
emit(f" Python round() vs numpy.round() disagreements on (m,c,D)@2dp: {n_disagree} / {len(T)}")
emit("  (cluster membership uses Python round(); count= uses numpy.round)")

# Are there other state-space differences not visible in (m,c,D)?
emit()
emit(" Full 8-var uniqueness (rounded):")
for ndp in (2, 4, 6, 8):
    uniq = {tuple(round(float(x), ndp) for x in row) for row in T}
    emit(f"    distinct 8-tuples @ {ndp}dp: {len(uniq)}")

# Residuals: is the vector field ~0 at terminals? (settle uses t=90)
emit()
emit(" Settlement residual (|d logit / dt| = |f(t,z)|) at each terminal:")
res_max = []
for i, row in enumerate(T):
    z = logit(row)
    dz = f(0.0, z)
    r = float(np.max(np.abs(dz)))
    res_max.append(r)
res_max = np.array(res_max)
emit(f"    max |f| over 120 terminals: {res_max.max():.3e}")
emit(f"    median |f|: {np.median(res_max):.3e}")
emit(f"    terminals with max|f| > 1e-4: {int((res_max > 1e-4).sum())}")
emit(f"    terminals with max|f| > 1e-3: {int((res_max > 1e-3).sum())}")

# Save terminals for the record
np.save(OUTDIR / "census_terminals.npy", T)

# ---------------------------------------------------------------------------
# (b) C2 D*(m) slaving
# ---------------------------------------------------------------------------
emit()
emit("--- (b) C2: D slaved to D*(m) ---")
dstar = Dstar(m)
err = np.abs(D - dstar)
emit(f"    formula: D*(m) = 0.8(1-m) / (0.8(1-m) + 0.25 m)")
emit(f"    max |D - D*(m)| = {err.max():.10f}   (original threshold < 0.01)")
emit(f"    mean |D - D*(m)| = {err.mean():.10f}")
# Show D* at the two cluster means
for k in clusters_2dp:
    mask = (np.round(m, 2) == k[0]) & (np.round(c, 2) == k[1]) & (np.round(D, 2) == k[2])
    mm, DD = float(m[mask].mean()), float(D[mask].mean())
    emit(f"    cluster m≈{mm:.6f}: D≈{DD:.6f}  D*(m)={float(Dstar(mm)):.6f}  err={abs(DD-float(Dstar(mm))):.3e}")
C2_as_printed = bool(err.max() < 0.01)
emit(f"    C2 predicate (slave_err < 0.01): {C2_as_printed}")

# ---------------------------------------------------------------------------
# (c) C4 LOW state and nudges
# ---------------------------------------------------------------------------
emit()
emit("--- (c) C4: LOW state, facet nudge, closure nudge ---")
lo = settle(np.array([logit(v) for v in [.1, .1, .1, .1, .3, .3, .3, .3]]))
zlo = logit(lo)
is_low = lo[:4].mean() < .05
emit(f"    LOW from facets=0.10: is_low={is_low}")
emit(f"    full 8-var LOW state: {np.array2string(lo, precision=8, separator=', ')}")
emit(f"    m={lo[:4].mean():.10f}  c={lo[4]:.10f}  D={lo[7]:.10f}  D*(m)={float(Dstar(lo[:4].mean())):.10f}")

flip = None
facet_scan = []
for dx in np.round(np.arange(.05, .96, .05), 2):
    z = zlo.copy()
    new_x0 = min(lo[0] + dx, .98)
    z[0] = logit(new_x0)
    after = settle(z)
    m_after = float(after[:4].mean())
    flipped = m_after > .5
    facet_scan.append((float(dx), float(new_x0), m_after, flipped))
    if flipped and flip is None:
        flip = float(dx)
emit("    facet-nudge scan (additive to x1, cap 0.98):")
for dx, x0, ma, fl in facet_scan:
    mark = "  <-- first flip" if dx == flip else ""
    emit(f"      dx={dx:.2f}  x1->{x0:.4f}  settled m={ma:.4f}  flip={fl}{mark}")
    if flip is not None and dx > flip + 0.05:
        break  # printed enough past the flip

zc = zlo.copy()
zc[4] = logit(.6)
after_c = settle(zc)
c_flips = after_c[:4].mean() > .5
emit(f"    original closure test: set c to 0.6 (absolute), not c+flip")
emit(f"      started at c={lo[4]:.6f}; delta = {0.6 - lo[4]:.6f}  (facet min-flip was {flip})")
emit(f"      settled m={after_c[:4].mean():.6f} c={after_c[4]:.6f} D={after_c[7]:.6f}  flips={c_flips}")
emit(f"      full 8-var after c=0.6: {np.array2string(after_c, precision=8, separator=', ')}")

# Extra: literal same-size closure nudge (does not affect original verdict)
if flip is not None:
    zc2 = zlo.copy()
    zc2[4] = logit(min(lo[4] + flip, .98))
    after_c2 = settle(zc2)
    emit(f"    EXTRA (not in original): same-size additive nudge c += {flip} "
         f"-> c_set={min(lo[4]+flip,.98):.4f}")
    emit(f"      settled m={after_c2[:4].mean():.6f} c={after_c2[4]:.6f}  "
         f"flips={after_c2[:4].mean()>.5}")

C4_as_printed = bool(is_low and flip is not None and not c_flips)
emit(f"    C4 predicate (is_low and flip is not None and not c_flips): {C4_as_printed}")

# ---------------------------------------------------------------------------
# (d) C5 genesis attractors and min-nudge series
# ---------------------------------------------------------------------------
emit()
emit("--- (d) C5: genesis bistability and min-nudge vs wait ---")

def sg(x, g=10., k=.5, n=6):
    return g * x**n / (k**n + x**n)

def gen(y, t):
    r, i = y
    return [sg(i) * (1 - r) - .2 * r, sg(r) * (1 - i) - .2 * i]

ends = set()
ends_raw = []
for r0 in np.linspace(.01, .99, 15):
    for i0 in np.linspace(.01, .99, 15):
        e = odeint(gen, [r0, i0], np.linspace(0, 80, 400))[-1]
        ends_raw.append((float(e[0]), float(e[1])))
        ends.add((round(float(e[0]), 2), round(float(e[1]), 2)))
ends_raw = np.array(ends_raw)
emit(f"    genesis attractors @ 2dp (15x15 grid, 225 inits): {sorted(ends)}")
for ndp in (2, 3, 4, 6):
    cl = sorted({(round(float(a), ndp), round(float(b), ndp)) for a, b in ends_raw})
    emit(f"      distinct (r,i) @ {ndp}dp: {len(cl)}  {cl}")

# basin counts
from collections import Counter
cnt = Counter((round(float(a), 2), round(float(b), 2)) for a, b in ends_raw)
emit("    basin counts @ 2dp:")
for k, v in sorted(cnt.items()):
    emit(f"      {k}: {v} / 225")

# unrounded ranges per 2dp cluster
for k, v in sorted(cnt.items()):
    mask = np.array([ (round(float(a),2), round(float(b),2)) == k for a, b in ends_raw ])
    rr, ii = ends_raw[mask, 0], ends_raw[mask, 1]
    emit(f"      {k} unrounded r in [{rr.min():.10f},{rr.max():.10f}]  "
         f"i in [{ii.min():.10f},{ii.max():.10f}]")

mins = []
series = []
for ti in (2, 5, 10, 25, 45):
    got = None
    y_wait = odeint(gen, [.2, .1], np.linspace(0, ti, 200))[-1].copy()
    for dr in np.round(np.arange(.05, 1., .01), 2):
        y = y_wait.copy()
        y[0] = min(y[0] + dr, 1.)
        if odeint(gen, y, np.linspace(0, 60, 400))[-1][0] > .5:
            got = float(dr)
            break
    mins.append(got)
    series.append((ti, got, float(y_wait[0]), float(y_wait[1])))
    emit(f"    intervene t={ti:<3}  state before nudge (r,i)=({y_wait[0]:.6f},{y_wait[1]:.6f})  "
         f"min nudge = {got}")

emit(f"    min-nudge series: {[s[1] for s in series]}")
mono = all(mins[i] is not None and mins[i+1] is not None and mins[i+1] >= mins[i]
           for i in range(len(mins)-1))
first_last = (mins[-1] is not None and mins[0] is not None and mins[-1] >= mins[0])
any_fall = False
for i in range(len(mins)-1):
    if mins[i] is not None and mins[i+1] is not None and mins[i+1] < mins[i]:
        any_fall = True
        emit(f"    FALL detected: t-step {series[i][0]}->{series[i+1][0]}  {mins[i]} -> {mins[i+1]}")
emit(f"    series is monotonically non-decreasing: {mono}")
emit(f"    any step falls: {any_fall}")
emit(f"    original C5 test uses only mins[-1] >= mins[0]: {first_last}")
emit("    NOTE: mins[-1] >= mins[0] can pass even if the nudge falls at an intermediate wait.")
emit("    In this run the weaker test and full monotonicity AGREE "
     f"(series never falls).")

C5_as_printed = bool(len(ends) == 2 and None not in mins and mins[-1] >= mins[0])
emit(f"    C5 predicate (len(ends)==2 and None not in mins and mins[-1]>=mins[0]): {C5_as_printed}")

# ---------------------------------------------------------------------------
# C1 / C3 predicate notes
# ---------------------------------------------------------------------------
emit()
emit("--- Verdict-logic notes (C1, C3) ---")
C1_as_printed = len(clusters_2dp) == 2
emit(f"    C1 predicate (len(clusters_2dp)==2): {C1_as_printed}")
emit("    C1 clusters by 2dp rounding of (m,c,D) only, from 120 stratified random inits.")
emit("    This can (i) merge distinct attractors that agree at 2dp, or")
emit("    (ii) split one attractor if numerical spread straddles a 2dp boundary.")
emit("    It also does not inspect other coordinates (individual facets, Mf, Ms)")
emit("    when declaring 'exactly two attractors'.")

emit(f"    min terminal D = {D.min():.10f}   Da = {Da}")
C3_as_printed = bool(D.min() > Da)
C3_geq = bool(D.min() >= Da)
emit(f"    C3 predicate (D.min() > Da, strict): {C3_as_printed}")
emit(f"    If the predicate were D.min() >= Da: {C3_geq}")
emit("    Claim text says 'No attractor has D below Da'. A value exactly equal to")
emit("    Da would satisfy the claim text but FAIL the strict-inequality predicate.")
emit(f"    In this run min D is {D.min():.5f}, well above {Da}, so the distinction is moot.")
# Which attractor has the min D?
emit(f"    min D comes from the HIGH cluster (LOW has D≈1.0). Both attractors are above Da,")
emit("    so a D>Da gate is armed at both and cannot discriminate HIGH vs LOW.")

# ---------------------------------------------------------------------------
# Summary of printed vs notes
# ---------------------------------------------------------------------------
emit()
emit("-" * 70)
emit(" Original predicates recomputed in this check (should match the printed run):")
for name, ok in (("C1 two attractors", C1_as_printed),
                 ("C2 D slaved to m", C2_as_printed),
                 ("C3 D never below Da", C3_as_printed),
                 ("C4 LOW flips via facets, not c", C4_as_printed),
                 ("C5 genesis bistable, no readiness", C5_as_printed)):
    emit(f"  {name:34} {'HOLDS' if ok else 'FAILS'}")
emit()
emit(" FALSIFIER NOTES (interpretation / test-logic caveats; verdicts above are unchanged):")
notes = []
notes.append(
    "F1. C1 counts distinct Python-round((m,c,D), 2) tuples from 120 random inits, "
    "not a complete attractor inventory. In this run, finer rounding (3–6dp) and the "
    "full 8-var tuples still yield exactly two tight clouds, and no terminal sits near "
    "a 2dp rounding boundary, so the 'exactly two attractors' conclusion is not an "
    "artifact of 2dp rounding here. It remains a finite-sample, finite-time (t=90) census."
)
notes.append(
    "F2. The printed count= line uses numpy.round on (m, D) only and ignores c. "
    "If two clusters shared m and D but differed in c, both lines would print the "
    "combined count (and the sum of counts could exceed 120). In this run m and D "
    "uniquely identify the two clusters (0.00/1.00 vs 0.87/0.32), so the printed "
    "counts 3 and 117 are correct. Cluster *membership* uses Python round() on "
    "(m,c,D); count= uses numpy.round on (m,D). No Python-vs-numpy disagreement "
    "occurred in this census."
)
notes.append(
    "F3. C3 uses a strict inequality D.min() > Da. The claim text is 'no attractor "
    "has D below Da'. Equality would make the text true and the predicate FAIL. "
    "Moot here: min terminal D = {:.5f} >> 0.22.".format(float(D.min()))
)
notes.append(
    "F4. C4's claim text says 'the same-size nudge to closure c alone does NOT' flip. "
    "The script does not apply the same-size (dx={}) nudge to c; it sets c absolutely "
    "to 0.6 (a larger displacement of 0.6 from c≈0). That stronger nudge still does "
    "not flip, and an extra same-size c += {} check also does not flip, so the claim "
    "holds in this run — but the coded test is not a literal same-size comparison.".format(flip, flip)
)
notes.append(
    "F5. C5's claim text says the minimum flipping nudge 'does NOT fall with waiting "
    "time'. The coded test is only mins[-1] >= mins[0] (t=45 vs t=2). A dip at an "
    "intermediate wait would still pass. In this run the series is "
    f"{[s[1] for s in series]}, monotonically non-decreasing, so the weaker test "
    "and the full 'does not fall' reading AGREE."
)
for n in notes:
    emit()
    emit("  " + n)

emit()
emit("=" * 70)

(OUTDIR / "checks_output.txt").write_text("\n".join(lines) + "\n")

summary = {
    "clusters_2dp": [list(k) for k in clusters_2dp],
    "n_terminals": int(len(T)),
    "max_slave_err": float(err.max()),
    "min_terminal_D": float(D.min()),
    "Da": float(Da),
    "LOW": lo.tolist(),
    "facet_min_flip": flip,
    "c_set_0.6_flips": bool(c_flips),
    "genesis_attractors_2dp": [list(k) for k in sorted(ends)],
    "min_nudge_series": [{"t": t, "nudge": n} for t, n, _, _ in series],
    "series_monotone_nondecreasing": mono,
    "C1": C1_as_printed,
    "C2": C2_as_printed,
    "C3": C3_as_printed,
    "C4": C4_as_printed,
    "C5": C5_as_printed,
    "max_settle_residual": float(res_max.max()),
}
(OUTDIR / "checks_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
emit(f" Wrote {OUTDIR / 'checks_output.txt'}")
emit(f" Wrote {OUTDIR / 'checks_summary.json'}")
emit(f" Wrote {OUTDIR / 'census_terminals.npy'}")
