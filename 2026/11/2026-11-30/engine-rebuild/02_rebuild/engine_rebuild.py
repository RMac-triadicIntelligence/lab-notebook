#!/usr/bin/env python3
"""Frozen 8-variable dwelling engine, rebuilt from 01_EQUATIONS.md.

Written from the equation note, not by copying either source script.
Integrator defaults match the sources (Radau, rtol=1e-8, atol=1e-10, max_step=0.5)
so later verification can be a fair comparison; the vector field itself is
what was rebuilt from the equations.

State layout (natural coordinates, each in (0, 1)):
    [facet_1, facet_2, facet_3, facet_4, closure, memory_fast, memory_slow, dwelling]
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

# ----- named positions in the 8-vector --------------------------------------
FACET_1, FACET_2, FACET_3, FACET_4 = 0, 1, 2, 3
CLOSURE, MEMORY_FAST, MEMORY_SLOW, DWELLING = 4, 5, 6, 7
N_STATE = 8


@dataclass(frozen=True)
class EngineConstants:
    """All numeric constants listed in 01_EQUATIONS.md section 6."""

    hill_gain: float = 10.0
    hill_half: float = 0.5
    hill_power: float = 6.0
    hill_floor: float = 1e-12
    sigmoid_clip: float = 60.0
    logit_bound: float = 1e-9
    dwell_fill: float = 0.8
    dwell_drain: float = 0.25
    closure_diversity: float = 2.5
    closure_mean_drain: float = 1.0
    closure_dwell_drain: float = 1.2
    closure_facet4_drain: float = 1.4
    closure_rate_limit: float = 2.0
    couple_base: float = 1.0
    couple_openness: float = 0.7
    couple_dwell: float = 1.5
    decay_base: float = 0.22
    decay_closure: float = 0.55
    decay_dwell_cut: float = 0.6
    facet4_gain: float = 0.05
    facet4_decay: float = 0.44
    memory_fast_time: float = 1.0
    memory_slow_time: float = 8.0
    logit_denom_floor: float = 1e-9


CONST = EngineConstants()

# Integrator defaults, as in both source scripts.
INTEGRATOR = dict(method="Radau", rtol=1e-8, atol=1e-10, max_step=0.5)


def sigmoid(logit_coord, const: EngineConstants = CONST):
    """sigma(z) = 1 / (1 + exp(-clip(z, -60, 60)))."""
    z = np.clip(np.asarray(logit_coord, dtype=float), -const.sigmoid_clip, const.sigmoid_clip)
    return 1.0 / (1.0 + np.exp(-z))


def logit_map(natural, const: EngineConstants = CONST):
    """logit(x) = log(x / (1-x)), with x clipped into (1e-9, 1-1e-9)."""
    x = np.clip(np.asarray(natural, dtype=float), const.logit_bound, 1.0 - const.logit_bound)
    return np.log(x / (1.0 - x))


def hill_response(level, const: EngineConstants = CONST):
    """H(x) = g x^n / (k^n + x^n + 1e-12)."""
    x = np.asarray(level, dtype=float)
    num = const.hill_gain * np.power(x, const.hill_power)
    den = np.power(const.hill_half, const.hill_power) + np.power(x, const.hill_power) + const.hill_floor
    return num / den


def slaved_dwelling(mean_facet, const: EngineConstants = CONST):
    """D*(m) = 0.8(1-m) / (0.8(1-m) + 0.25 m), from dD/dt = 0."""
    m = np.asarray(mean_facet, dtype=float)
    fill = const.dwell_fill * (1.0 - m)
    return fill / (fill + const.dwell_drain * m)


def population_std(values):
    """Population standard deviation (ddof=0), as numpy.std default."""
    values = np.asarray(values, dtype=float)
    return np.sqrt(np.mean((values - values.mean()) ** 2))


def natural_rates(
    state,
    const: EngineConstants = CONST,
    dwelling_held=None,
    dwelling_in_facet_terms: bool = True,
):
    """dx/dt in natural coordinates. Does not change the incoming array.

    dwelling_held: if a number, that constant replaces D in the ODEs and
        dD/dt is zero (clamp). The stored state[DWELLING] is left alone.
    dwelling_in_facet_terms: if False, D is removed from coupling and decay
        only (D2 control). D still enters the closure equation.
    """
    x = np.asarray(state, dtype=float).reshape(N_STATE)
    f1, f2, f3, f4, closure, mem_fast, mem_slow, dwell_stored = x

    dwell = dwell_stored if dwelling_held is None else float(dwelling_held)

    facets = np.array([f1, f2, f3, f4], dtype=float)
    mean_f = float(facets.mean())
    spread = float(population_std(facets))
    drive = hill_response(facets, const)

    if dwelling_held is None:
        d_dwell = const.dwell_fill * (1.0 - mean_f) * (1.0 - dwell) - const.dwell_drain * mean_f * dwell
    else:
        d_dwell = 0.0

    d_closure_raw = (
        const.closure_diversity * spread * (1.0 - closure)
        - const.closure_mean_drain * mean_f * closure
        - const.closure_dwell_drain * dwell * closure
        - const.closure_facet4_drain * (1.0 - f4) * closure * (1.0 - dwell)
    )
    d_closure = float(np.clip(d_closure_raw, -const.closure_rate_limit, const.closure_rate_limit))

    dwell_for_facets = dwell if dwelling_in_facet_terms else 0.0
    coupling = const.couple_base + const.couple_openness * (1.0 - closure) + const.couple_dwell * dwell_for_facets
    decay = const.decay_base * (1.0 + const.decay_closure * closure) * (1.0 - const.decay_dwell_cut * dwell_for_facets)

    # Facets 1-3: each is driven by the other three, including facet 4.
    s1, s2, s3, s4 = (float(v) for v in drive)
    d_f1 = coupling * ((s2 + s3 + s4) / 3.0) * (1.0 - f1) - decay * f1
    d_f2 = coupling * ((s1 + s3 + s4) / 3.0) * (1.0 - f2) - decay * f2
    d_f3 = coupling * ((s1 + s2 + s4) / 3.0) * (1.0 - f3) - decay * f3
    # Facet 4 has its own weaker gain and stronger decay; no coupling/decay factors.
    d_f4 = const.facet4_gain * ((s1 + s2 + s3) / 3.0) * (1.0 - f4) - const.facet4_decay * f4

    d_mem_fast = (mean_f - mem_fast) / const.memory_fast_time
    d_mem_slow = (mem_fast - mem_slow) / const.memory_slow_time

    return np.array([d_f1, d_f2, d_f3, d_f4, d_closure, d_mem_fast, d_mem_slow, d_dwell], dtype=float)


def logit_rates(logit_state, const: EngineConstants = CONST, **engine_opts):
    """dz/dt = (dx/dt) / (x(1-x) + 1e-9), using stored dwelling in the denominator."""
    natural = sigmoid(logit_state, const)
    dx = natural_rates(natural, const=const, **engine_opts)
    denom = natural * (1.0 - natural) + const.logit_denom_floor
    return dx / denom


def _rhs_logit(engine_opts, const):
    def rhs(t, z):
        return logit_rates(z, const=const, **engine_opts)

    return rhs


def _rhs_natural_clipped(engine_opts, const):
    lo, hi = const.logit_bound, 1.0 - const.logit_bound

    def rhs(t, x):
        return natural_rates(np.clip(x, lo, hi), const=const, **engine_opts)

    return rhs


def integrate_logit(logit_start, t0, t1, const: EngineConstants = CONST, **engine_opts):
    """Step the engine in logit space (the original method). Returns logit coordinates."""
    z0 = np.asarray(logit_start, dtype=float).reshape(N_STATE)
    sol = solve_ivp(_rhs_logit(engine_opts, const), (t0, t1), z0, **INTEGRATOR)
    if not sol.success:
        raise RuntimeError(f"logit integration failed: {sol.message}")
    return sol.y[:, -1]


def integrate_natural(natural_start, t0, t1, const: EngineConstants = CONST, **engine_opts):
    """Step the engine in natural coordinates, clipping to (1e-9, 1-1e-9).

    Cross-check only: the source scripts do not integrate this way.
    Returns a natural-space state.
    """
    lo, hi = const.logit_bound, 1.0 - const.logit_bound
    x0 = np.clip(np.asarray(natural_start, dtype=float).reshape(N_STATE), lo, hi)
    sol = solve_ivp(_rhs_natural_clipped(engine_opts, const), (t0, t1), x0, **INTEGRATOR)
    if not sol.success:
        raise RuntimeError(f"natural integration failed: {sol.message}")
    return np.clip(sol.y[:, -1], lo, hi)


def settle_logit(natural_start, duration=90.0, const: EngineConstants = CONST, **engine_opts):
    """Integrate duration time units in logit space; return the natural terminal state."""
    z_end = integrate_logit(logit_map(natural_start, const), 0.0, duration, const=const, **engine_opts)
    return sigmoid(z_end, const)


def settle_natural(natural_start, duration=90.0, const: EngineConstants = CONST, **engine_opts):
    """Same interval in natural coordinates; return the clipped natural terminal state."""
    return integrate_natural(natural_start, 0.0, duration, const=const, **engine_opts)
