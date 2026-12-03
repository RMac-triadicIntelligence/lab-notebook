# Engine rebuild from equations — GrokBot History Seat

Date: 30 November 2026 (America/Chicago)
Seat: GrokBot, History Seat (Triadic falsifier work)

The last build is the Dwelling-Crossing script
`00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
(SHA-256 `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`).
The earlier Attractor-Structure script is in the same folder
(`attractor_structure_test.py`, SHA-256 `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`).

The engine was written out as mathematics in `01_EQUATIONS.md`, then re-implemented in `02_rebuild/engine_rebuild.py` from that note, not by copying either source. Original engines were imported only inside `03_verify/`, and only for comparison. The rebuild was not tuned to force agreement. Nothing was published.

## Standard disclosure

On 9 November 2026 I was exposed to sealed material through the shared conductor chat; that exposure was not used here.

## Do the two source engines match?

Yes, in the free-running default. Term-by-term, the last build’s `make_f(clamp=None, d_in_facets=True)` is the same frozen 8-variable engine as the attractor script’s `f` (“no latch, no arming”). Direct comparison at 1,000 random states: max absolute difference in both logit-space and implied natural-space right-hand sides is **0**.

Two intentional extensions exist only in the last build:

- **Clamp:** \(D\) in the ODEs can be held at a constant, with \(dD/dt=0\). The logit denominator still uses the stored dwelling coordinate.
- **D2 control:** \(D\) can be removed from the facet coupling and decay factors only. It still enters the closure equation.

One spelling difference that does not change the math: the attractor script writes \(dM_f/dt=(m-M_f)/1\); the last build writes \(m-M_f\).

The 2-variable genesis model is only in the attractor script (C5) and is out of scope here.

## Compact equations (full forms and line citations in `01_EQUATIONS.md`)

State: \((x_1,x_2,x_3,x_4,c,M_f,M_s,D)\), each in \((0,1)\). Helpers: \(\sigma(z)=1/(1+e^{-\mathrm{clip}(z,\pm60)})\), \(\mathrm{logit}(x)=\log(\tilde{x}/(1-\tilde{x}))\) with \(\tilde{x}\) clipped to \((10^{-9},1-10^{-9})\), and \(H(x)=10\,x^6/((1/2)^6+x^6+10^{-12})\). Aggregates: \(m=\mathrm{mean}(x_{1:4})\), \(\mathrm{div}=\mathrm{std}(x_{1:4})\) (population, \(\mathrm{ddof}=0\)), \(s_i=H(x_i)\).

\[
\frac{dD}{dt}=0.8(1-m)(1-D)-0.25\,m D
\quad\text{(0 if \(D\) is held)}
\]

\[
\frac{dc}{dt}=\mathrm{clip}\bigl(2.5\,\mathrm{div}\,(1-c)-m c-1.2 D c-1.4(1-x_4)c(1-D),\,-2,\,2\bigr)
\]

\(\mathrm{Df}=D\) by default, or \(0\) in the D2 control:

\[
\mathrm{coup}=1+0.7(1-c)+1.5\,\mathrm{Df},\qquad
\mathrm{dec}=0.22(1+0.55 c)(1-0.6\,\mathrm{Df})
\]

\[
\frac{dx_1}{dt}=\mathrm{coup}\tfrac{s_2+s_3+s_4}{3}(1-x_1)-\mathrm{dec}\,x_1
\quad\text{(and cyclic for \(x_2,x_3\))}
\]

\[
\frac{dx_4}{dt}=0.05\tfrac{s_1+s_2+s_3}{3}(1-x_4)-0.44\,x_4
\]

\[
\frac{dM_f}{dt}=m-M_f,\qquad \frac{dM_s}{dt}=(M_f-M_s)/8
\]

Integration is in logit space: \(dz/dt=(dx/dt)/(x(1-x)+10^{-9})\), with the stored \(D\) in the denominator. At equilibrium, setting \(dD/dt=0\) gives the slaving relation \(D^*(m)=0.8(1-m)/(0.8(1-m)+0.25 m)\).

## Verification results

Interpreter: `/workspace/venv-attractor/bin/python`, Python 3.13.5, numpy 2.5.5, scipy 1.18.1. Same Radau settings as the sources (`rtol=1e-8`, `atol=1e-10`, `max_step=0.5`).

**(c) Right-hand side, ~1,000 random states** (800 uniform in \((0.01,0.99)^8\) plus 200 with some coordinates near a boundary; seed 2601130):

| Comparison | max \|logit RHS\| | max \|natural RHS\| |
|---|---|---|
| rebuild vs attractor `f` (free-running) | \(1.46\times10^{-11}\) | \(5.33\times10^{-15}\) |
| rebuild vs dwelling `make_f()` (default) | \(1.46\times10^{-11}\) | \(5.33\times10^{-15}\) |
| rebuild vs `make_f(clamp=0.6)` (400 states) | \(2.27\times10^{-13}\) | \(5.33\times10^{-15}\) |
| rebuild vs D2 control, clamp 0.6 (400 states) | \(1.14\times10^{-13}\) | \(3.55\times10^{-15}\) |

Median logit error is 0 in every ensemble. Helpers (sigmoid, logit, Hill, \(D^*\)) match the originals with max error **0**. The \(10^{-11}\) logit residual is floating-point noise, amplified near the boundary by the \(x(1-x)+10^{-9}\) divisor. It is not a missed term.

**(a) Census and C4** (seed 20261130, 60 wide + 60 low-facet inits, \(t=90\)):

- Two attractors at 2 decimal places, both seats: LOW \((m,c,D)=(0.00,0.00,1.00)\) count 3; HIGH \((0.87,0.23,0.32)\) count 117.
- HIGH mean on the rebuild: \(m=0.87327501\), \(c=0.22626765\), \(D=0.31711101\).
- max \(|D-D^*(m)|=1.849469\times10^{-6}\) (both). min terminal \(D=0.317111\) (both), above \(D_a=0.22\).
- max \|rebuild terminal − original terminal\| over 120 inits: \(2.22\times10^{-16}\).
- C4: LOW reached, min one-facet flip **0.25**, closure set to 0.6 does **not** flip — rebuild and original, and the rebuild’s natural-coordinate cross-check, all agree. Rebuild vs original LOW state: difference 0.

**(b) Dwelling-Crossing tables** (rebuild logit vs original, and vs the already-verified printed run):

- D1: 0.33, 0.31, 0.29, 0.27, 0.26, 0.24 at \(D=0.0\ldots1.0\). Exact match. Predicate HOLDS.
- D2: 0.33 at every \(D\). Exact match. Predicate HOLDS.
- D3: min push 0.15, 0.15, 0.17, 0.22, 0.24 at \(t=0,1,4,20,40\). Exact match, and the intermediate states match with error 0. Predicate HOLDS.
- Natural-coordinate D1 endpoints on the rebuild: 0.33 at \(D=0\) and 0.24 at \(D=1\), same as logit.

**(d) Twenty shared inits** (first 10 wide + first 10 low-facet from the census seed, \(t=90\)):

- max \|rebuild logit − original\| = \(2.22\times10^{-16}\).
- max \|rebuild natural − rebuild logit\| = \(1.01\times10^{-12}\).
- Basin disagreements: 0 / 20 (all twenty of this subset went to HIGH; the three LOW census members were later in the 120 and already matched in (a)).

## Discrepancies

No formula-level mismatch was found. The only nonzero differences are numerical:

1. Logit-space RHS residuals up to \(1.46\times10^{-11}\) at a few near-boundary states (median 0). Natural-space residuals stay at ~\(5\times10^{-15}\). Terminals still agree to machine epsilon under the original (logit) integrator.
2. Natural-coordinate integration, which the sources do not use, differs from logit stepping by about \(10^{-12}\) on the twenty HIGH terminals and by \(1.8\times10^{-9}\) on the C4 LOW state. Flip thresholds were unchanged.

## Falsifier notes

**F1.** Identity of the two source engines holds only for the free-running, dwelling-in-facets default. The last build’s clamp and D2 switch are real extensions. The leftover \(D\) in \(dc/dt\) under the D2 control is still there, as noted in the Dwelling-Crossing checks; it did not move min-push at the 0.01 grid in that test.

**F2.** The RHS residual of \(1.46\times10^{-11}\) is reported honestly and was not tuned away. It is consistent with floating-point associativity (for example the rebuild’s explicit population std versus `numpy.std`) plus division by a tiny logit denominator near 0 or 1. It did not move any census, C4, or D1–D3 result.

**F3.** Natural-coordinate integration clips to \((10^{-9},1-10^{-9})\) and is a cross-check only. Near the LOW attractor it can, in principle, lag or overshoot the logit stepper. In this run it did not change any reported threshold.

**F4.** The 2-variable genesis model was not in the last build and was not rebuilt.

**F5.** Memories \(M_f\) and \(M_s\) are carried state in this frozen engine: they do not appear on the right-hand side of the other six equations. A later build that closes that loop would be a different engine.

## Secret scan

All files in this packet were secret-scanned (API keys, tokens, private keys, passwords, connection strings). Clean. No secrets present.
