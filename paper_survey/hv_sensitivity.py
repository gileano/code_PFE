"""Reference-point sensitivity analysis for the case study's hypervolume comparison.

Answers reviewer 1, point 6: is the NSGA-II / NSGA-III / SMS-EMOA ranking on the 225-run
baseline driven by the choice of HV reference point and normalization?

For every (circuit, n_qubits, seed, block) of the baseline, the three algorithms' final
Pareto fronts (metrics.json "front_raw", natural units: fidelity, depth, gate cost) are
scored under several indicator strategies:

  adaptive        HV stored in metrics.json: each run normalized by its OWN final population
                  min/max, reference point = own front max + 0.1 (the pipeline's default).
  shared_r{r}     pooled min/max of the three algorithms' fronts for that block, fixed
                  reference point (r, r, r), r in {1.01, 1.1 (= paper), 1.5, 2.0}.
  ideal0_r1.1     like shared_r1.1 but the ideal point is fixed at the natural bound 0
                  (infidelity, depth and cost are all >= 0) instead of the pooled minimum.
  raw_nadir       no normalization, reference point = pooled nadir in natural units x 1.1
                  (shows what happens when depth's scale dominates).
  igd_plus        IGD+ (lower is better) against the pooled nondominated front, shared
                  normalization -- a reference-point-free check.

Per run (circuit, n, seed) the per-block values are averaged, the three algorithms are
ranked, and the script reports mean rank and win share per strategy, plus agreement of
every strategy's per-run winner and per-cell ranking with the paper's shared_r1.1.

Usage (from the repo root):
    python paper_survey/hv_sensitivity.py [--runs-dir paper_survey/data/baseline_225/runs]
Writes paper_survey/data/hv_sensitivity_{detail,summary,agreement}.csv and a LaTeX table
fragment paper_survey/figures/hv_sensitivity_table.tex.
"""
from __future__ import annotations

import argparse
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from pymoo.indicators.hv import HV
from pymoo.indicators.igd_plus import IGDPlus
from scipy.stats import kendalltau

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
import run_sweep as _run_sweep  # noqa: E402  (run ids and per-family fidelity settings)

ALGOS = ["nsga2", "nsga3", "smsemoa"]
CIRCUITS = ["weak_random", "qaoa_maxcut", "w_state", "qft", "hw_efficient_ansatz"]
SEEDS = range(5)
SHARED_REFS = [1.01, 1.1, 1.5, 2.0]
HIGHER_IS_BETTER = {"igd_plus": False}


def _run_id(circuit, n, algo, seed):
    fs = _run_sweep.CIRCUIT_FIDELITY_SETTINGS.get(circuit, {}) if n > 13 else {}
    return _run_sweep.run_id_for({
        "circuit": circuit, "n_qubits": n, "injection_method": "stochastic",
        "block_algorithm": algo, "mutation_scheme": "point", "hybrid_las": False,
        "generations": 100, "pop_size": 100, "seed": seed,
        "fidelity_exact_threshold": None, "injection_fidelity_exact_threshold": None,
        "fidelity_approximate_backend": fs.get("fidelity_approximate_backend"),
        "fidelity_echo_samples": fs.get("fidelity_echo_samples"),
        "fidelity_echo_shots": fs.get("fidelity_echo_shots"),
    })


def _norm(c, lo, hi):
    d = hi - lo
    d = np.where(np.abs(d) < 1e-12, 1.0, d)
    return (c - lo) / d


def _nondominated(P):
    keep = np.ones(len(P), bool)
    for i in range(len(P)):
        if keep[i]:
            dom = np.all(P[i] <= P, axis=1) & np.any(P[i] < P, axis=1)
            keep &= ~dom
    return P[keep]


def block_scores(costs: dict, stored_hv: dict) -> dict:
    """costs: algo -> (k,3) minimization-convention front. Returns strategy -> algo -> value."""
    pooled = np.vstack(list(costs.values()))
    lo, hi = pooled.min(0), pooled.max(0)
    out = {"adaptive": dict(stored_hv)}
    for r in SHARED_REFS:
        hv = HV(ref_point=np.full(3, r))
        out[f"shared_r{r}"] = {a: hv(_norm(c, lo, hi)) for a, c in costs.items()}
    hv = HV(ref_point=np.full(3, 1.1))
    out["ideal0_r1.1"] = {a: hv(_norm(c, np.zeros(3), hi)) for a, c in costs.items()}
    hv = HV(ref_point=hi * 1.1 + 1e-9)
    out["raw_nadir"] = {a: hv(c) for a, c in costs.items()}
    ref_front = _nondominated(_norm(pooled, lo, hi))
    igdp = IGDPlus(ref_front)
    out["igd_plus"] = {a: igdp(_norm(c, lo, hi)) for a, c in costs.items()}
    return out


def collect(runs_dir: Path) -> pd.DataFrame:
    rows, skipped = [], 0
    for circuit in CIRCUITS:
        for n in _run_sweep.CIRCUIT_QUBIT_SIZES[circuit]:
            for seed in SEEDS:
                blocks = {}
                for a in ALGOS:
                    p = runs_dir / _run_id(circuit, n, a, seed) / "metrics.json"
                    if p.exists():
                        blocks[a] = json.loads(p.read_text()).get("moo_metrics_per_block", [])
                if len(blocks) != 3 or len({len(b) for b in blocks.values()}) != 1:
                    skipped += 1
                    continue
                for b in range(len(blocks["nsga2"])):
                    costs, stored = {}, {}
                    for a in ALGOS:
                        f = np.array(blocks[a][b]["front_raw"], float)
                        f[:, 0] = 1.0 - f[:, 0]
                        costs[a] = f
                        stored[a] = blocks[a][b].get("HV", np.nan)
                    for strat, vals in block_scores(costs, stored).items():
                        for a, v in vals.items():
                            rows.append(dict(circuit=circuit, n_qubits=n, seed=seed, block=b,
                                             algo=a, strategy=strat, value=v))
    if skipped:
        print(f"skipped {skipped} (circuit, n, seed) groups (missing runs or block mismatch)")
    return pd.DataFrame(rows)


def summarize(detail: pd.DataFrame):
    per_run = (detail.groupby(["strategy", "circuit", "n_qubits", "seed", "algo"])["value"]
               .mean().reset_index())
    per_run["rank"] = per_run.groupby(["strategy", "circuit", "n_qubits", "seed"])["value"].rank(
        ascending=False, method="min")
    lower = per_run["strategy"].map(lambda s: not HIGHER_IS_BETTER.get(s, True))
    per_run.loc[lower, "rank"] = per_run[lower].groupby(
        ["strategy", "circuit", "n_qubits", "seed"])["value"].rank(ascending=True, method="min")
    n_runs = per_run.groupby("strategy")[["circuit", "n_qubits", "seed"]].apply(
        lambda d: len(d.drop_duplicates()))
    summary = per_run.groupby(["strategy", "algo"]).agg(
        mean_value=("value", "mean"), mean_rank=("rank", "mean"),
        wins=("rank", lambda r: int((r == 1).sum()))).reset_index()
    summary["n_runs"] = summary["strategy"].map(n_runs)
    summary["win_share"] = summary["wins"] / summary["n_runs"]

    # agreement with the paper's strategy
    base = "shared_r1.1"
    keys = ["circuit", "n_qubits", "seed"]
    winners = (per_run[per_run["rank"] == 1].sort_values("algo")
               .groupby(["strategy"] + keys)["algo"].first().unstack("strategy"))
    cell = (per_run.groupby(["strategy", "circuit", "n_qubits", "algo"])["value"].mean()
            .unstack("strategy"))
    agree = []
    for s in winners.columns:
        sign = 1 if HIGHER_IS_BETTER.get(s, True) else -1
        taus = []
        for _, g in cell.groupby(level=["circuit", "n_qubits"]):
            t, _ = kendalltau(g[base].values, sign * g[s].values)
            taus.append(t)
        agree.append(dict(strategy=s,
                          same_run_winner=float((winners[s] == winners[base]).mean()),
                          mean_cell_kendall_tau=float(np.nanmean(taus)),
                          cells_identical_ranking=int(np.sum(np.isclose(taus, 1.0)))))
    return per_run, summary, pd.DataFrame(agree)


def latex_table(summary: pd.DataFrame, agree: pd.DataFrame) -> str:
    order = ["adaptive"] + [f"shared_r{r}" for r in SHARED_REFS] + ["ideal0_r1.1", "raw_nadir", "igd_plus"]
    label = {"adaptive": "Adaptive (per run)",
             **{f"shared_r{r}": f"Shared min--max, $r={r}$" + (" (paper)" if r == 1.1 else "")
                for r in SHARED_REFS},
             "ideal0_r1.1": "Shared, ideal fixed at 0, $r=1.1$",
             "raw_nadir": "Unnormalized, $r=1.1\\times$nadir",
             "igd_plus": "IGD$^+$ vs.\\ pooled front"}
    lines = [r"\begin{tabular}{lccccc}", r"\toprule",
             r"Strategy & \multicolumn{3}{c}{Mean rank (wins)} & Same winner & Mean $\tau$ \\",
             r" & NSGA-II & NSGA-III & SMS-EMOA & as paper & vs.\ paper \\", r"\midrule"]
    for s in order:
        sub = summary[summary.strategy == s].set_index("algo")
        a = agree.set_index("strategy").loc[s]
        cells = [f"{sub.loc[x, 'mean_rank']:.2f} ({int(sub.loc[x, 'wins'])})" for x in ALGOS]
        lines.append(f"{label[s]} & " + " & ".join(cells)
                     + f" & {a.same_run_winner:.0%} & {a.mean_cell_kendall_tau:.2f} \\\\".replace("%", "\\%"))
    lines += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", type=Path, default=REPO / "paper_survey/data/baseline_225/runs")
    args = ap.parse_args(argv)
    detail = collect(args.runs_dir)
    per_run, summary, agree = summarize(detail)
    out = REPO / "paper_survey/data"
    per_run.to_csv(out / "hv_sensitivity_detail.csv", index=False)
    summary.to_csv(out / "hv_sensitivity_summary.csv", index=False)
    agree.to_csv(out / "hv_sensitivity_agreement.csv", index=False)
    (REPO / "paper_survey/figures/hv_sensitivity_table.tex").write_text(latex_table(summary, agree))
    pd.set_option("display.width", 160)
    print(summary.to_string(index=False))
    print(agree.to_string(index=False))


if __name__ == "__main__":
    main()
