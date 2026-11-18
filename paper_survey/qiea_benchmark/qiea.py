"""Two representative multi-objective QIEAs (standalone loops, numpy).

Shared Q-bit machinery
----------------------
* Representation: angle form.  Q-bit j of individual i is
  (alpha, beta) = (cos theta_ij, sin theta_ij), theta in [0, pi/2], so
  P(observe 1) = sin^2(theta).  Initialisation theta = pi/4 (Han & Kim 2002).
* Observation: bit = 1 iff U(0,1) < sin^2(theta).
* Rotation gate (Eq. qgate of the survey) with the Han & Kim (2002) knapsack
  lookup table: Delta theta = +/-0.01*pi only in the rows (x_j=0, b_j=1,
  f(x) >= f(b) false) and (x_j=1, b_j=0, false), 0 everywhere else.  In the
  first quadrant the sign column s(alpha*beta) reduces to "rotate towards b_j".
  Multi-objective reading of "f(x) >= f(b)": x weakly Pareto-dominates b
  (our choice).
* H_epsilon gate (Han & Kim 2004): after rotation, |alpha|^2 and |beta|^2 are
  clipped to [eps, 1-eps], i.e. theta in [asin(sqrt eps), acos(sqrt eps)].
  eps = 1/L (L = number of Q-bits) is our choice (pilot.py).
* Q-bit population size n_q = 10 (Han & Kim's usual QEA size; confirmed by
  pilot.py), decoupled from the archive / parent-population size N = 100 (92
  for 3 objectives) that bounds the returned front, as for the classical MOEAs.
* No classical crossover or mutation: observation is the only variation step.

Evaluation counting is exact: every observed (and, for the knapsack,
repaired) solution costs one evaluation; the loop stops at the first
generation boundary at which the budget is reached, as pymoo's n_eval
termination does for the classical algorithms.
"""
from __future__ import annotations

import numpy as np
from pymoo.operators.survival.rank_and_crowding.metrics import calc_crowding_distance
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting

from problems import decode, is_binary, n_bits

NDS = NonDominatedSorting()
DELTA_THETA = 0.01 * np.pi


class QbitPopulation:
    def __init__(self, n, L, rng, eps=None):
        self.rng = rng
        self.theta = np.full((n, L), np.pi / 4)
        self.eps = 1.0 / L if eps is None else eps
        self.tmin = np.arcsin(np.sqrt(self.eps))
        self.tmax = np.pi / 2 - self.tmin

    def observe(self):
        return self.rng.random(self.theta.shape) < np.sin(self.theta) ** 2

    def rotate(self, X, FX, B, FB):
        """Rotate every individual i towards reference B[i] (lookup table)."""
        x_wdom_b = np.all(FX <= FB, axis=1)  # f(x) >= f(b) in the MO sense
        diff = (X != B) & ~x_wdom_b[:, None]
        direction = np.where(B, 1.0, -1.0)
        self.theta += DELTA_THETA * diff * direction
        np.clip(self.theta, self.tmin, self.tmax, out=self.theta)  # H_eps


class _Evaluator:
    def __init__(self, problem, name):
        self.problem, self.name, self.n_eval = problem, name, 0

    def __call__(self, Bits):
        if is_binary(self.name):
            Bits = self.problem.repair(Bits)  # Lamarckian, as for the MOEAs
        F = self.problem.evaluate(decode(Bits, self.problem, self.name), return_values_of=["F"])
        self.n_eval += len(Bits)
        return Bits, F


def _unique_rows(F):
    _, idx = np.unique(np.round(F, 12), axis=0, return_index=True)
    return np.sort(idx)


def _nn_truncate(F, k):
    """Reduce F to k points: protect per-objective extremes, then repeatedly
    delete the point closest to its nearest neighbour (normalised space)."""
    n = len(F)
    if n <= k:
        return np.arange(n)
    lo, hi = F.min(axis=0), F.max(axis=0)
    Z = (F - lo) / np.where(hi > lo, hi - lo, 1.0)
    D = np.sqrt(((Z[:, None, :] - Z[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    alive = np.ones(n, bool)
    protected = np.zeros(n, bool)
    protected[F.argmin(axis=0)] = True
    for _ in range(n - k):
        nn = D.min(axis=1)
        nn[~alive | protected] = np.inf
        j = int(np.argmin(nn))
        alive[j] = False
        D[j, :] = np.inf
        D[:, j] = np.inf
    return np.where(alive)[0]


def qmea(problem, name, pop_size, budget, seed, n_q=10, eps=None):
    """QMEA-style (Kim et al. 2006; MQEA line, Kim et al. 2009).

    Q-bit population Q(t) of size n_q, observed into P(t) each generation.
    External archive A = non-dominated members of A u P(t), duplicates (in
    objective space) removed, bounded to N by nearest-neighbour truncation
    (bound and truncation rule are our choice).  Each Q-bit individual is
    rotated towards a reference solution drawn uniformly at random from A
    (``global random migration``).  Output: the archive.
    """
    rng = np.random.default_rng(seed)
    L = n_bits(problem, name)
    Q = QbitPopulation(n_q, L, rng, eps)
    ev = _Evaluator(problem, name)
    AX = np.zeros((0, L), bool)
    AF = np.zeros((0, problem.n_obj))
    while ev.n_eval < budget:
        X, F = ev(Q.observe())
        UX, UF = np.vstack([AX, X]), np.vstack([AF, F])
        keep = _unique_rows(UF)
        UX, UF = UX[keep], UF[keep]
        nd = NDS.do(UF, only_non_dominated_front=True)
        UX, UF = UX[nd], UF[nd]
        keep = _nn_truncate(UF, pop_size)
        AX, AF = UX[keep], UF[keep]
        ref = rng.integers(0, len(AX), size=n_q)
        Q.rotate(X, F, AX[ref], AF[ref])
    return AF, ev.n_eval


def _rank_crowding(F):
    fronts = NDS.do(F)
    rank = np.empty(len(F), int)
    crowd = np.empty(len(F))
    for r, fr in enumerate(fronts):
        rank[fr] = r
        crowd[fr] = calc_crowding_distance(F[fr])
    return rank, crowd


def _nsga2_survival(F, n):
    fronts = NDS.do(F, n_stop_if_ranked=n)
    out = []
    for fr in fronts:
        if len(out) + len(fr) <= n:
            out.extend(fr)
        else:
            cd = calc_crowding_distance(F[fr])
            out.extend(fr[np.argsort(-cd, kind="stable")[: n - len(out)]])
            break
    return np.array(out)


def qnsga2(problem, name, pop_size, budget, seed, n_q=10, eps=None):
    """QNSGA-II-style (Guzel et al. 2022; NSGA-II hybrids, Olvera et al. 2023).

    Binary parent population P (N, initialised by observing the fresh Q-bits).
    Each generation the n_q Q-bit individuals are observed into n_q offspring (the only variation operator); R = P u O,
    exact duplicates (genotype) moved to the back, NSGA-II fast non-dominated
    sorting + crowding-distance truncation back to N.  Rotation reference
    (unspecified in the sources; our choice): for each Q-bit individual, the
    winner of an NSGA-II crowded binary tournament (rank, then crowding
    distance) on the surviving population.  Output: rank-0 set of the final P.
    """
    rng = np.random.default_rng(seed)
    L = n_bits(problem, name)
    Q = QbitPopulation(n_q, L, rng, eps)
    ev = _Evaluator(problem, name)
    # initial parent population: pop_size observations of the fresh Q-bits
    PX, PF = ev(np.vstack([Q.observe() for _ in range(-(-pop_size // n_q))])[:pop_size])
    rank, crowd = _rank_crowding(PF)
    while ev.n_eval < budget:
        X, F = ev(Q.observe())
        RX, RF = np.vstack([PX, X]), np.vstack([PF, F])
        _, first = np.unique(RX, axis=0, return_index=True)
        dup = np.ones(len(RX), bool)
        dup[first] = False
        order = np.concatenate([np.sort(first), np.where(dup)[0]])
        uniq = order[: len(first)]
        if len(uniq) >= pop_size:
            surv = uniq[_nsga2_survival(RF[uniq], pop_size)]
        else:  # not enough distinct genotypes: keep all distinct + pad
            surv = order[:pop_size]
        PX, PF = RX[surv], RF[surv]
        rank, crowd = _rank_crowding(PF)
        a = rng.integers(0, pop_size, size=n_q)
        b = rng.integers(0, pop_size, size=n_q)
        a_wins = (rank[a] < rank[b]) | ((rank[a] == rank[b]) & (crowd[a] >= crowd[b]))
        elite = np.where(a_wins, a, b)
        Q.rotate(X, F, PX[elite], PF[elite])
    nd = NDS.do(PF, only_non_dominated_front=True)
    return PF[nd], ev.n_eval
