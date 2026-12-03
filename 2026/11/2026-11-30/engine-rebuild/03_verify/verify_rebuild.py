#!/usr/bin/env python3
"""Compare the equation-rebuild engine to both original scripts.

Original engines are imported only here, and only for comparison.
The rebuild is never edited to force agreement.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path("/workspace/engine-rebuild-2026-11-30")
sys.path.insert(0, str(ROOT / "02_rebuild"))
import engine_rebuild as reb  # noqa: E402

ATTRACTOR_SRC = ROOT / "00_original_upload" / "attractor_structure_test.py"
DWELLING_SRC = ROOT / "00_original_upload" / "99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py"
OUTDIR = ROOT / "03_verify"

# Expected numbers from the already-verified original runs (for reference).
REF = {
    "HIGH_mcd_2dp": (0.87, 0.23, 0.32),
    "LOW_mcd_2dp": (0.00, 0.00, 1.00),
    "C4_flip": 0.25,
    "C4_c_flips": False,
    "D1": [0.33, 0.31, 0.29, 0.27, 0.26, 0.24],
    "D2": [0.33, 0.33, 0.33, 0.33, 0.33, 0.33],
    "D3_push": [0.15, 0.15, 0.17, 0.22, 0.24],
    "D3_t": (0.0, 1.0, 4.0, 20.0, 40.0),
    "Ds": (0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
}


def load_original_defs():
    """Execute only the function definitions from each original script."""
    att = ATTRACTOR_SRC.read_text()
    att_marker = 'print("="*70); print(" ATTRACTOR-STRUCTURE TEST"); print("="*70)'
    att_ns = {}
    exec(compile(att.split(att_marker, 1)[0], str(ATTRACTOR_SRC), "exec"), att_ns)

    dwe = DWELLING_SRC.read_text()
    dwe_marker = 'print("="*70); print(" DWELLING-CROSSING TEST"); print("="*70)'
    dwe_ns = {}
    exec(compile(dwe.split(dwe_marker, 1)[0], str(DWELLING_SRC), "exec"), dwe_ns)
    return att_ns, dwe_ns


att, dwe = load_original_defs()
orig_f = att["f"]
orig_sig = att["sig"]
orig_logit = att["logit"]
orig_settle = att["settle"]
orig_Dstar = att["Dstar"]
orig_make_f = dwe["make_f"]
orig_run = dwe["run"]
orig_min_push = dwe["min_push"]
orig_dwe_sig = dwe["sig"]
orig_dwe_logit = dwe["logit"]

lines = []


def emit(s=""):
    print(s)
    lines.append(s)


def fmt(x, p=8):
    arr = np.asarray(x, dtype=float)
    if arr.ndim == 0:
        return f"{float(arr):.{p}g}"
    return np.array2string(arr, precision=p, separator=", ")


# ---------------------------------------------------------------------------
# (c) first, actually — RHS comparison is cheap and tells us if (a)/(b) can match
# We'll do (c) early in the log after a short banner, then (a), (b), (d).
# ---------------------------------------------------------------------------
emit("=" * 70)
emit(" ENGINE REBUILD VERIFICATION")
emit(" rebuild from 01_EQUATIONS.md vs both original scripts")
emit("=" * 70)

emit()
emit("--- Original engines vs each other (free-running default) ---")
rng_cmp = np.random.default_rng(20261130)
n_self = 1000
X_self = rng_cmp.uniform(0.01, 0.99, size=(n_self, 8))
diff_origs_logit = []
diff_origs_nat = []
for x in X_self:
    z = orig_logit(x)
    za = orig_f(0.0, z)
    zd = orig_make_f()(0.0, z)
    diff_origs_logit.append(np.max(np.abs(za - zd)))
    xa = za * (x * (1 - x) + 1e-9)
    # dwelling denom uses stored D, same x
    xd = zd * (x * (1 - x) + 1e-9)
    diff_origs_nat.append(np.max(np.abs(xa - xd)))
emit(f"  1000 states in (0.01,0.99)^8, seed 20261130")
emit(f"  max |attractor f - dwelling make_f()|  logit RHS: {max(diff_origs_logit):.3e}")
emit(f"  max |natural RHS implied by each|:                 {max(diff_origs_nat):.3e}")

# ---------------------------------------------------------------------------
# (c) RHS: rebuild vs originals
# ---------------------------------------------------------------------------
emit()
emit("--- (c) Direct RHS comparison at random states ---")


def rhs_report(label, states, rebuild_kwargs, orig_rhs_fn):
    err_logit = []
    err_nat = []
    worst_logit = 0.0
    worst_x = None
    for x in states:
        z = reb.logit_map(x)
        r = reb.logit_rates(z, **rebuild_kwargs)
        o = np.asarray(orig_rhs_fn(0.0, z), dtype=float)
        eL = float(np.max(np.abs(r - o)))
        err_logit.append(eL)
        # natural: rebuild natural_rates vs original logit * denom
        # Use stored x (sigmoid of z) for a fair denom; clip of logit_map may have moved x.
        x_used = reb.sigmoid(z)
        rn = reb.natural_rates(x_used, **rebuild_kwargs)
        on = o * (x_used * (1.0 - x_used) + reb.CONST.logit_denom_floor)
        eN = float(np.max(np.abs(rn - on)))
        err_nat.append(eN)
        if eL > worst_logit:
            worst_logit = eL
            worst_x = x_used.copy()
    err_logit = np.array(err_logit)
    err_nat = np.array(err_nat)
    emit(f"  {label}:  n={len(states)}")
    emit(f"    max |logit  RHS rebuild - original| = {err_logit.max():.6e}   "
         f"median {np.median(err_logit):.3e}")
    emit(f"    max |natural RHS rebuild - original| = {err_nat.max():.6e}   "
         f"median {np.median(err_nat):.3e}")
    return {
        "label": label,
        "n": len(states),
        "max_logit": float(err_logit.max()),
        "median_logit": float(np.median(err_logit)),
        "max_natural": float(err_nat.max()),
        "median_natural": float(np.median(err_nat)),
        "worst_state": None if worst_x is None else worst_x.tolist(),
    }


rng = np.random.default_rng(2601130)
interior = rng.uniform(0.01, 0.99, size=(800, 8))
# 200 mixed near-boundary states: some coordinates close to 0 or 1.
near = rng.uniform(0.01, 0.99, size=(200, 8))
for i, row in enumerate(near):
    n_edge = int(rng.integers(1, 4))
    idx = rng.choice(8, size=n_edge, replace=False)
    for j in idx:
        if rng.random() < 0.5:
            row[j] = rng.uniform(1e-8, 1e-3)
        else:
            row[j] = rng.uniform(1 - 1e-3, 1 - 1e-8)
edge_states = near
all_1000 = np.vstack([interior, edge_states])
emit(f"  ensemble: 800 uniform in (0.01,0.99)^8 + 200 with 1–3 coords near a boundary")
emit(f"  seed 2601130 (distinct from the census seed)")

c_results = []
c_results.append(rhs_report(
    "rebuild vs attractor f()  [free-running, D in facets]",
    all_1000, {}, orig_f,
))
c_results.append(rhs_report(
    "rebuild vs dwelling make_f()  [free-running default]",
    all_1000, {}, orig_make_f(),
))

# Clamp and D2 control: only the dwelling script has these.
rng2 = np.random.default_rng(2601131)
X2 = rng2.uniform(0.01, 0.99, size=(400, 8))
c_results.append(rhs_report(
    "rebuild vs dwelling make_f(clamp=0.6)  [D held, D in facets]",
    X2, {"dwelling_held": 0.6, "dwelling_in_facet_terms": True},
    orig_make_f(clamp=0.6),
))
c_results.append(rhs_report(
    "rebuild vs dwelling make_f(clamp=0.6, d_in_facets=False)  [D2 control]",
    X2, {"dwelling_held": 0.6, "dwelling_in_facet_terms": False},
    orig_make_f(clamp=0.6, d_in_facets=False),
))

# Also compare helpers: sigmoid, logit, hill, D*
emit()
emit("  helper comparison (rebuild vs attractor defs) on the same 1000 logit/natural pairs:")
z_samp = orig_logit(all_1000.T).T if False else reb.logit_map(all_1000)
# all_1000 may be near bounds; use rebuild logit consistently
sig_err = np.max(np.abs(reb.sigmoid(z_samp) - orig_sig(z_samp)))
# orig_logit vs reb.logit_map on interior
logit_err = np.max(np.abs(reb.logit_map(interior) - np.array([orig_logit(x) for x in interior])))
m_grid = np.linspace(1e-6, 1 - 1e-6, 1000)
dstar_err = np.max(np.abs(reb.slaved_dwelling(m_grid) - orig_Dstar(m_grid)))
# hill at a grid
from numpy import array as _  # keep local
# original hill is in att
hill_err = np.max(np.abs(reb.hill_response(interior[:, 0]) - att["hill"](interior[:, 0])))
emit(f"    max |sigmoid rebuild - orig| = {sig_err:.6e}")
emit(f"    max |logit    rebuild - orig| = {logit_err:.6e}  (interior 800)")
emit(f"    max |Hill     rebuild - orig| = {hill_err:.6e}")
emit(f"    max |D*(m)    rebuild - orig| = {dstar_err:.6e}")

# ---------------------------------------------------------------------------
# (a) Census + C4 from the first test, using the rebuild (logit integration)
# ---------------------------------------------------------------------------
emit()
emit("--- (a) Attractor census and C4, run on the rebuild (logit integration) ---")
emit("  protocol copied from the attractor script: seed 20261130, 60 wide + 60 low-facet inits, t=90")

rng_c = np.random.default_rng(20261130)
inits_wide = [rng_c.uniform(0.01, 0.99, 8) for _ in range(60)]
inits_low = [np.concatenate([rng_c.uniform(0.01, 0.45, 4), rng_c.uniform(0.01, 0.99, 4)]) for _ in range(60)]
all_inits = inits_wide + inits_low

T_reb = np.array([reb.settle_logit(x0) for x0 in all_inits])
T_orig = np.array([orig_settle(orig_logit(x0)) for x0 in all_inits])

term_err = np.max(np.abs(T_reb - T_orig), axis=1)
emit(f"  max |terminal_rebuild - terminal_original| over 120 inits: {term_err.max():.6e}")
emit(f"  median of those per-init max-norms: {np.median(term_err):.3e}")
emit(f"  inits with max-norm > 1e-8: {int((term_err > 1e-8).sum())}")
emit(f"  inits with max-norm > 1e-6: {int((term_err > 1e-6).sum())}")

def cluster_2dp(T):
    m = T[:, :4].mean(1)
    c = T[:, 4]
    D = T[:, 7]
    clusters = sorted({(round(float(a), 2), round(float(b), 2), round(float(d), 2)) for a, b, d in zip(m, c, D)})
    counts = {}
    for k in clusters:
        counts[k] = int(((np.round(m, 2) == k[0]) & (np.round(D, 2) == k[2]) & (np.round(c, 2) == k[1])).sum())
    slave = float(np.max(np.abs(D - reb.slaved_dwelling(m))))
    return m, c, D, clusters, counts, slave, float(D.min())

m_r, c_r, D_r, cl_r, cnt_r, slave_r, minD_r = cluster_2dp(T_reb)
m_o, c_o, D_o, cl_o, cnt_o, slave_o, minD_o = cluster_2dp(T_orig)

emit(f"  rebuild clusters @ 2dp: {cl_r}  counts={cnt_r}")
emit(f"  original clusters @ 2dp: {cl_o}  counts={cnt_o}")
emit(f"  rebuild  max |D-D*(m)| = {slave_r:.6e}   min D = {minD_r:.6f}")
emit(f"  original max |D-D*(m)| = {slave_o:.6e}   min D = {minD_o:.6f}")
for k in cl_r:
    mask = (np.round(m_r, 2) == k[0]) & (np.round(c_r, 2) == k[1]) & (np.round(D_r, 2) == k[2])
    emit(f"  rebuild cluster {k}: n={int(mask.sum())}  "
         f"mean (m,c,D)=({m_r[mask].mean():.8f},{c_r[mask].mean():.8f},{D_r[mask].mean():.8f})")

# C4 on rebuild (logit) and on original, same inits
emit()
emit("  C4 protocol: settle from facets=0.10, c=Mf=Ms=D=0.30; scan one-facet nudge; set c=0.6")
lo_init = np.array([0.1, 0.1, 0.1, 0.1, 0.3, 0.3, 0.3, 0.3])
lo_reb = reb.settle_logit(lo_init)
lo_orig = orig_settle(orig_logit(lo_init))
emit(f"  rebuild LOW: {fmt(lo_reb)}   m={lo_reb[:4].mean():.6f} c={lo_reb[4]:.6f} D={lo_reb[7]:.6f}")
emit(f"  orig    LOW: {fmt(lo_orig)}   m={lo_orig[:4].mean():.6f} c={lo_orig[4]:.6f} D={lo_orig[7]:.6f}")
emit(f"  |LOW rebuild - orig| max = {np.max(np.abs(lo_reb - lo_orig)):.6e}")
is_low_r = lo_reb[:4].mean() < 0.05
is_low_o = lo_orig[:4].mean() < 0.05


def facet_min_flip(settle_fn, lo, from_natural=True):
    flip = None
    scan = []
    for dx in np.round(np.arange(0.05, 0.96, 0.05), 2):
        x = lo.copy()
        x[0] = min(lo[0] + dx, 0.98)
        after = settle_fn(x)
        m = float(after[:4].mean())
        flipped = m > 0.5
        scan.append((float(dx), m, flipped))
        if flipped and flip is None:
            flip = float(dx)
    return flip, scan


def set_c_and_settle(settle_fn, lo, c_val=0.6):
    x = lo.copy()
    x[4] = c_val
    after = settle_fn(x)
    return after, float(after[:4].mean()) > 0.5

flip_r, scan_r = facet_min_flip(reb.settle_logit, lo_reb)
flip_o, scan_o = facet_min_flip(lambda x: orig_settle(orig_logit(x)), lo_orig)
after_c_r, cflip_r = set_c_and_settle(reb.settle_logit, lo_reb)
after_c_o, cflip_o = set_c_and_settle(lambda x: orig_settle(orig_logit(x)), lo_orig)

emit(f"  rebuild min one-facet flip = {flip_r}   orig = {flip_o}   reference = {REF['C4_flip']}")
emit(f"  rebuild c=0.6 settled m={after_c_r[:4].mean():.6f} c={after_c_r[4]:.6f} flips={cflip_r}")
emit(f"  orig    c=0.6 settled m={after_c_o[:4].mean():.6f} c={after_c_o[4]:.6f} flips={cflip_o}")
for dx, m, fl in scan_r:
    if flip_r is not None and abs(dx - flip_r) <= 0.06 or dx in (0.20, 0.25, 0.30):
        emit(f"    rebuild scan dx={dx:.2f}  m={m:.4f}  flip={fl}")

# Natural-coordinate C4 / LOW as a cross-check (not required to match bit-for-bit)
emit()
emit("  cross-check: same C4 init settled in NATURAL coordinates on the rebuild")
lo_nat = reb.settle_natural(lo_init)
emit(f"  natural LOW: m={lo_nat[:4].mean():.6f} c={lo_nat[4]:.6f} D={lo_nat[7]:.6f}")
emit(f"  |natural LOW - logit LOW| max = {np.max(np.abs(lo_nat - lo_reb)):.6e}")
flip_n, _ = facet_min_flip(reb.settle_natural, lo_nat)
after_c_n, cflip_n = set_c_and_settle(reb.settle_natural, lo_nat)
emit(f"  natural min one-facet flip = {flip_n}   c=0.6 flips={cflip_n}")

# ---------------------------------------------------------------------------
# (b) Dwelling-Crossing D1/D2/D3 on the rebuild
# ---------------------------------------------------------------------------
emit()
emit("--- (b) Dwelling-Crossing D1/D2/D3, run on the rebuild (logit integration) ---")

LOW_nat = np.array([0.001, 0.001, 0.001, 0.001, 0.001, 0.01, 0.01, 0.5])
Ds = REF["Ds"]


def rebuild_min_push(natural_state, t0=0.0, duration=80.0, **engine_opts):
    """Same 0.01-grid binary search as the original, using rebuild integrate_logit."""
    x0 = float(natural_state[0])
    z = reb.logit_map(natural_state)

    def flips(k):
        zz = z.copy()
        zz[0] = reb.logit_map(min(x0 + k / 100.0, 0.98))
        z_end = reb.integrate_logit(zz, t0, t0 + duration, **engine_opts)
        return reb.sigmoid(z_end)[:4].mean() > 0.5

    lo, hi = 1, 96
    if not flips(hi):
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if flips(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo / 100.0


def original_min_push_from_natural(natural_state, t0=0.0, **make_f_kwargs):
    f = orig_make_f(**make_f_kwargs)
    z = orig_dwe_logit(natural_state)
    return orig_min_push(f, z, t0)


a_r, a_o = [], []
emit("  D1  D held fixed, D in facets:")
for Dc in Ds:
    pr = rebuild_min_push(LOW_nat, dwelling_held=Dc, dwelling_in_facet_terms=True)
    po = original_min_push_from_natural(LOW_nat, clamp=Dc)
    a_r.append(pr)
    a_o.append(po)
    emit(f"    D={Dc:.1f}  rebuild={pr}  original={po}")

b_r, b_o = [], []
emit("  D2  CONTROL, D held, D removed from coupling/decay:")
for Dc in Ds:
    pr = rebuild_min_push(LOW_nat, dwelling_held=Dc, dwelling_in_facet_terms=False)
    po = original_min_push_from_natural(LOW_nat, clamp=Dc, d_in_facets=False)
    b_r.append(pr)
    b_o.append(po)
    emit(f"    D={Dc:.1f}  rebuild={pr}  original={po}")

emit("  D3  free-running, facets start 0.10, D starts 0.02:")
z0_nat = np.array([0.10, 0.10, 0.10, 0.10, 0.05, 0.1, 0.1, 0.02])
w_r, w_o = [], []
d3_rows = []
for t in REF["D3_t"]:
    if t > 0:
        x_r = reb.sigmoid(reb.integrate_logit(reb.logit_map(z0_nat), 0.0, t))
        x_o = orig_dwe_sig(orig_run(orig_make_f(), orig_dwe_logit(z0_nat), 0.0, t))
    else:
        x_r = z0_nat.copy()
        x_o = z0_nat.copy()
    pr = rebuild_min_push(x_r, t0=t)
    po = original_min_push_from_natural(x_o, t0=t)
    w_r.append(pr)
    w_o.append(po)
    emit(f"    t={t:<4}  rebuild facets123={x_r[:3].mean():.6f} D={x_r[7]:.6f} push={pr}")
    emit(f"           orig    facets123={x_o[:3].mean():.6f} D={x_o[7]:.6f} push={po}")
    emit(f"           |state rebuild-orig| max={np.max(np.abs(x_r-x_o)):.6e}")
    d3_rows.append({"t": t, "push_rebuild": pr, "push_orig": po,
                    "state_err": float(np.max(np.abs(x_r - x_o)))})

emit(f"  D1 rebuild {a_r}  orig {a_o}  reference {REF['D1']}")
emit(f"  D2 rebuild {b_r}  orig {b_o}  reference {REF['D2']}")
emit(f"  D3 rebuild {w_r}  orig {w_o}  reference {REF['D3_push']}")

# Predicates
def pred_D1(a):
    return (None not in a) and all(a[i+1] <= a[i] for i in range(len(a)-1)) and (a[0]-a[-1] >= 0.03)

def pred_D2(b):
    return (None not in b) and (max(b)-min(b) <= 0.01)

def pred_D3(w):
    return (None not in w) and (w[-1] > w[0])

emit(f"  D1 predicate: rebuild {'HOLDS' if pred_D1(a_r) else 'FAILS'}   orig {'HOLDS' if pred_D1(a_o) else 'FAILS'}")
emit(f"  D2 predicate: rebuild {'HOLDS' if pred_D2(b_r) else 'FAILS'}   orig {'HOLDS' if pred_D2(b_o) else 'FAILS'}")
emit(f"  D3 predicate: rebuild {'HOLDS' if pred_D3(w_r) else 'FAILS'}   orig {'HOLDS' if pred_D3(w_o) else 'FAILS'}")

# Natural-coordinate D1 at two endpoints as a cross-check (expensive-ish: 2 binary searches)
emit()
emit("  cross-check: D1 endpoints in NATURAL coordinates (rebuild only)")


def rebuild_min_push_natural(natural_state, duration=80.0, **engine_opts):
    x_base = np.asarray(natural_state, dtype=float).copy()
    x0 = float(x_base[0])

    def flips(k):
        xx = x_base.copy()
        xx[0] = min(x0 + k / 100.0, 0.98)
        end = reb.integrate_natural(xx, 0.0, duration, **engine_opts)
        return end[:4].mean() > 0.5

    lo, hi = 1, 96
    if not flips(hi):
        return None
    while lo < hi:
        mid = (lo + hi) // 2
        if flips(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo / 100.0


p_nat_0 = rebuild_min_push_natural(LOW_nat, dwelling_held=0.0)
p_nat_1 = rebuild_min_push_natural(LOW_nat, dwelling_held=1.0)
emit(f"    natural D=0.0 min push = {p_nat_0}   (logit rebuild {a_r[0]})")
emit(f"    natural D=1.0 min push = {p_nat_1}   (logit rebuild {a_r[-1]})")

# ---------------------------------------------------------------------------
# (d) 20 shared inits, terminals compared
# ---------------------------------------------------------------------------
emit()
emit("--- (d) Terminal states from 20 shared inits ---")
emit("  first 10 wide + first 10 low-facet inits from the census seed 20261130, t=90")
shared = inits_wide[:10] + inits_low[:10]
rows_d = []
for i, x0 in enumerate(shared):
    tag = "wide" if i < 10 else "low"
    r_log = reb.settle_logit(x0)
    r_nat = reb.settle_natural(x0)
    o = orig_settle(orig_logit(x0))
    e_lo = float(np.max(np.abs(r_log - o)))
    e_nl = float(np.max(np.abs(r_nat - r_log)))
    e_no = float(np.max(np.abs(r_nat - o)))
    rows_d.append({
        "i": i, "stratum": tag, "init": x0.tolist(),
        "rebuild_logit": r_log.tolist(), "rebuild_natural": r_nat.tolist(),
        "original": o.tolist(),
        "err_logit_vs_orig": e_lo, "err_nat_vs_logit": e_nl, "err_nat_vs_orig": e_no,
        "orig_m": float(o[:4].mean()), "reb_m": float(r_log[:4].mean()),
    })
    emit(f"  [{tag:4} {i:02d}] logit-vs-orig {e_lo:.3e}  nat-vs-logit {e_nl:.3e}  "
         f"orig m={o[:4].mean():.4f} c={o[4]:.4f} D={o[7]:.4f}  "
         f"reb  m={r_log[:4].mean():.4f} c={r_log[4]:.4f} D={r_log[7]:.4f}")

e_lo_all = np.array([r["err_logit_vs_orig"] for r in rows_d])
e_nl_all = np.array([r["err_nat_vs_logit"] for r in rows_d])
emit(f"  max |rebuild logit terminal - original| over 20 = {e_lo_all.max():.6e}")
emit(f"  max |rebuild natural terminal - rebuild logit|   = {e_nl_all.max():.6e}")
# basin agreement
basin = lambda T: "LOW" if T[:4].mean() < 0.05 else ("HIGH" if T[:4].mean() > 0.5 else "OTHER")
n_mismatch_basin = sum(basin(np.array(r["rebuild_logit"])) != basin(np.array(r["original"])) for r in rows_d)
n_mismatch_nat = sum(basin(np.array(r["rebuild_natural"])) != basin(np.array(r["rebuild_logit"])) for r in rows_d)
emit(f"  basin disagreements, logit rebuild vs orig: {n_mismatch_basin} / 20")
emit(f"  basin disagreements, natural vs logit rebuild: {n_mismatch_nat} / 20")

# ---------------------------------------------------------------------------
# Summary of matches
# ---------------------------------------------------------------------------
emit()
emit("-" * 70)
emit(" MATCH / MISMATCH SUMMARY")
rhs_max = max(r["max_logit"] for r in c_results)
emit(f"  (c) max logit RHS error over all compared ensembles: {rhs_max:.6e}")
emit(f"  (a) census 2dp clusters rebuild={cl_r} orig={cl_o}  match={cl_r==cl_o}")
emit(f"  (a) census counts rebuild={cnt_r} orig={cnt_o}")
emit(f"  (a) C4 flip rebuild={flip_r} orig={flip_o}  c-flip rebuild={cflip_r} orig={cflip_o}")
emit(f"  (b) D1 tables equal: {a_r==a_o==REF['D1']}")
emit(f"  (b) D2 tables equal: {b_r==b_o==REF['D2']}")
emit(f"  (b) D3 tables equal: {w_r==w_o==REF['D3_push']}")
emit(f"  (d) max logit terminal error on 20 shared inits: {e_lo_all.max():.6e}")
emit(f"  (d) max natural-vs-logit terminal error on 20:   {e_nl_all.max():.6e}")

(OUTDIR / "verify_output.txt").write_text("\n".join(lines) + "\n")
summary = {
    "orig_vs_orig_logit_max": float(max(diff_origs_logit)),
    "rhs": c_results,
    "helper": {"sigmoid": float(sig_err), "logit": float(logit_err),
               "hill": float(hill_err), "Dstar": float(dstar_err)},
    "census": {
        "clusters_rebuild": [list(k) for k in cl_r],
        "clusters_orig": [list(k) for k in cl_o],
        "counts_rebuild": {str(k): v for k, v in cnt_r.items()},
        "counts_orig": {str(k): v for k, v in cnt_o.items()},
        "slave_rebuild": slave_r, "slave_orig": slave_o,
        "minD_rebuild": minD_r, "minD_orig": minD_o,
        "max_terminal_err": float(term_err.max()),
    },
    "C4": {
        "flip_rebuild": flip_r, "flip_orig": flip_o,
        "cflip_rebuild": cflip_r, "cflip_orig": cflip_o,
        "LOW_err": float(np.max(np.abs(lo_reb - lo_orig))),
        "flip_natural": flip_n, "cflip_natural": cflip_n,
        "LOW_natural_vs_logit": float(np.max(np.abs(lo_nat - lo_reb))),
    },
    "D_tables": {"D1_rebuild": a_r, "D1_orig": a_o, "D2_rebuild": b_r, "D2_orig": b_o,
                 "D3_rebuild": w_r, "D3_orig": w_o,
                 "D1_natural_endpoints": {"D0": p_nat_0, "D1": p_nat_1}},
    "shared20_max_logit_err": float(e_lo_all.max()),
    "shared20_max_nat_vs_logit": float(e_nl_all.max()),
}
(OUTDIR / "verify_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
np.save(OUTDIR / "census_rebuild.npy", T_reb)
np.save(OUTDIR / "census_original.npy", T_orig)
emit()
emit(f" Wrote {OUTDIR / 'verify_output.txt'}")
emit(f" Wrote {OUTDIR / 'verify_summary.json'}")
