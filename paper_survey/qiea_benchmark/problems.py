"""Benchmark problems, reference fronts and fixed normalisation bounds.

All problems are exposed as pymoo ``Problem`` objects (minimisation).  The
QIEAs evaluate them through ``decode()`` (binary string -> decision vector)
followed by ``problem.evaluate``; the classical MOEAs call the same objects
directly through pymoo.
"""
from __future__ import annotations

import numpy as np
from pymoo.core.problem import Problem
from pymoo.core.repair import Repair
from pymoo.problems import get_problem
from pymoo.util.ref_dirs import get_reference_directions

BITS_PER_VAR = 16  # Olvera et al. (2023): 16 Q-bits per continuous variable

# --------------------------------------------------------------------------
# Bi-objective 0/1 knapsack (Zitzler & Thiele 1999)
# --------------------------------------------------------------------------
KNAPSACK_INSTANCE_SEED = 1999  # fixed: the instance is identical in every run


class MOKnapsack(Problem):
    """m-knapsack, n-item 0/1 problem of Zitzler & Thiele (1999).

    Profits and weights are uniform random integers in [10, 100]; each
    capacity is half the total weight of its knapsack.  Objectives are the
    negated profits (pymoo minimises).  Infeasible strings are repaired with
    Zitzler & Thiele's greedy rule: remove selected items in increasing order
    of max_i p_ij / w_ij until every capacity constraint holds.  The repair is
    applied inside ``_evaluate`` as well (idempotent), so every evaluated
    solution is feasible regardless of the algorithm.
    """

    def __init__(self, n_items=250, n_knap=2, seed=KNAPSACK_INSTANCE_SEED):
        rng = np.random.default_rng(seed)
        self.P = rng.integers(10, 101, size=(n_knap, n_items)).astype(float)
        self.W = rng.integers(10, 101, size=(n_knap, n_items)).astype(float)
        self.C = 0.5 * self.W.sum(axis=1)
        q = (self.P / self.W).max(axis=0)
        self.removal_order = np.argsort(q, kind="stable")  # least efficient first
        super().__init__(n_var=n_items, n_obj=n_knap, xl=0, xu=1, vtype=bool)
        # LP-relaxation (fractional knapsack) upper bound on each profit:
        self.ub = np.array([self._lp_bound(i) for i in range(n_knap)])

    def _lp_bound(self, i):
        order = np.argsort(-self.P[i] / self.W[i])
        cap, val = self.C[i], 0.0
        for j in order:
            if self.W[i, j] <= cap:
                cap -= self.W[i, j]
                val += self.P[i, j]
            else:
                val += self.P[i, j] * cap / self.W[i, j]
                break
        return val

    def repair(self, X):
        X = np.asarray(X, dtype=bool).copy()
        load = X.astype(float) @ self.W.T  # (n, m)
        bad = np.where((load > self.C).any(axis=1))[0]
        for r in bad:
            sel = self.removal_order[X[r, self.removal_order]]
            excess = load[r] - self.C  # amount to remove per knapsack
            cum = np.cumsum(self.W[:, sel], axis=1)  # (m, k)
            ok = (cum >= excess[:, None]).all(axis=0)
            k = int(np.argmax(ok))  # first prefix whose removal suffices
            X[r, sel[: k + 1]] = False
        return X

    def _evaluate(self, X, out, *args, **kwargs):
        X = self.repair(X)
        out["F"] = -(X.astype(float) @ self.P.T)


class KnapsackRepair(Repair):
    def _do(self, problem, X, **kwargs):
        return problem.repair(X)


# --------------------------------------------------------------------------
# Problem registry
# --------------------------------------------------------------------------
PROBLEMS = ["zdt1", "zdt2", "zdt3", "zdt4", "zdt6", "dtlz1", "dtlz2", "knapsack"]
BUDGET = {"zdt1": 25000, "zdt2": 25000, "zdt3": 25000, "zdt4": 25000,
          "zdt6": 25000, "dtlz1": 40000, "dtlz2": 40000, "knapsack": 25000}


def make_problem(name):
    if name == "knapsack":
        return MOKnapsack()
    if name.startswith("dtlz"):
        return get_problem(name, n_obj=3)  # pymoo default n_var (7 / 12)
    return get_problem(name)  # pymoo default n_var (30 / 10)


def is_binary(name):
    return name == "knapsack"


def n_bits(problem, name):
    return problem.n_var if is_binary(name) else problem.n_var * BITS_PER_VAR


def decode(B, problem, name):
    """Observed bit matrix (n, L) -> decision matrix accepted by ``problem``.

    Continuous problems: plain (non-Gray) unsigned binary, most significant
    bit first, 16 bits per variable, mapped linearly onto [xl, xu].
    """
    if is_binary(name):
        return B
    n, nv = B.shape[0], problem.n_var
    bits = B.reshape(n, nv, BITS_PER_VAR).astype(np.uint32)
    weights = (1 << np.arange(BITS_PER_VAR - 1, -1, -1)).astype(np.uint32)
    ints = (bits * weights).sum(axis=2)
    frac = ints / float(2 ** BITS_PER_VAR - 1)
    return problem.xl + frac * (problem.xu - problem.xl)


def ref_dirs_for(n_obj):
    """Das-Dennis reference directions: 100 (m=2, p=99), 91 (m=3, p=12)."""
    return get_reference_directions("das-dennis", n_obj, n_partitions=99 if n_obj == 2 else 12)


def true_front(problem, name):
    """Reference front for IGD on ZDT/DTLZ (None for knapsack: union front)."""
    if name == "knapsack":
        return None
    if name.startswith("dtlz"):
        rd = get_reference_directions("das-dennis", 3, n_partitions=40)  # 861 points
        return problem.pareto_front(rd)
    if name == "zdt3":
        return problem.pareto_front(n_points=1000)
    return problem.pareto_front(n_pareto_points=1000)


def norm_bounds(problem, name):
    """FIXED per-problem (ideal, nadir) used for HV and Spacing.

    ZDT/DTLZ: ideal/nadir of the true Pareto front.
    Knapsack: objective -profit_i is mapped to 1 - profit_i / UB_i, where UB_i
    is the LP-relaxation bound of knapsack i, i.e. ideal = -UB, nadir = 0
    (zero profit).  HV reference point = 1.1 on every normalised axis.
    """
    if name == "knapsack":
        return -problem.ub, np.zeros(problem.n_obj)
    pf = true_front(problem, name)
    return pf.min(axis=0), pf.max(axis=0)


class BinaryDecoded(Problem):
    """Bit-string view of a continuous problem with exactly the QIEAs'
    decoding (16-bit plain binary per variable).  Used by the binary-coded
    NSGA-II control; for the knapsack the problem is already binary."""

    def __init__(self, inner, name):
        self.inner, self.name = inner, name
        super().__init__(n_var=n_bits(inner, name), n_obj=inner.n_obj, xl=0, xu=1, vtype=bool)

    def _evaluate(self, X, out, *args, **kwargs):
        out["F"] = self.inner.evaluate(decode(np.asarray(X, bool), self.inner, self.name),
                                       return_values_of=["F"])
