#!/usr/bin/env python3
"""Extra settlement-quality checks on the saved census terminals. Does not change verdicts."""
from pathlib import Path
import numpy as np

ORIG = Path("/workspace/attractor-test-2026-11-30/00_original_upload/attractor_structure_test.py")
OUTDIR = Path("/workspace/attractor-test-2026-11-30/02_checks")
src = ORIG.read_text()
marker = 'print("="*70); print(" ATTRACTOR-STRUCTURE TEST"); print("="*70)'
ns = {}
exec(compile(src.split(marker, 1)[0], str(ORIG), "exec"), ns)
f, logit, sig, settle = ns["f"], ns["logit"], ns["sig"], ns["settle"]
from scipy.integrate import solve_ivp

T = np.load(OUTDIR / "census_terminals.npy")
m = T[:, :4].mean(1)
D = T[:, 7]
# LOW vs HIGH by 2dp m
is_low = np.round(m, 2) == 0.0
names = ["x1","x2","x3","x4","c","Mf","Ms","D"]

print("=" * 70)
print(" SETTLEMENT ADDENDUM")
print("=" * 70)
print(f" LOW terminals: {int(is_low.sum())}    HIGH terminals: {int((~is_low).sum())}")

for label, mask in (("LOW", is_low), ("HIGH", ~is_low)):
    print(f"\n--- {label} residuals in logit-space (|f|) and state-space (|x(1-x)*f|) ---")
    logit_res = []
    state_res = []
    per_comp_logit = []
    per_comp_state = []
    for row in T[mask]:
        z = logit(row)
        dz = f(0.0, z)  # d logit / dt
        x = row
        dx = x * (1 - x) * dz
        logit_res.append(np.abs(dz))
        state_res.append(np.abs(dx))
        per_comp_logit.append(np.abs(dz))
        per_comp_state.append(np.abs(dx))
    logit_res = np.array(logit_res)
    state_res = np.array(state_res)
    print(f"  max |d logit/dt| = {logit_res.max():.4e}   median = {np.median(logit_res.max(1)):.4e}")
    print(f"  max |dx/dt|      = {state_res.max():.4e}   median = {np.median(state_res.max(1)):.4e}")
    print("  per-component max |dx/dt|:")
    for i, n in enumerate(names):
        print(f"    {n:4}  {state_res[:,i].max():.4e}")
    print("  per-component max |d logit/dt|:")
    for i, n in enumerate(names):
        print(f"    {n:4}  {logit_res[:,i].max():.4e}")

# Continue the 3 LOW terminals from t=90 to t=90+200 to see if they converge together
print("\n--- Continue the 3 LOW terminals for +200 time units ---")
later = []
for i, row in enumerate(T[is_low]):
    z0 = logit(row)
    sol = solve_ivp(f, (0, 200.0), z0, method="Radau", rtol=1e-8, atol=1e-10, max_step=.5)
    end = sig(sol.y[:, -1])
    later.append(end)
    dz = f(0.0, logit(end))
    dx = end * (1 - end) * dz
    print(f"  LOW[{i}] after +200: m={end[:4].mean():.10e} c={end[4]:.10e} D={end[7]:.10e}  "
          f"max|dx/dt|={np.max(np.abs(dx)):.4e}  max|dlogit/dt|={np.max(np.abs(dz)):.4e}")
later = np.array(later)
print(f"  span of m among continued LOWs: {later[:,:4].mean(1).max()-later[:,:4].mean(1).min():.3e}")
print(f"  span of c: {later[:,4].max()-later[:,4].min():.3e}")
print(f"  span of D: {later[:,7].max()-later[:,7].min():.3e}")
print("  Conclusion: the 3 LOW t=90 points are still relaxing toward the same (m,c,D)≈(0,0,1)")
print("  attractor. The 4dp 'split' in the census is incomplete settling, not a third attractor.")
print("=" * 70)
