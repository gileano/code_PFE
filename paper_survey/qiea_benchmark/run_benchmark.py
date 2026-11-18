"""Run all (algorithm, problem, seed) jobs in parallel; one .npz per run.

Usage:
    python run_benchmark.py --seeds 30 --out results
    python run_benchmark.py --seeds 2 --budget-scale 0.2 --out smoke   # smoke test

Each run stores its final non-dominated objective vectors, the number of
function evaluations actually spent, and the algorithm wall-clock time
(evaluation included, metric computation excluded).  Runs whose .npz already
exists are skipped, so the script is resumable.  Metrics are computed
afterwards by analyze.py.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one core per run

import argparse
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pymoo.algorithms.moo.moead import MOEAD  # noqa: E402
from pymoo.algorithms.moo.nsga2 import NSGA2  # noqa: E402
from pymoo.algorithms.moo.nsga3 import NSGA3  # noqa: E402
from pymoo.algorithms.moo.sms import SMSEMOA  # noqa: E402
from pymoo.operators.crossover.pntx import TwoPointCrossover  # noqa: E402
from pymoo.operators.mutation.bitflip import BitflipMutation  # noqa: E402
from pymoo.operators.sampling.rnd import BinaryRandomSampling  # noqa: E402
from pymoo.optimize import minimize  # noqa: E402
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting  # noqa: E402

from problems import BUDGET, PROBLEMS, BinaryDecoded, KnapsackRepair, is_binary, make_problem, n_bits, ref_dirs_for  # noqa: E402
from qiea import qmea, qnsga2  # noqa: E402

ALGOS = ["QMEA", "QNSGA-II", "NSGA-II", "NSGA-III", "MOEA/D", "SMS-EMOA", "NSGA-II (bin)"]
# Expected relative cost, used only to schedule the slowest jobs first.
_COST = {"SMS-EMOA": 6, "MOEA/D": 5, "QMEA": 3, "NSGA-III": 2, "QNSGA-II": 2, "NSGA-II": 1,
         "NSGA-II (bin)": 1}


def pop_size_for(algo, n_obj):
    if n_obj == 2:
        return 100
    return 91 if algo == "MOEA/D" else 92  # 91 Das-Dennis directions (p=12)


def binary_ops(n_var):
    return dict(sampling=BinaryRandomSampling(), crossover=TwoPointCrossover(),
                mutation=BitflipMutation(prob=1.0, prob_var=1.0 / n_var),
                repair=KnapsackRepair(), eliminate_duplicates=True)


def build_classical(algo, problem, name):
    m = problem.n_obj
    rd = ref_dirs_for(m)
    N = pop_size_for(algo, m)
    ops = binary_ops(problem.n_var) if is_binary(name) else {}
    if algo == "NSGA-II (bin)":
        # control: same bit-string representation as the QIEAs, classical
        # binary operators (two-point crossover, bit-flip 1/L, duplicate
        # elimination); knapsack gets the same repair as everyone else
        ops = binary_ops(n_bits(problem, name) if not is_binary(name) else problem.n_var)
        if not is_binary(name):
            ops.pop("repair")
        return NSGA2(pop_size=N, **ops)
    if algo == "NSGA-II":
        return NSGA2(pop_size=N, **ops)
    if algo == "NSGA-III":
        return NSGA3(ref_dirs=rd, pop_size=N, **ops)
    if algo == "MOEA/D":
        ops.pop("eliminate_duplicates", None)
        return MOEAD(ref_dirs=rd, n_neighbors=20, prob_neighbor_mating=0.9, **ops)
    if algo == "SMS-EMOA":
        # steady-state (mu+1) as in Beume et al. (2007)
        return SMSEMOA(pop_size=N, n_offsprings=1, **ops)
    raise ValueError(algo)


_CPU_QUEUE = None


def _init_worker(q):
    # pin each worker to its own core (cleaner wall-clock comparison)
    cpu = q.get()
    if cpu >= 0:
        os.sched_setaffinity(0, {cpu})
    global _MY_CPU
    _MY_CPU = cpu


_MY_CPU = -1


def run_one(job):
    algo, name, seed, budget, out = job
    path = os.path.join(out, "runs", f"{name}__{algo.replace('/', '').replace(' (bin)', '-bin')}__s{seed:02d}.npz")
    if os.path.exists(path):
        return path, None
    np.random.seed(seed)
    problem = make_problem(name)
    t0 = time.perf_counter()
    if algo == "QMEA":
        F, n_eval = qmea(problem, name, pop_size_for(algo, problem.n_obj), budget, seed)
    elif algo == "QNSGA-II":
        F, n_eval = qnsga2(problem, name, pop_size_for(algo, problem.n_obj), budget, seed)
    else:
        target = BinaryDecoded(problem, name) if algo == "NSGA-II (bin)" and not is_binary(name) else problem
        res = minimize(target, build_classical(algo, problem, name), ("n_eval", budget),
                       seed=seed, verbose=False)
        n_eval = res.algorithm.evaluator.n_eval
        F = res.algorithm.pop.get("F")
        F = F[NonDominatedSorting().do(F, only_non_dominated_front=True)]
    wall = time.perf_counter() - t0
    np.savez_compressed(path + ".tmp.npz", F=F, n_eval=n_eval, wall=wall,
                        algo=algo, problem=name, seed=seed, budget=budget, cpu=_MY_CPU)
    os.replace(path + ".tmp.npz", path)
    return path, wall


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    # default: one worker per physical performance core of an i7-12700H
    # (logical CPUs 0,2,...,10; hyper-thread siblings and E-cores left idle)
    ap.add_argument("--cpus", type=int, nargs="*", default=[0, 2, 4, 6, 8, 10])
    ap.add_argument("--budget-scale", type=float, default=1.0)
    ap.add_argument("--problems", nargs="*", default=PROBLEMS)
    ap.add_argument("--algos", nargs="*", default=ALGOS)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "runs"), exist_ok=True)
    jobs = [(al, p, s, int(round(BUDGET[p] * a.budget_scale)), a.out)
            for p in a.problems for al in a.algos for s in range(a.seeds)]
    jobs.sort(key=lambda j: -_COST[j[0]] * j[3])
    t0 = time.time()
    from multiprocessing import Manager
    q = Manager().Queue()
    for c in a.cpus:
        q.put(c)
    with Pool(len(a.cpus), initializer=_init_worker, initargs=(q,)) as pool:
        for i, (path, wall) in enumerate(pool.imap_unordered(run_one, jobs), 1):
            tag = "skip" if wall is None else f"{wall:7.1f}s"
            print(f"[{i:4d}/{len(jobs)}] {time.time() - t0:7.0f}s  {tag}  {os.path.basename(path)}",
                  flush=True)
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
