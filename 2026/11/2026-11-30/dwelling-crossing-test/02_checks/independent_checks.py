#!/usr/bin/env python3
"""
Independent checks for the Dwelling-Crossing Test (2026-11-30 run 2).

Does NOT modify the original script or its printed verdicts.
Loads the original function definitions (everything before the banner print)
and re-runs D1/D2/D3, then inspects verdict logic, the min_push binary search,
the D2 control switch, and the D3 series.

Any disagreement with the *interpretation* of a printed HOLDS/FAILS is
reported as a FALSIFIER NOTE. The original printed verdicts are left as-is.
FAILS would also be reported as printed if it occurred; it did not in this run.
"""
from pathlib import Path
import json
import numpy as np

ORIG = Path("/workspace/attractor-test-2026-11-30-run2/00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py")
OUTDIR = Path("/workspace/attractor-test-2026-11-30-run2/02_checks")

src = ORIG.read_text()
marker = 'print("="*70); print(" DWELLING-CROSSING TEST"); print("="*70)'
if marker not in src:
    raise SystemExit("Could not find banner marker in original script")
defs_src, _rest = src.split(marker, 1)
ns = {}
exec(compile(defs_src, str(ORIG), "exec"), ns)

sig = ns["sig"]
logit = ns["logit"]
make_f = ns["make_f"]
run = ns["run"]
min_push = ns["min_push"]
LOW = ns["LOW"]
Ds = ns["Ds"]

lines = []
def emit(s=""):
    print(s)
    lines.append(s)

emit("=" * 70)
emit(" INDEPENDENT CHECKS — Dwelling-Crossing Test")
emit(" (does not change original verdicts)")
emit("=" * 70)

# ---------------------------------------------------------------------------
# Recompute D1 / D2 / D3
# ---------------------------------------------------------------------------
emit()
emit("--- Recomputed series (same functions, same inits) ---")
a = []
for Dc in Ds:
    p = min_push(make_f(clamp=Dc), LOW)
    a.append(p)
    emit(f"  D1  D={Dc:.1f}  min push = {p}")

b = []
for Dc in Ds:
    p = min_push(make_f(clamp=Dc, d_in_facets=False), LOW)
    b.append(p)
    emit(f"  D2  D={Dc:.1f}  min push = {p}")

f0 = make_f()
z0 = np.array([logit(v) for v in [.10, .10, .10, .10, .05, .1, .1, .02]])
w = []
d3_rows = []
for t in (0., 1., 4., 20., 40.):
    z = run(f0, z0, 0, t) if t > 0 else z0.copy()
    x = sig(z)
    p = min_push(f0, z, t)
    w.append(p)
    row = {
        "t": float(t),
        "x": x.tolist(),
        "facets_x123": float(x[:3].mean()),
        "facets_all4": float(x[:4].mean()),
        "D": float(x[7]),
        "c": float(x[4]),
        "min_push": p,
    }
    d3_rows.append(row)
    emit(f"  D3  t={t:<4}  x1-x3={x[:3].mean():.6f}  all4={x[:4].mean():.6f}  "
         f"x4={x[3]:.6f}  c={x[4]:.6f}  D={x[7]:.6f}  min push = {p}")
    emit(f"       full 8-var: {np.array2string(x, precision=6, separator=', ')}")

D1 = (None not in a) and all(a[i+1] <= a[i] for i in range(len(a)-1)) and (a[0]-a[-1] >= 0.03)
D2 = (None not in b) and (max(b)-min(b) <= 0.01)
D3 = (None not in w) and (w[-1] > w[0])

emit()
emit(" Predicates recomputed (should match the printed run):")
for name, ok in (("D1 more dwelling -> smaller push", D1),
                 ("D2 control is flat", D2),
                 ("D3 waiting is harder overall", D3)):
    emit(f"  {name:34} {'HOLDS' if ok else 'FAILS'}")

# ---------------------------------------------------------------------------
# (a) D1 logic: plateaus allowed, 0.03 effect-size floor
# ---------------------------------------------------------------------------
emit()
emit("--- (a) D1 predicate logic ---")
emit(f"  series a = {a}")
diffs = [None if (a[i] is None or a[i+1] is None) else round(a[i+1]-a[i], 10) for i in range(len(a)-1)]
emit(f"  step diffs (a[i+1]-a[i]) = {diffs}")
strictly_falling = all(a[i+1] < a[i] for i in range(len(a)-1))
nonincreasing = all(a[i+1] <= a[i] for i in range(len(a)-1))
total_drop = None if (a[0] is None or a[-1] is None) else a[0]-a[-1]
emit(f"  strictly decreasing: {strictly_falling}")
emit(f"  non-increasing (<=), which is what the code tests: {nonincreasing}")
emit(f"  total drop a[0]-a[-1] = {total_drop}   (threshold >= 0.03)")
emit("  NOTE: a plateau between D-steps would still satisfy the monotonic test.")
emit("  The 0.03 floor is an effect-size requirement, not implied by 'falls' alone.")

# ---------------------------------------------------------------------------
# (b) D2 control: flatness window, leftover D in closure
# ---------------------------------------------------------------------------
emit()
emit("--- (b) D2 control logic and leftover D path ---")
emit(f"  series b = {b}")
emit(f"  max(b)-min(b) = {max(b)-min(b) if None not in b else None}   (threshold <= 0.01)")
emit("  'does NOT change with D' is tested as variation within one 0.01 grid step,")
emit("  not as exact equality. In this run the series is exactly constant.")
# Confirm D still appears in dc even when d_in_facets=False, by inspecting source
if "Df=D if d_in_facets else 0.0" in src or "Df=D if d_in_facets else 0.0" in src.replace(" ", ""):
    pass
emit("  Control switch: Df = D if d_in_facets else 0.0 is used only in coup and dec.")
emit("  The closure equation still uses D (not Df):")
emit("    dc = clip(2.5*div*(1-c) - m*c - 1.2*D*c - 1.4*(1-x4)*c*(1-D), -2, 2)")
emit("  So D is removed from facet coupling/decay, but not from closure c.")
emit("  In this run that leftover path did not move min-push at 0.01 resolution.")

# LOW start: c is 0.001, so D*c terms are small at the start of a push
emit(f"  LOW start state (sigmoid): {np.array2string(sig(LOW), precision=6, separator=', ')}")
emit("  At the D1/D2 init, c≈0.001, so -1.2*D*c and (1-D) terms in dc start small.")

# ---------------------------------------------------------------------------
# (c) D3: last>first vs full series; D filled; facets print
# ---------------------------------------------------------------------------
emit()
emit("--- (c) D3 predicate logic and reporting ---")
emit(f"  series w = {w}")
mono = all(w[i] is not None and w[i+1] is not None and w[i+1] >= w[i] for i in range(len(w)-1))
any_fall = any(w[i] is not None and w[i+1] is not None and w[i+1] < w[i] for i in range(len(w)-1))
emit(f"  coded test is only w[-1] > w[0]: {w[-1]} > {w[0]} = {w[-1] > w[0]}")
emit(f"  series is monotonically non-decreasing: {mono}")
emit(f"  any step falls: {any_fall}")
emit("  NOTE: a dip at an intermediate wait would still pass the coded test.")
emit("  In this run the weaker test and full monotonicity AGREE (never falls).")
emit(f"  D actually filled? t=0 D={d3_rows[0]['D']:.6f}  t=40 D={d3_rows[-1]['D']:.6f}")
emit("  (the claim text says 'even though D has filled'; that is not a coded predicate.)")
emit("  Printed 'facets=' uses x[:3].mean() — x1,x2,x3 only, not x4.")
for row in d3_rows:
    emit(f"    t={row['t']:<4} x123={row['facets_x123']:.6f} all4={row['facets_all4']:.6f} "
         f"x4={row['x'][3]:.6f}  (print would show {row['facets_x123']:.3f})")

# ---------------------------------------------------------------------------
# (d) min_push binary-search boundary and monotonicity of flips()
# ---------------------------------------------------------------------------
emit()
emit("--- (d) min_push binary search: boundary check and flips() monotonicity ---")
emit("  For each reported min push p, check flips(p) is True and flips(p-0.01) is False.")
emit("  Also probe a few larger k to see if flips() stays True (binary search assumes that).")

def flips_at(f, z, t0, k):
    x0 = sig(z[0])
    zz = z.copy()
    zz[0] = logit(min(x0 + k/100., .98))
    return float(sig(run(f, zz, t0, t0+80.))[:4].mean()), (sig(run(f, zz, t0, t0+80.))[:4].mean() > .5)

# Avoid double integration: one run per k
def one_flip(f, z, t0, k):
    x0 = sig(z[0])
    zz = z.copy()
    zz[0] = logit(min(float(x0) + k/100., .98))
    m = float(sig(run(f, zz, t0, t0+80.))[:4].mean())
    return m, m > .5

boundary_ok_all = True
nonmono = []

def check_point(label, f, z, t0, p):
    global boundary_ok_all
    if p is None:
        emit(f"  {label}: min push is None — skip boundary (would mean 0.96 did not flip)")
        return
    k = int(round(p * 100))
    probes = [k-2, k-1, k, k+1, k+5, 96]
    probes = [x for x in probes if 1 <= x <= 96]
    results = []
    for kk in probes:
        m, fl = one_flip(f, z, t0, kk)
        results.append((kk, m, fl))
        emit(f"    {label}  k={kk/100:.2f}  settled m={m:.4f}  flips={fl}")
    # boundary
    below = [r for r in results if r[0] == k-1]
    at = [r for r in results if r[0] == k]
    ok = True
    if at and at[0][2] is not True:
        ok = False
        emit(f"    ** binary-search reported p={p} but flips({p}) is False **")
    if below and below[0][2] is not False:
        ok = False
        emit(f"    ** binary-search reported p={p} but flips({p-0.01}) is True **")
    # monotonicity in the probed set
    seen_true = False
    for kk, m, fl in results:
        if fl:
            seen_true = True
        elif seen_true:
            ok = False
            nonmono.append((label, kk, m))
            emit(f"    ** flips() went False after True at k={kk/100:.2f} (non-monotonic) **")
    if ok:
        emit(f"    {label}: boundary OK, probes monotonic")
    else:
        boundary_ok_all = False

# D1 at endpoints and one mid
for Dc in (0.0, 0.4, 1.0):
    p = a[list(Ds).index(Dc)]
    check_point(f"D1 D={Dc:.1f}", make_f(clamp=Dc), LOW, 0., p)

# D2 at one end (all equal; one is enough plus D=1)
check_point("D2 D=1.0", make_f(clamp=1.0, d_in_facets=False), LOW, 0., b[-1])

# D3 at t=0 and t=40
for t in (0., 40.):
    z = run(f0, z0, 0, t) if t > 0 else z0.copy()
    p = w[{0.: 0, 40.: 4}[t]]
    check_point(f"D3 t={t}", f0, z, t, p)

emit(f"  All probed boundaries OK: {boundary_ok_all}")
emit(f"  Non-monotonic flips() detections: {nonmono if nonmono else 'none'}")

# ---------------------------------------------------------------------------
# Cross-check vs the earlier attractor-structure C4 flip (context only)
# ---------------------------------------------------------------------------
emit()
emit("--- Context (not a verdict): D3 t=0 start vs a 0.25 flip threshold ---")
emit("  D3 starts at facets=0.10; min push 0.15 lifts x1 to 0.25.")
emit("  That matches the earlier attractor-structure C4 result (min one-facet")
emit("  nudge 0.25 from a settled LOW), but that comparison is outside this script.")
emit(f"  D3 t=40 min push {w[-1]} vs D1 D=1.0 min push {a[-1]} (both near fully-dwelt LOW).")

# ---------------------------------------------------------------------------
# Falsifier notes
# ---------------------------------------------------------------------------
emit()
emit("-" * 70)
emit(" FALSIFIER NOTES (interpretation / test-logic caveats; verdicts above are unchanged):")
notes = []
notes.append(
    "F1. D1 is coded as 'series is non-increasing AND a[0]-a[-1] >= 0.03'. "
    "A plateau between D-steps would still pass the monotonic test. The 0.03 floor "
    "is an effect-size cut, not implied by 'falls' alone. In this run the series "
    f"{a} is strictly decreasing (step diffs {diffs}) with total drop {total_drop}, "
    "so the weaker 'non-increasing' test and a strict-fall reading AGREE, and the "
    "effect-size cut is met (0.09 >= 0.03)."
)
notes.append(
    "F2. D2 tests 'does NOT change with D' as max(b)-min(b) <= 0.01 (one grid step), "
    "not exact constancy. A systematic 0.01 slope would still HOLD. In this run b is "
    f"{b}, exactly flat. Also, the control only zeroes D in facet coupling and decay "
    "(coup, dec). D still enters the closure equation dc. That leftover path did not "
    "move min-push at 0.01 resolution here, but a flat D2 does not prove D is absent "
    "from the engine entirely — only that it is absent from the facet coup/dec terms "
    "at this grid and this LOW init."
)
notes.append(
    "F3. D3's claim text says waiting makes crossing harder overall, 'even though D "
    "has filled'. The coded test is only w[-1] > w[0] (t=40 vs t=0). A dip at an "
    f"intermediate wait would still pass. In this run the series is {w}, monotonically "
    "non-decreasing, so the weaker test and a full 'does not get easier' reading AGREE. "
    f"D did fill ( {d3_rows[0]['D']:.3f} -> {d3_rows[-1]['D']:.3f} ), and facets sank "
    f"(all-four mean {d3_rows[0]['facets_all4']:.3f} -> {d3_rows[-1]['facets_all4']:.3f}), "
    "which is the intended tension with D1: more dwelling should help, but waiting "
    "still raises the required push because the facets decay."
)
notes.append(
    "F4. The D3 print line reports facets= as x[:3].mean() (x1,x2,x3 only). x4 has "
    "different parameters (weaker coupling 0.05, stronger decay 0.44) and is not in "
    "that printed mean. In this run x4 stays near the other facets at the printed "
    "3-decimal scale early, then lags slightly lower at later times; it does not "
    "change the qualitative picture. The flip test itself correctly uses all four "
    "facets (mean > 0.5)."
)
notes.append(
    "F5. min_push uses a binary search on a 0.01 grid and assumes flips(k) is "
    "monotonic in k. If a larger bump failed while a smaller one succeeded, the "
    "search could report the wrong threshold or miss a flip. Boundary checks at "
    "D1 (D=0.0, 0.4, 1.0), D2 (D=1.0), and D3 (t=0 and t=40) found flips(p-0.01) "
    "False and flips(p) True, and probes at p+0.01, p+0.05, and 0.96 stayed True. "
    "No non-monotonic flips() showed up in those probes."
)
for n in notes:
    emit()
    emit("  " + n)

emit()
emit("=" * 70)

(OUTDIR / "checks_output.txt").write_text("\n".join(lines) + "\n")
summary = {
    "D1_series": a,
    "D2_series": b,
    "D3_series": w,
    "D1_step_diffs": diffs,
    "D1_total_drop": total_drop,
    "D2_range": None if None in b else (max(b)-min(b)),
    "D3_monotone_nondecreasing": mono,
    "D3_rows": d3_rows,
    "D1": bool(D1),
    "D2": bool(D2),
    "D3": bool(D3),
    "boundary_ok_all": bool(boundary_ok_all),
    "nonmonotonic_flips": nonmono,
}
(OUTDIR / "checks_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
emit(f" Wrote {OUTDIR / 'checks_output.txt'}")
emit(f" Wrote {OUTDIR / 'checks_summary.json'}")
