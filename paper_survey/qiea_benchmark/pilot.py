"""Pilot calibration of the two QIEAs' free parameters (Q-bit population size
n_q and H_epsilon floor eps) on seeds 1000-1002, which are disjoint from the
main experiment's seeds 0..29.  Delta theta = 0.01*pi is NOT tuned (fixed to
Han & Kim's value).  One configuration is then used for every problem.

    python pilot.py            -> results_pilot/pilot.csv
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
import itertools
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pymoo.indicators.hv import HV  # noqa: E402
from pymoo.indicators.igd import IGD  # noqa: E402

from problems import BUDGET, make_problem, n_bits, norm_bounds, true_front  # noqa: E402
from qiea import qmea, qnsga2  # noqa: E402

PROBS = ["zdt1", "zdt4", "dtlz2", "knapsack"]
NQ = [10, 20, 50, 100]
EPS = ["1/L", 0.01]
SEEDS = [1000, 1001, 1002]


def job(args):
    algo, name, nq, eps, seed = args
    p = make_problem(name)
    e = 1.0 / n_bits(p, name) if eps == "1/L" else eps
    N = 100 if p.n_obj == 2 else 92
    f = qmea if algo == "QMEA" else qnsga2
    F, _ = f(p, name, N, BUDGET[name], seed, n_q=nq, eps=e)
    ideal, nadir = norm_bounds(p, name)
    Z = (F - ideal) / (nadir - ideal)
    hv = HV(ref_point=np.full(p.n_obj, 1.1))(Z)
    pf = true_front(p, name)
    igd = IGD(pf)(F) if pf is not None else np.nan
    return dict(algo=algo, problem=name, n_q=nq, eps=str(eps), seed=seed, hv=hv, igd=igd)


if __name__ == "__main__":
    jobs = list(itertools.product(["QMEA", "QNSGA-II"], PROBS, NQ, EPS, SEEDS))
    with Pool(18) as pool:
        rows = pool.map(job, jobs)
    os.makedirs("results_pilot", exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv("results_pilot/pilot.csv", index=False)
    pd.set_option("display.width", 200)
    print(df.groupby(["algo", "problem", "n_q", "eps"])[["hv", "igd"]].mean().unstack(["n_q"]).round(4))
