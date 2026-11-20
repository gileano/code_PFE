"""Compute metrics, statistics, LaTeX tables and the figure from results/runs.

    python analyze.py --out results

Writes into <out>/: raw_runs.csv, summary.csv, stats.csv, table_hv_igd.tex,
table_spacing_time.tex, fronts_median_hv.{pdf,png}.
"""
from __future__ import annotations

import argparse
import glob
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pymoo.indicators.hv import HV  # noqa: E402
from pymoo.indicators.igd import IGD  # noqa: E402
from pymoo.util.nds.non_dominated_sorting import NonDominatedSorting  # noqa: E402

from problems import PROBLEMS, make_problem, norm_bounds, true_front  # noqa: E402

ALGOS = ["QMEA", "QNSGA-II", "NSGA-II", "NSGA-III", "MOEA/D", "SMS-EMOA", "NSGA-II (bin)"]
QIEAS, CLASSICAL, CONTROL = ALGOS[:2], ALGOS[2:6], ALGOS[6:]
# Holm families: "main" = QIEA vs the 4 classical MOEAs (64 tests per indicator,
# unchanged from the original analysis); "control" = QIEA vs the binary-coded
# NSGA-II control (16 tests per indicator), corrected separately.
FAMILY = {**{c: "main" for c in CLASSICAL}, **{c: "control" for c in CONTROL}}
PNAME = {"zdt1": "ZDT1", "zdt2": "ZDT2", "zdt3": "ZDT3", "zdt4": "ZDT4", "zdt6": "ZDT6",
         "dtlz1": "DTLZ1", "dtlz2": "DTLZ2", "knapsack": "KP 250-2"}
HIGHER_BETTER = {"hv": True, "igd": False, "spacing": False, "wall": False}
ALPHA = 0.05


def spacing(Z):
    """Spacing as defined in the survey (Euclidean nearest-neighbour, 1/N)."""
    if len(Z) < 2:
        return np.nan
    D = np.sqrt(((Z[:, None] - Z[None]) ** 2).sum(-1))
    np.fill_diagonal(D, np.inf)
    e = D.min(axis=1)
    return float(np.sqrt(np.mean((e - e.mean()) ** 2)))


def load_runs(out):
    rows, fronts = [], {}
    for f in sorted(glob.glob(os.path.join(out, "runs", "*.npz"))):
        d = np.load(f)
        F = d["F"].astype(float)
        F = F[np.sort(np.unique(np.round(F, 12), axis=0, return_index=True)[1])]
        key = (str(d["problem"]), str(d["algo"]), int(d["seed"]))
        fronts[key] = F
        rows.append(dict(problem=key[0], algo=key[1], seed=key[2], n_eval=int(d["n_eval"]),
                         budget=int(d["budget"]), wall=float(d["wall"]), n_points=len(F),
                         cpu=int(d["cpu"]) if "cpu" in d else -1))
    return pd.DataFrame(rows), fronts


def compute_metrics(df, fronts):
    hv, igd, sp = [], [], []
    cache = {}
    for name in df.problem.unique():
        p = make_problem(name)
        ideal, nadir = norm_bounds(p, name)
        pf = true_front(p, name)
        if pf is None:  # knapsack: union of all final fronts (normalised space)
            U = np.vstack([F for (pn, _, _), F in fronts.items() if pn == name])
            U = (U - ideal) / (nadir - ideal)
            U = np.unique(U[NonDominatedSorting().do(U, only_non_dominated_front=True)], axis=0)
            cache[name] = (ideal, nadir, None, U)
        else:
            cache[name] = (ideal, nadir, pf, None)
    for r in df.itertuples():
        ideal, nadir, pf, U = cache[r.problem]
        F = fronts[(r.problem, r.algo, r.seed)]
        Z = (F - ideal) / (nadir - ideal)
        hv.append(HV(ref_point=np.full(F.shape[1], 1.1))(Z))
        igd.append(IGD(pf)(F) if pf is not None else IGD(U)(Z))
        sp.append(spacing(Z))
    df = df.assign(hv=hv, igd=igd, spacing=sp)
    union_sizes = {k: len(v[3]) for k, v in cache.items() if v[3] is not None}
    return df, union_sizes


def holm(p):
    p = np.asarray(p, float)
    order = np.argsort(p)
    m = len(p)
    adj = np.empty(m)
    running = 0.0
    for i, j in enumerate(order):
        running = max(running, min(1.0, (m - i) * p[j]))
        adj[j] = running
    return adj


def a12(x, y):
    """Vargha-Delaney A12: P(X > Y) + 0.5 P(X = Y)."""
    x, y = np.asarray(x)[:, None], np.asarray(y)[None, :]
    return float(((x > y).sum() + 0.5 * (x == y).sum()) / (x.size * y.size))


def statistics(df):
    rows = []
    for metric in HIGHER_BETTER:
        for prob in df.problem.unique():
            for q in QIEAS:
                for c in CLASSICAL + CONTROL:
                    x = df[(df.problem == prob) & (df.algo == q)][metric].dropna().values
                    y = df[(df.problem == prob) & (df.algo == c)][metric].dropna().values
                    if len(x) < 2 or len(y) < 2:
                        continue
                    if np.all(x == x[0]) and np.all(y == y[0]) and x[0] == y[0]:
                        p = 1.0
                    else:
                        p = mannwhitneyu(x, y, alternative="two-sided").pvalue
                    rows.append(dict(metric=metric, problem=prob, qiea=q, classical=c,
                                     family=FAMILY[c], p=p,
                                     A12_qiea_gt_classical=a12(x, y),
                                     median_qiea=np.median(x), median_classical=np.median(y)))
    st = pd.DataFrame(rows)
    # Holm over all QIEA-vs-classical comparisons of one metric (8 problems x 8 pairs)
    st["p_holm"] = st.groupby(["metric", "family"])["p"].transform(holm)
    st["p_holm_within_problem"] = st.groupby(["metric", "family", "problem"])["p"].transform(holm)

    def verdict(r):
        if r.p_holm >= ALPHA:
            return "="
        q_better = (r.A12_qiea_gt_classical > 0.5) == HIGHER_BETTER[r.metric]
        return "-" if q_better else "+"  # from the classical algorithm's viewpoint

    st["classical_vs_qiea"] = st.apply(verdict, axis=1)
    return st


def summarise(df):
    g = df.groupby(["problem", "algo"])
    agg = {}
    for m in ["hv", "igd", "spacing", "wall", "n_eval", "n_points"]:
        agg[m + "_mean"] = g[m].mean()
        agg[m + "_std"] = g[m].std()
        agg[m + "_median"] = g[m].median()
    s = pd.DataFrame(agg).reset_index()
    s["n_runs"] = g.size().values
    return s


def _sci(v, d):
    if v == 0 or not np.isfinite(v):
        return "0" if v == 0 else "--"
    t = f"{v:.{d}e}"
    mant, exp = t.split("e")
    return f"{mant}e{int(exp)}"


def _fmt(m, s, metric):
    if metric == "wall":
        return f"{m:.1f}", f"{s:.1f}"
    if metric == "hv":
        return f"{m:.4f}", _sci(s, 1)
    return _sci(m, 2), _sci(s, 1)


def latex_panel(summary, st, metric, label):
    sym = {"+": "+", "-": "-", "=": "\\approx"}
    lines = [f"\\multicolumn{{8}}{{@{{}}l}}{{\\textit{{{label}}}}} \\\\"]
    totals = {c: {q: {"+": 0, "-": 0, "=": 0} for q in QIEAS} for c in CLASSICAL + CONTROL}
    for prob in [p for p in PROBLEMS if p in summary.problem.values]:
        sub = summary[summary.problem == prob].set_index("algo")
        means = sub[metric + "_mean"]
        best = means.idxmax() if HIGHER_BETTER[metric] else means.idxmin()
        cells = [PNAME[prob]]
        for a in ALGOS:
            if a not in sub.index:
                cells.append("--")
                continue
            m, s = _fmt(sub.loc[a, metric + "_mean"], sub.loc[a, metric + "_std"], metric)
            txt = f"\\textbf{{{m}}}" if a == best else m
            txt += f"\\,({s})"
            if a in CLASSICAL + CONTROL and metric != "wall":
                marks = []
                for q in QIEAS:
                    r = st[(st.metric == metric) & (st.problem == prob) & (st.qiea == q) & (st.classical == a)]
                    v = r.classical_vs_qiea.iloc[0] if len(r) else "="
                    totals[a][q][v] += 1
                    marks.append(sym[v])
                txt += f"$^{{{'/'.join(marks)}}}$"
            cells.append(txt)
        lines.append(" & ".join(cells) + " \\\\")
    if metric != "wall":
        cells = ["\\textit{+/$\\approx$/$-$}", "", ""]
        for c in CLASSICAL + CONTROL:
            cells.append("; ".join(f"{totals[c][q]['+']}/{totals[c][q]['=']}/{totals[c][q]['-']}" for q in QIEAS))
        lines.append(" & ".join(cells) + " \\\\")
    return lines


def write_table(summary, st, metrics, labels, caption, tlabel, path, n_runs):
    head = " & ".join(["Problem"] + ALGOS) + " \\\\"
    body = []
    for i, (m, l) in enumerate(zip(metrics, labels)):
        if i:
            body.append("\\midrule")
        body += latex_panel(summary, st, m, l)
    tex = [
        "% Auto-generated by qiea_benchmark/analyze.py -- do not edit by hand.",
        "% Requires: booktabs, graphicx (tabular scaled to \\linewidth, ~0.95x at 16 cm).",
        "\\begin{table}[H]",
        "\\centering",
        "\\scriptsize",
        "\\setlength{\\tabcolsep}{2pt}",
        f"\\caption{{{caption}}}",
        f"\\label{{{tlabel}}}",
        "% MDPI: wide tables extend into the left margin (\\extralength), as elsewhere in the paper.",
        "\\begin{adjustwidth}{-\\extralength}{0cm}",
        "\\resizebox{\\linewidth}{!}{%",
        "\\begin{tabular}{@{}lrrrrrrr@{}}",
        "\\toprule",
        head,
        "\\midrule",
        *body,
        "\\bottomrule",
        "\\end{tabular}}",
        "\\end{adjustwidth}",
        "\\end{table}",
    ]
    with open(path, "w") as f:
        f.write("\n".join(tex) + "\n")


SYMBOL_NOTE = ("Each classical MOEA's mean carries two symbols separated by a slash: the outcome of a "
               "two-sided Wilcoxon rank-sum test against QMEA (before the slash) and against QNSGA-II "
               "(after the slash), Holm-corrected over all 64 QIEA-vs-classical comparisons of that "
               "indicator ($\\alpha=0.05$). Symbols: $+$ the classical MOEA is significantly better than "
               "that QIEA, $-$ significantly worse, $\\approx$ no significant difference. For example, "
               "$^{+/+}$ means significantly better than both QIEAs, $^{\\approx/-}$ no significant "
               "difference from QMEA but significantly worse than QNSGA-II, and $^{-/-}$ significantly "
               "worse than both. Bold: best mean in the row. The last row of each panel counts, for each "
               "classical MOEA, the problems on which it is better/equivalent/worse ($+$/$\\approx$/$-$), "
               "first against QMEA, then (after the semicolon) against QNSGA-II. NSGA-II (bin) is a "
               "control: NSGA-II on exactly the QIEAs' bit-string representation (16-bit plain-binary "
               "decoding; two-point crossover, bit-flip mutation $1/L$); its symbols use a separate Holm "
               "family of 16 comparisons per indicator. On KP 250-2 it is identical to NSGA-II by "
               "construction.")


def figure(df, fronts, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
                         "font.family": "serif", "pdf.fonttype": 42})
    colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
    markers = ["o", "s", "^", "v", "D", "x"]
    probs = [p for p in ["zdt1", "knapsack"] if p in df.problem.values]
    fig, axes = plt.subplots(1, len(probs), figsize=(5.0, 2.4), constrained_layout=True)
    axes = np.atleast_1d(axes)
    for ax, prob in zip(axes, probs):
        p = make_problem(prob)
        pf = true_front(p, prob)
        if pf is not None:
            ax.plot(pf[:, 0], pf[:, 1], color="#9a9a9a", lw=1.0, zorder=0, label="True front")
        for a, c, mk in zip(ALGOS, colors, markers):
            sub = df[(df.problem == prob) & (df.algo == a)]
            if sub.empty:
                continue
            med = sub.hv.median()
            seed = int(sub.iloc[(sub.hv - med).abs().argmin()].seed)  # median-HV run
            F = fronts[(prob, a, seed)]
            if prob == "knapsack":
                F = -F / 1000.0
            F = F[np.argsort(F[:, 0])]
            ax.scatter(F[:, 0], F[:, 1], s=9, marker=mk, facecolors="none" if mk not in "x" else c,
                       edgecolors=c if mk != "x" else None, color=c if mk == "x" else None,
                       linewidths=0.8, label=a, zorder=2)
        if prob == "knapsack":
            ax.set_xlabel("Profit, knapsack 1 ($\\times 10^3$)")
            ax.set_ylabel("Profit, knapsack 2 ($\\times 10^3$)")
            ax.set_title("KP 250-2 (maximise)")
        else:
            ax.set_xlabel("$f_1$")
            ax.set_ylabel("$f_2$")
            ax.set_title(f"{PNAME[prob]} (minimise)")
            ax.set_ylim(-0.03, 1.1)  # isolated boundary points above 1.1 are clipped (see README)
        ax.grid(color="#e6e6e6", lw=0.5)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="outside lower center", ncol=4, frameon=False, handletextpad=0.3,
               columnspacing=1.0)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(out, f"fronts_median_hv.{ext}"), dpi=300)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    df, fronts = load_runs(a.out)
    df, union = compute_metrics(df, fronts)
    df = df.sort_values(["problem", "algo", "seed"])
    df.to_csv(os.path.join(a.out, "raw_runs.csv"), index=False)
    summary = summarise(df)
    summary.to_csv(os.path.join(a.out, "summary.csv"), index=False)
    st = statistics(df)
    st.to_csv(os.path.join(a.out, "stats.csv"), index=False)
    n_runs = int(df.groupby(["problem", "algo"]).size().min())
    write_table(summary, st, ["hv", "igd"], ["Hypervolume (higher is better)", "IGD (lower is better)"],
                f"Mean (standard deviation) of hypervolume and IGD over {n_runs} independent runs "
                "at equal function-evaluation budgets (25{,}000 for bi-objective problems, 40{,}000 "
                "for DTLZ1/DTLZ2). " + SYMBOL_NOTE, "tab:qiea-benchmark-hv-igd",
                os.path.join(a.out, "table_hv_igd.tex"), n_runs)
    write_table(summary, st, ["spacing", "wall"],
                ["Spacing (lower is better)", "Wall-clock time per run in seconds (lower is better)"],
                f"Mean (standard deviation) of Spacing and wall-clock time over {n_runs} runs. "
                "Spacing symbols as in Table~\\ref{tab:qiea-benchmark-hv-igd}; no tests are shown "
                "for time.", "tab:qiea-benchmark-spacing-time",
                os.path.join(a.out, "table_spacing_time.tex"), n_runs)
    figure(df, fronts, a.out)
    print("knapsack union front size:", union)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_rows", 200)
    print(summary.pivot(index="problem", columns="algo", values="hv_mean").round(4))
    print(summary.pivot(index="problem", columns="algo", values="igd_mean").round(5))
    print(summary.pivot(index="problem", columns="algo", values="spacing_mean").round(4))
    print(summary.pivot(index="problem", columns="algo", values="wall_mean").round(1))
    print(summary.pivot(index="problem", columns="algo", values="n_eval_mean").round(0))
    print(st.groupby(["metric", "qiea", "classical_vs_qiea"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
