#!/usr/bin/env bash
# Reproduce the whole benchmark (pilot, 6 algorithms + NSGA-II (bin) control,
# analysis) with one command (~40 min on an i7-12700H):
#   ./run_all.sh            -> pilot (results_pilot/), main run + analysis (results/)
#   SEEDS=2 SCALE=0.2 OUT=smoke ./run_all.sh   -> quick smoke test (~30 s)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PY:-../../.venv/bin/python}"
SEEDS="${SEEDS:-30}"; SCALE="${SCALE:-1.0}"; OUT="${OUT:-results}"
"$PY" pilot.py
"$PY" run_benchmark.py --seeds "$SEEDS" --budget-scale "$SCALE" --out "$OUT"
"$PY" analyze.py --out "$OUT"
# Refresh the copies the paper \input's / \includegraphics's (only for the full run).
if [ "$OUT" = "results" ]; then
    cp results/table_hv_igd.tex       ../figures/qiea_benchmark_hv_igd.tex
    cp results/table_spacing_time.tex ../figures/qiea_benchmark_spacing_time.tex
    cp results/fronts_median_hv.pdf   ../figures/qiea_benchmark_fronts.pdf
fi
