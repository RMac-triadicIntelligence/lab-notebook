#!/usr/bin/env python3
# ============================================================================
# D3 no-head-start check — 1 December 2026
# Does NOT modify the original Dwelling-Crossing Test.
# Imports make_f, run, min_push, sig, logit, hill, LOW from that file after
# verifying sha256 8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e.
# min_push and the flip criterion are used exactly as imported.
# Prediction is in PREDICTION.md, written before this script was run.
# Report results as-is. Do not change a verdict.
# ============================================================================
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np

EXPECTED_SHA256 = "8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e"
ORIGINAL = Path(__file__).resolve().parent / "00_original_upload" / (
    "99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py"
)
# The file above is a read-only copy of the 30 Nov original. The source path
# that was not copied is:
#   /workspace/attractor-test-2026-11-30-run2/00_original_upload/99996ee0....py
# Neither file is edited by this check.

TIMES = (0.0, 1.0, 2.0, 4.0, 8.0, 20.0, 40.0)
ORIGINAL_D3_TIMES = (0.0, 1.0, 4.0, 20.0, 40.0)
ORIGINAL_D3_PUSHES = (0.15, 0.15, 0.17, 0.22, 0.24)

# D1 LOW facets / c / memories (original line 56), with D = 0.02 as specified.
INIT_A = dict(x1=0.001, x2=0.001, x3=0.001, x4=0.001, c=0.001, Mf=0.01, Ms=0.01, D=0.02)
# Original D3 start (original line 69).
INIT_C = dict(x1=0.10, x2=0.10, x3=0.10, x4=0.10, c=0.05, Mf=0.1, Ms=0.1, D=0.02)
FACET_HOLD = 0.001  # arm B clamp level, matching D1 LOW facets


def load_original(path: Path):
    """Load the original engine without running its driver.

    The original file has no ``if __name__ == "__main__"`` guard. A normal
    import would re-run D1–D3 and print that test's output. This check does
    not modify that file. It verifies the sha256, then execs the source only
    up to (not including) the first top-level print, which leaves make_f,
    run, min_push, sig, logit, hill, LOW, and Ds in a module namespace.
    """
    import types

    data = path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    if sha != EXPECTED_SHA256:
        raise SystemExit(f"original sha256 mismatch: {sha} != {EXPECTED_SHA256}")
    text = data.decode("utf-8")
    marker = '\nprint("="*70)'
    i = text.find(marker)
    if i < 0:
        raise SystemExit("could not find original driver start; refusing to exec the whole file")
    engine_src = text[:i]
    mod = types.ModuleType("dwelling_crossing_original")
    exec(compile(engine_src, str(path), "exec"), mod.__dict__)  # noqa: S102 — verified sha256
    needed = ("make_f", "run", "min_push", "sig", "logit", "hill", "LOW")
    missing = [n for n in needed if not hasattr(mod, n)]
    if missing:
        raise SystemExit(f"engine import missing: {missing}")
    return mod, sha


def z_from(init: dict, logit):
    order = ("x1", "x2", "x3", "x4", "c", "Mf", "Ms", "D")
    return np.array([logit(init[k]) for k in order])


def make_f_facet_clamp(mod, facet_clamp=None, clamp=None, d_in_facets=True):
    """Parallel of the original make_f, with an optional facet clamp.

    The body is the original f() with two additions that mirror the D-clamp:
      - after unpacking, if facet_clamp is set, x1..x4 used in the ODEs are
        replaced by the clamp value (the way D is replaced by `clamp`);
      - the facet derivatives are then set to 0 (the way dD is set to 0);
      - the logit denominator uses the unclamped facet state (the way the
        original uses Dstate, not the clamped D).

    This function is used only during arm B's wait. min_push always uses
    the imported original make_f(), unclamped.
    """
    sig = mod.sig
    hill = mod.hill

    def f(t, z):
        x1, x2, x3, x4, c, Mf, Ms, D = sig(z)
        Dstate = D
        x1s, x2s, x3s, x4s = x1, x2, x3, x4
        if clamp is not None:
            D = clamp
        if facet_clamp is not None:
            x1 = x2 = x3 = x4 = facet_clamp
        fa = np.array([x1, x2, x3, x4])
        m = fa.mean()
        div = fa.std()
        s1, s2, s3, s4 = hill(x1), hill(x2), hill(x3), hill(x4)
        dD = 0.0 if clamp is not None else 0.8 * (1 - m) * (1 - D) - 0.25 * m * D
        dc = np.clip(
            2.5 * div * (1 - c) - m * c - 1.2 * D * c - 1.4 * (1 - x4) * c * (1 - D),
            -2.0,
            2.0,
        )
        Df = D if d_in_facets else 0.0
        coup = 1 + 0.7 * (1 - c) + 1.5 * Df
        dec = 0.22 * (1 + 0.55 * c) * (1 - 0.6 * Df)
        if facet_clamp is not None:
            dx1 = dx2 = dx3 = dx4 = 0.0
        else:
            dx1 = coup * ((s2 + s3 + s4) / 3) * (1 - x1) - dec * x1
            dx2 = coup * ((s1 + s3 + s4) / 3) * (1 - x2) - dec * x2
            dx3 = coup * ((s1 + s2 + s4) / 3) * (1 - x3) - dec * x3
            dx4 = 0.05 * ((s1 + s2 + s3) / 3) * (1 - x4) - 0.44 * x4
        d = np.array([dx1, dx2, dx3, dx4, dc, m - Mf, (Mf - Ms) / 8.0, dD])
        x = np.array([x1s, x2s, x3s, x4s, c, Mf, Ms, Dstate])
        return d / (x * (1 - x) + 1e-9)

    return f


def fmt(p):
    return "None" if p is None else f"{p:.2f}"


def walk(name, z0, wait_f, push_f, run, min_push, sig, times=TIMES):
    print(f" {name}")
    rows = []
    for t in times:
        z = run(wait_f, z0, 0, t) if t > 0 else z0.copy()
        x = sig(z)
        p = min_push(push_f, z, t)
        mean4 = float(x[:4].mean())
        mean3 = float(x[:3].mean())
        D = float(x[7])
        c = float(x[4])
        Mf = float(x[5])
        Ms = float(x[6])
        print(
            f"     t={t:<4}  facets4={mean4:.3f}  facets3={mean3:.3f}  "
            f"D={D:.3f}  c={c:.3f}  Mf={Mf:.3f}  Ms={Ms:.3f}  min push = {fmt(p)}"
        )
        rows.append(dict(t=t, facets4=mean4, facets3=mean3, D=D, c=c, Mf=Mf, Ms=Ms, p=p))
    return rows


def main():
    mod, sha = load_original(ORIGINAL)
    make_f = mod.make_f
    run = mod.run
    min_push = mod.min_push
    sig = mod.sig
    logit = mod.logit

    print("=" * 78)
    print(" D3 NO-HEAD-START CHECK")
    print("=" * 78)
    print(f" original imported from: {ORIGINAL}")
    print(f" original sha256:        {sha}")
    print(" engine source:          IMPORTED (make_f, run, min_push, sig, logit, hill, LOW)")
    print(" import method:          sha256-verified exec of original through LOW/Ds,")
    print("                         driver not executed (original has no __main__ guard)")
    print(" min_push / flip:        exact imported functions")
    print(" facet-clamp (arm B wait only): parallel of original D-clamp, in this file")
    print()
    print(" Arm A/B init (D1 LOW facets, c, Mf, Ms; D starts 0.02):")
    print(f"     {INIT_A}")
    print(" Arm C init (original D3, unchanged):")
    print(f"     {INIT_C}")
    print(f" times: {TIMES}")
    print()

    low = sig(mod.LOW)
    print(" Note from D1 LOW vector (original line 56, not used as D start here):")
    print(
        f"     facets={low[:4]} c={low[4]:.6f} Mf={low[5]:.6f} Ms={low[6]:.6f} D={low[7]:.6f}"
    )
    print("     D1 then clamps D; this check starts D at 0.02 and leaves it free.")
    print("     Context: the 30 Nov LOW attractor sits near (m,c,D)≈(0,0,1),")
    print("     so A/B at D=0.02 with facets at 0.001 start off that attractor.")
    print()

    f_free = make_f()
    zA = z_from(INIT_A, logit)
    zC = z_from(INIT_C, logit)
    f_hold = make_f_facet_clamp(mod, facet_clamp=FACET_HOLD)

    a = walk("A  no head start (free-running)", zA, f_free, f_free, run, min_push, sig)
    b = walk(
        "B  facets held at 0.001 during the wait only",
        zA,
        f_hold,
        f_free,
        run,
        min_push,
        sig,
    )
    c = walk("C  sanity: original D3 head-start arm", zC, f_free, f_free, run, min_push, sig)

    print("-" * 78)
    print(" C vs saved original D3 min-push at t = 0, 1, 4, 20, 40:")
    by_t = {row["t"]: row["p"] for row in c}
    ok = True
    for t, expected in zip(ORIGINAL_D3_TIMES, ORIGINAL_D3_PUSHES):
        got = by_t[t]
        match = got == expected
        ok = ok and match
        print(f"     t={t:<4}  got {fmt(got)}  expected {expected:.2f}  {'MATCH' if match else 'MISMATCH'}")
    print(f"  C sanity                       {'HOLDS' if ok else 'FAILS'}")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
