# Frozen 8-variable engine — equations from the last build

Date: 30 November 2026 (America/Chicago)
Seat: GrokBot, History Seat

Primary source (“last build”): the Dwelling-Crossing script
`00_original_upload/99996ee0ecf454ba9a4131bf3fa1c1a88b6f3b8fec9393e2a6c4aeb6be2cf29e.py`
SHA-256: `8f1dee187c242ece81f6a05e47ea997a1e6cdea5b14cdc8c2861e746617bed9e`

Line numbers below refer to that file, unless marked “attractor L…”, which means the earlier Attractor-Structure script
`00_original_upload/attractor_structure_test.py`
SHA-256: `aad5835cde296fd3fd7f2670bd245111c35d519ccd23a63828d5af663024cc5a`

This note is mathematics only. The rebuild in `02_rebuild/` is written from these equations, not by copying the source.

The 2-variable genesis model lives only in the attractor script (C5) and is **out of scope**. It is not in the last build.

## 0. How the two source engines relate

The last build wraps the engine as `make_f(clamp=None, d_in_facets=True)` (L24–38). The attractor script exposes a single `f(t,z)` labelled “frozen base engine: no latch, no arming” (attractor L27–38).

When `clamp is None` and `d_in_facets is True` (the last build’s free-running default), the two vector fields are algebraically the same frozen base engine. Confirmed term by term:

| Piece | Last build | Attractor script | Same? |
|---|---|---|---|
| sigmoid, logit, Hill | L20–22 | attractor L22–24 | yes, identical |
| aggregates \(m\), \(\mathrm{div}\) | L28 | attractor L29 | yes |
| \(dD/dt\) (free) | L30, unclamped branch | attractor L32 | yes |
| clipped \(dc/dt\) | L31 | attractor L33 | yes |
| \(\mathrm{coup}\), \(\mathrm{dec}\) | L33 with \(\mathrm{Df}=D\) | attractor L34 with \(D\) | yes when `d_in_facets=True` |
| \(dx_1,dx_2,dx_3,dx_4\) | L34–36 | attractor L35–37 | yes |
| \(dM_f/dt\) | L36: `m-Mf` | attractor L31: `(m-Mf)/1.` | yes (identical) |
| \(dM_s/dt\) | L36: `(Mf-Ms)/8.` | attractor L31 | yes |
| logit-space return | L37, denom uses stored \(D\) | attractor L38, denom uses \(D\) | yes when unclamped |

Intentional extensions present only in the last build:

1. **Clamp** (L27, L30): if a clamp value is set, the symbol \(D\) used in the ODEs is replaced by that constant, and \(dD/dt=0\). The stored coordinate \(D_{\mathrm{state}}=\sigma(z_D)\) is still what goes into the logit denominator (L26, L37).
2. **D2 control** (L32–33): if `d_in_facets` is false, \(D\) is removed from \(\mathrm{coup}\) and \(\mathrm{dec}\) only. It still enters \(dc/dt\) and, when unclamped, \(dD/dt\).

## 1. State

Eight coordinates in the unit interval, recovered from logit-space integrators by the sigmoid (L26):

\[
(x_1,x_2,x_3,x_4,c,M_f,M_s,D_{\mathrm{state}}) = \sigma(z)
\]

| Symbol | Role |
|---|---|
| \(x_1,x_2,x_3,x_4\) | four facets (activity on or off) |
| \(c\) | closure |
| \(M_f\) | fast memory, tracking mean facet level |
| \(M_s\) | slow memory, tracking fast memory |
| \(D_{\mathrm{state}}\) | stored dwelling |

Plain English: the engine lives in eight numbers between 0 and 1. The first four are the facets; \(c\) is how closed the system is; two memories follow the facets at different speeds; \(D\) is dwelling.

In the free-running engine the symbol \(D\) below is \(D_{\mathrm{state}}\). Under a clamp (L27), \(D\) in the ODEs means the clamp value, while \(D_{\mathrm{state}}\) remains the stored coordinate.

## 2. Helpers

### 2.1 Sigmoid — L20 (attractor L22)

\[
\sigma(z) = \frac{1}{1+e^{-\mathrm{clip}(z,-60,60)}}
\]

Plain English: maps a real logit coordinate back to a value in \((0,1)\). The clip keeps the exponential from overflowing.

### 2.2 Logit — L21 (attractor L23)

\[
\mathrm{logit}(x) = \log\frac{\tilde{x}}{1-\tilde{x}},\qquad \tilde{x}=\mathrm{clip}(x,10^{-9},1-10^{-9})
\]

Plain English: the inverse map, used to put a natural-space state into the integrator’s coordinates. The clip keeps 0 and 1 from mapping to \(\pm\infty\).

### 2.3 Hill drive — L22 (attractor L24)

Defaults: \(g=10\), \(k=1/2\), \(n=6\).

\[
H(x) = \frac{g\,x^{n}}{k^{n}+x^{n}+10^{-12}}
\]

Plain English: a sharp, saturating “on” signal for each facet. With \(n=6\) and half-max at \(k=1/2\), a facet below about one half contributes almost nothing; above it, the drive rises quickly toward \(g=10\). The \(10^{-12}\) term is a floor so the denominator is never zero.

## 3. Aggregates — L28 (attractor L29)

\[
m = \frac{x_1+x_2+x_3+x_4}{4}
\]

\[
\mathrm{div} = \sqrt{\frac{1}{4}\sum_{i=1}^{4}(x_i-m)^{2}}
\]

(`numpy.std` default, `ddof=0`: population standard deviation, not the Bessel-corrected sample std.)

\[
s_i = H(x_i),\qquad i=1,2,3,4
\quad\text{(L29; attractor L30)}
\]

Plain English: \(m\) is how on the facets are, on average. \(\mathrm{div}\) is how much they disagree. \(s_i\) is the Hill-shaped drive coming off each facet.

## 4. Natural-space ODEs (\(\mathrm{d}x/\mathrm{d}t\))

These are the components of the array `d` on L34–36 (attractor L35–37), before the logit change of variables.

### 4.1 Dwelling — L30 (attractor L32)

Free-running (\(D\) not held):

\[
\frac{\mathrm{d}D}{\mathrm{d}t} = 0.8\,(1-m)\,(1-D) - 0.25\,m\,D
\]

Under a clamp (L30, first branch):

\[
\frac{\mathrm{d}D}{\mathrm{d}t} = 0
\]

Plain English: dwelling fills when the facets are off, and drains when they are on. If \(D\) is held for a test, it does not move.

### 4.2 Closure, then clip — L31 (attractor L33)

Unclipped increment:

\[
\widetilde{\frac{\mathrm{d}c}{\mathrm{d}t}}
= 2.5\,\mathrm{div}\,(1-c) - m\,c - 1.2\,D\,c - 1.4\,(1-x_4)\,c\,(1-D)
\]

Then a hard clip:

\[
\frac{\mathrm{d}c}{\mathrm{d}t} = \mathrm{clip}\!\left(\widetilde{\frac{\mathrm{d}c}{\mathrm{d}t}},\,-2,\,2\right)
\]

Plain English: disagreement among the facets opens the system (raises \(c\) toward 1). Mean facet activity, and dwelling, both push closure back down. The last term is a further drain on \(c\) when facet \(x_4\) is off and dwelling is not full. The clip stops the closure rate from exceeding 2 in either direction.

Note: this equation uses \(D\) itself, not the D2 control switch \(\mathrm{Df}\). Even in the D2 control, dwelling still acts on closure.

### 4.3 Coupling and decay — L32–33 (attractor L34)

Control switch (L32):

\[
\mathrm{Df} =
\begin{cases}
D & \text{if dwelling acts on the facets (default)}\\
0 & \text{D2 control: dwelling removed from coupling and decay}
\end{cases}
\]

\[
\mathrm{coup} = 1 + 0.7\,(1-c) + 1.5\,\mathrm{Df}
\]

\[
\mathrm{dec} = 0.22\,(1+0.55\,c)\,(1-0.6\,\mathrm{Df})
\]

Plain English: \(\mathrm{coup}\) is how strongly facets 1–3 excite each other. It is larger when the system is open (low \(c\)) and when dwelling is high. \(\mathrm{dec}\) is how fast those facets fade. It is larger when the system is closed (high \(c\)) and smaller when dwelling is high. The D2 control sets \(\mathrm{Df}=0\), so both factors ignore dwelling; \(D\) still appears in \(dc/dt\).

### 4.4 Facets 1–3 — L34–36 (attractor L35–37)

\[
\frac{\mathrm{d}x_1}{\mathrm{d}t} = \mathrm{coup}\cdot\frac{s_2+s_3+s_4}{3}\,(1-x_1) - \mathrm{dec}\,x_1
\]

\[
\frac{\mathrm{d}x_2}{\mathrm{d}t} = \mathrm{coup}\cdot\frac{s_1+s_3+s_4}{3}\,(1-x_2) - \mathrm{dec}\,x_2
\]

\[
\frac{\mathrm{d}x_3}{\mathrm{d}t} = \mathrm{coup}\cdot\frac{s_1+s_2+s_4}{3}\,(1-x_3) - \mathrm{dec}\,x_3
\]

Plain English: each of the first three facets is turned on by the average Hill drive of the other three, scaled by \(\mathrm{coup}\), and turns itself off at rate \(\mathrm{dec}\). The \((1-x_i)\) factor is a logistic cap: a facet already at 1 cannot rise further.

### 4.5 Facet 4 — L35–36 (attractor L36–37)

\[
\frac{\mathrm{d}x_4}{\mathrm{d}t} = 0.05\cdot\frac{s_1+s_2+s_3}{3}\,(1-x_4) - 0.44\,x_4
\]

Plain English: facet 4 is a weaker, faster-fading member. It is driven only by facets 1–3, with a much smaller gain (0.05, not \(\mathrm{coup}\)) and a larger decay (0.44, not \(\mathrm{dec}\)). Dwelling does not enter this equation directly.

### 4.6 Memories — L36 (attractor L31)

\[
\frac{\mathrm{d}M_f}{\mathrm{d}t} = m - M_f
\qquad\text{(attractor script writes this as }(m-M_f)/1\text{)}
\]

\[
\frac{\mathrm{d}M_s}{\mathrm{d}t} = \frac{M_f - M_s}{8}
\]

Plain English: fast memory chases the current mean facet level on a timescale of 1. Slow memory chases fast memory on a timescale of 8. Neither memory feeds back into the other six equations in this frozen engine; they are carried state.

## 5. Logit-space change of variables — L37 (attractor L38)

Let \(x=(x_1,x_2,x_3,x_4,c,M_f,M_s,D_{\mathrm{state}})\) be the natural state, and let \(\mathrm{d}x/\mathrm{d}t\) be the eight-vector of Section 4. The integrator steps in \(z=\mathrm{logit}(x)\). Differentiating \(\sigma(z)=x\) gives \(\mathrm{d}x = x(1-x)\,\mathrm{d}z\), so

\[
\frac{\mathrm{d}z}{\mathrm{d}t} = \frac{\mathrm{d}x/\mathrm{d}t}{x\,(1-x)+10^{-9}}.
\]

The \(10^{-9}\) floor is in the source. The denominator uses the *stored* dwelling \(D_{\mathrm{state}}\), not the clamp value (L26, L37). Under a clamp, \(\mathrm{d}D/\mathrm{d}t=0\), so \(z_D\) stays put, but the metric for that coordinate is taken from the stored sigmoid, not from the clamp.

Plain English: the original integrates in logit space so the state cannot leave \((0,1)\). This formula converts the natural rates of Section 4 into rates for those logit coordinates.

Integrator settings used with this vector field in both source scripts: `solve_ivp`, method Radau, `rtol=1e-8`, `atol=1e-10`, `max_step=0.5` (last build L41; attractor L41).

## 6. Constants

| Symbol / role | Value | Source |
|---|---|---|
| Hill gain \(g\) | 10 | L22 |
| Hill half-max \(k\) | 1/2 | L22 |
| Hill Hill-coefficient \(n\) | 6 | L22 |
| Hill denom floor | \(10^{-12}\) | L22 |
| sigmoid clip | \(\pm 60\) | L20 |
| logit clip | \(10^{-9}\) | L21 |
| dwelling fill rate | 0.8 | L30 |
| dwelling drain rate | 0.25 | L30 |
| diversity drive on \(c\) | 2.5 | L31 |
| mean-facet drain on \(c\) | 1 (coefficient of \(m c\)) | L31 |
| dwelling drain on \(c\) | 1.2 | L31 |
| \(x_4\)–dwelling drain on \(c\) | 1.4 | L31 |
| \(dc/dt\) clip | \([-2,2]\) | L31 |
| base coupling | 1 | L33 |
| openness term in \(\mathrm{coup}\) | 0.7 | L33 |
| dwelling term in \(\mathrm{coup}\) | 1.5 | L33 |
| base decay | 0.22 | L33 |
| closure term in \(\mathrm{dec}\) | 0.55 | L33 |
| dwelling reduction in \(\mathrm{dec}\) | 0.6 | L33 |
| \(x_4\) gain | 0.05 | L35 |
| \(x_4\) decay | 0.44 | L35 |
| \(M_f\) timescale | 1 | L36 |
| \(M_s\) timescale | 8 | L36 |
| logit-denom floor | \(10^{-9}\) | L37 |

## 7. D2 control variant — L32–33

Set \(\mathrm{Df}=0\). Then

\[
\mathrm{coup} = 1 + 0.7\,(1-c),\qquad
\mathrm{dec} = 0.22\,(1+0.55\,c).
\]

All other equations, including \(dc/dt\) and free-running \(dD/dt\), are unchanged and still use \(D\).

Plain English: this is the control arm of the Dwelling-Crossing test. If min-push still fell with \(D\) after this switch, the D1 effect would be coming from somewhere other than facet coupling and decay (for example from the leftover \(D\) in \(dc/dt\)).

## 8. Derived slaving relation \(D^*(m)\)

This formula is written out in the attractor script (attractor L11, L42). It is not printed in the last build, but it follows at once from the last build’s free-running dwelling equation (L30) by setting \(\mathrm{d}D/\mathrm{d}t=0\):

\[
0.8\,(1-m)\,(1-D) - 0.25\,m\,D = 0
\]

\[
0.8\,(1-m) = D\bigl(0.8\,(1-m)+0.25\,m\bigr)
\]

\[
D^*(m) = \frac{0.8\,(1-m)}{0.8\,(1-m)+0.25\,m}
\quad\text{for }m\in(0,1].
\]

At \(m=0\), \(D^*=1\). At \(m=1\), \(D^*=0\).

Plain English: in the frozen engine, dwelling is not a free state at equilibrium. Once the facets have settled to a mean \(m\), \(D\) is forced to this value. That is the C2 claim of the attractor-structure test.

## 9. Out of scope

The 2-variable genesis model (attractor C5, attractor L75–90) is not in the last build and is not rebuilt here.
