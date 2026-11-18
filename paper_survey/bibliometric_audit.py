"""Manual audit of the OpenAlex corpus (review 2, point 5; review 1, point 1).

Two subcommands:

  sample     Draw a seeded, stratified random sample of records and write
             data/audit_sample.csv with empty columns for a human auditor:
               40 core records tagged multi-objective,
               40 core records not tagged multi-objective,
               40 records retrieved only by the supplementary ("expanded") query.
  summarize  Read the filled-in CSV and report, per stratum, the share of
             records that are QIEA papers, the multi-objective tag's precision
             (stratum 1) and miss rate (stratum 2), and metadata accuracy, each
             with a 95% Wilson interval. Writes data/audit_summary.json.

Audit protocol (columns to fill, one row per record; open the DOI link and
compare against the publisher's landing page / PDF, not against OpenAlex):
  is_qiea           y/n  The paper proposes or applies a quantum-inspired
                         evolutionary algorithm (Q-bit/quantum-inspired
                         representation or operators inside an EA), not merely
                         citing one or using one only as a baseline.
  is_multi_objective y/n The optimization problem the paper solves has two or
                         more objectives handled as such (Pareto, decomposition,
                         or explicitly reported trade-offs). A single weighted
                         sum of objectives counts as "y" only if the paper
                         frames it as multi-objective; note "ws" in notes.
  title_ok / year_ok / venue_ok / type_ok   y/n  OpenAlex metadata matches the
                         publisher record (type_ok: peer-reviewed article,
                         conference paper, chapter, book, review or thesis).
  notes             free text (e.g. "no access", "ws", "QPSO not EA").
Rows that cannot be checked (no access to the publisher page) are left blank
and excluded from the denominators; their number is reported.

After the AI-assisted pass, the 20 rows marked spot_check=yes were re-checked by
hand by the first author (column human_check: "agree" or "disagree: ...").

Usage (from paper_survey/):  python bibliometric_audit.py sample
                             python bibliometric_audit.py summarize
"""
from __future__ import annotations

import csv
import json
import math
import random
import sys
from pathlib import Path

import bibliometric_analysis as ba

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "data" / "audit_sample.csv"
SUMMARY = HERE / "data" / "audit_summary.json"
SEED = 20261118
PER_STRATUM = 40
FILL = ["is_qiea", "is_multi_objective", "title_ok", "year_ok", "venue_ok", "type_ok", "notes"]


def strata():
    core, _ = ba.clean("core", ba.load("core", False))
    exp, _ = ba.clean("expanded", ba.load("expanded", False))
    ids = {r["id"] for r in core}
    titles = {ba._norm_title(r["title"]) for r in core}
    extra = [r for r in exp if r["id"] not in ids and ba._norm_title(r["title"]) not in titles]
    return {"core_mo_tagged": [r for r in core if r["multi_objective"]],
            "core_not_mo_tagged": [r for r in core if not r["multi_objective"]],
            "expanded_only": extra}


def sample():
    if SAMPLE.exists():
        sys.exit(f"{SAMPLE} exists; refusing to overwrite a possibly filled-in audit.")
    rng = random.Random(SEED)
    with open(SAMPLE, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "stratum", "openalex_id", "doi", "title", "year", "source", "type",
                    "mo_tag", "abstract_excerpt"] + FILL)
        row = 0
        for name, recs in strata().items():
            pick = sorted(rng.sample(sorted(recs, key=lambda r: r["id"]), PER_STRATUM),
                          key=lambda r: r["id"])
            for r in pick:
                row += 1
                w.writerow([row, name, r["id"], r["doi"] or "", r["title"], r["year"],
                            r["source"] or "", r["type"], r["multi_objective"],
                            r["abstract"][:400]] + [""] * len(FILL))
    print(f"✅ wrote {SAMPLE} ({row} records)")


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return {"k": k, "n": n, "share": round(p, 3), "ci95": [round(c - h, 3), round(c + h, 3)]}


def summarize():
    rows = list(csv.DictReader(open(SAMPLE)))
    yn = lambda v: {"y": True, "n": False}.get(v.strip().lower())
    out = {}
    for name in ["core_mo_tagged", "core_not_mo_tagged", "expanded_only"]:
        sub = [r for r in rows if r["stratum"] == name]
        res = {"records": len(sub)}
        for col in ["is_qiea", "is_multi_objective", "title_ok", "year_ok", "venue_ok", "type_ok"]:
            vals = [yn(r[col]) for r in sub if yn(r[col]) is not None]
            res[col] = wilson(sum(vals), len(vals))
            res[col + "_unchecked"] = len(sub) - len(vals)
        out[name] = res
    out["corrected_mo_share"] = corrected_share(rows)
    spot = [r for r in rows if r.get("spot_check", "").strip().lower() == "yes"]
    out["human_spot_check"] = {
        "rows": len(spot),
        "agree": sum(r.get("human_check", "").strip().lower() == "agree" for r in spot),
        "note": "first author re-checked these rows by hand against the publisher pages",
    }
    SUMMARY.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


def corrected_share(rows, n_boot=5000, seed=0):
    """Audit-corrected multi-objective share of genuine QIEA papers.

    Each stratum's audited rates (P(is_qiea) and P(is_qiea and is_multi_objective),
    over rows where the label could be decided) are scaled to the stratum's size in
    the corpus; 95% intervals by a stratified bootstrap over the audited rows."""
    sizes = {k: len(v) for k, v in strata().items()}
    yn = lambda v: {"y": 1, "n": 0}.get(v.strip().lower())
    by = {k: [r for r in rows if r["stratum"] == k] for k in sizes}

    def est(sample, keys):
        q = m = 0.0
        for k in keys:
            qs = [yn(r["is_qiea"]) for r in sample[k] if yn(r["is_qiea"]) is not None]
            ms = [yn(r["is_qiea"]) * yn(r["is_multi_objective"]) for r in sample[k]
                  if yn(r["is_qiea"]) is not None and (yn(r["is_qiea"]) == 0
                                                     or yn(r["is_multi_objective"]) is not None)]
            q += sizes[k] * sum(qs) / len(qs)
            m += sizes[k] * sum(ms) / len(ms)
        return m / q

    rng = random.Random(seed)
    res = {}
    for name, keys in [("core", ["core_mo_tagged", "core_not_mo_tagged"]),
                       ("core_plus_expanded", list(sizes))]:
        point = est(by, keys)
        boots = sorted(est({k: [rng.choice(by[k]) for _ in by[k]] for k in keys}, keys)
                       for _ in range(n_boot))
        res[name] = {"share": round(point, 4),
                     "ci95": [round(boots[int(0.025 * n_boot)], 4), round(boots[int(0.975 * n_boot)], 4)]}
    res["stratum_sizes"] = sizes
    return res


if __name__ == "__main__":
    {"sample": sample, "summarize": summarize}[sys.argv[1] if len(sys.argv) > 1 else "sample"]()
