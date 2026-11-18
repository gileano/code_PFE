# QIEA-MOO vs. classical MOEAs: quantitative benchmark

This folder holds the comparative experiment that answers the reviewers. Two
representative multi-objective quantum-inspired EAs (a QMEA-style and a
QNSGA-II-style algorithm) are compared against NSGA-II, NSGA-III, MOEA/D and
SMS-EMOA, plus a binary-coded NSGA-II control ("NSGA-II (bin)") that uses the
QIEAs' own bit-string representation. All seven run under equal function-evaluation budgets on ZDT1–4, ZDT6,
DTLZ1–2 (3 objectives) and a 250-item, 2-knapsack 0/1 problem. The indicators are
HV, IGD, Spacing and wall-clock cost, with 30 seeds per algorithm × problem
and Wilcoxon rank-sum tests with Holm correction.

## Reproduce (one command)

```bash
cd paper_survey/qiea_benchmark
./run_all.sh                                # pilot + 1680 runs + analysis, ~40 min
SEEDS=2 SCALE=0.2 OUT=smoke ./run_all.sh    # smoke test, ~30 s (plus ~30 s pilot)
```

`run_all.sh` uses `../../.venv/bin/python` (override with `PY=...`). The pieces
can also be run on their own:

| Script | Role |
|---|---|
| `problems.py` | problems, knapsack instance and repair, 16-bit decoding, reference fronts, fixed normalisation bounds |
| `qiea.py` | the two QIEAs (standalone numpy loops with exact evaluation counting) |
| `run_benchmark.py` | runs every (algorithm, problem, seed) job in parallel and writes one `.npz` per run (final non-dominated objective vectors, evaluations, wall time). Resumable. |
| `analyze.py` | metrics, statistics, CSVs, LaTeX tables, figure |
| `pilot.py` | pilot calibration of the QIEAs' two free parameters (seeds 1000–1002, disjoint from the main seeds 0–29) |

### Outputs (`results/`)

* `raw_runs.csv`: one row per run (1680 rows = 7 algorithms × 8 problems × 30 seeds). Columns: problem, algo, seed,
  n_eval, budget, wall [s], n_points, cpu, hv, igd, spacing.
* `summary.csv`: per problem × algorithm, the mean, std and median of hv, igd,
  spacing, wall, n_eval and n_points.
* `stats.csv`: every QIEA-vs-classical test. Columns: `family` (`main` = QIEA
  vs the 4 classical MOEAs, `control` = QIEA vs NSGA-II (bin)), raw p,
  Holm-adjusted p (`p_holm`: family = all comparisons of one indicator within
  one `family`, i.e. 64 for main and 16 for control; `p_holm_within_problem`:
  the same restricted to one problem), Vargha–Delaney A12, medians, and
  the verdict from the classical algorithm's viewpoint.
* `table_hv_igd.tex` and `table_spacing_time.tex`: booktabs table fragments
  with 7 algorithm columns. They need `booktabs` and `graphicx`, use
  `\scriptsize`, and the tabular is wrapped in `\resizebox{\linewidth}{!}`
  (scale ≈ 0.95 at a 16 cm text width). Each `table` environment carries its own caption and label
  (`tab:qiea-benchmark-hv-igd`, `tab:qiea-benchmark-spacing-time`).
* `fronts_median_hv.pdf/.png`: final fronts of the median-HV run of each of
  the six main algorithms on ZDT1 and the knapsack (the control is not
  plotted), 5 in wide, 7–8 pt fonts. On ZDT1 the
  y-axis is clipped at 1.1. That clips 7 isolated boundary points from 1080
  ZDT1 fronts, one of which belongs to the plotted MOEA/D median run, at (0, 2.05).
* `runs/*.npz`: raw final fronts. `analyze_stdout.txt`: pivot tables printed by
  the analysis.
* `../results_pilot/pilot.csv`: pilot runs. `../run_full.log` and
  `../run_control.log`: progress logs of the main run and of the control run,
  which was added afterwards.

## Experimental setup

| Item | Setting |
|---|---|
| Problems | ZDT1, ZDT2, ZDT3 (n=30), ZDT4, ZDT6 (n=10), DTLZ1 (n=7, m=3), DTLZ2 (n=12, m=3), all pymoo 0.6.2 defaults; bi-objective 0/1 knapsack KP 250-2 |
| Budget | 25,000 evaluations (bi-objective problems), 40,000 (DTLZ). Generational algorithms stop at the first generation boundary at or above the budget, so the actual counts are 40,020 for NSGA-II/III, 40,040 for MOEA/D and 40,002 for QNSGA-II on DTLZ, and exact elsewhere. `n_eval` is recorded per run. |
| Seeds | 30 independent seeds (0–29) per algorithm × problem, giving 1440 runs. Every algorithm receives the seed (pymoo `seed=`, numpy `default_rng(seed)`), and `np.random.seed(seed)` is also set. |
| Population | 100 (m=2). For m=3: 92 for NSGA-II, NSGA-III, SMS-EMOA and both QIEAs' archive/parent population, and 91 for MOEA/D (one per direction). |
| Reference directions | Das–Dennis, 99 partitions (100 directions) for m=2 and 12 partitions (91 directions) for m=3, used by NSGA-III and MOEA/D |
| Continuous variation (classical) | pymoo defaults: SBX (p=0.9, η=15) + PM (η=20, p=1/n) for NSGA-II, NSGA-III and SMS-EMOA; SBX (p=1, η=20) + PM (η=20) for MOEA/D |
| Binary variation (classical, knapsack) | random binary initialisation, two-point crossover, bit-flip mutation p=1/n, the Zitzler–Thiele greedy repair as a pymoo `Repair` (Lamarckian), duplicate elimination (not available in MOEA/D) |
| MOEA/D | 20 neighbours, neighbour-mating probability 0.9, Tchebycheff (m=2) / PBI (m=3) (pymoo defaults) |
| SMS-EMOA | steady-state (μ+1), `n_offsprings=1`, as in Beume et al. (2007); pymoo's default would be (μ+μ) |
| NSGA-II (bin) control | pymoo NSGA-II on the QIEAs' exact bit-string representation. Continuous problems: L = 16·n bits, decoded by the same `decode()` (plain unsigned binary, MSB first, linear onto [xl, xu]). Operators: random binary initialisation, **two-point crossover** (pymoo default probability 0.9), **bit-flip mutation with per-bit probability 1/L**, duplicate elimination. Population 100 (92 for DTLZ), same budgets and seeds 0–29. Knapsack: the same configuration as NSGA-II above (same bit string, operators and greedy repair), so its knapsack runs are **identical to NSGA-II's** by construction (same seeds, verified). |
| Final set reported | classical: the non-dominated members of the final population; QMEA: its archive; QNSGA-II: the rank-0 set of its final parent population. Each set has at most 100/92 points, and duplicate objective vectors are removed before computing metrics. |

### Indicators

* **HV**: a fixed per-problem normalisation `z = (f − ideal)/(nadir − ideal)`
  with a fixed reference point of 1.1 on every normalised axis (pymoo `HV`,
  moocore backend).
  * ZDT/DTLZ: ideal and nadir are taken from the true Pareto front.
  * Knapsack: `z_i = 1 − profit_i / UB_i`, where UB_i is the LP-relaxation
    (fractional-knapsack) upper bound of knapsack i (ideal = −UB, nadir = zero
    profit). The maximum attainable HV is therefore below 1.21.
* **IGD**: pymoo `IGD`.
  * ZDT/DTLZ: computed in raw objective space. The reference fronts are pymoo's
    `pareto_front()` with 1000 points for ZDT and 861 Das–Dennis points
    (40 partitions) for DTLZ.
  * Knapsack: computed in the normalised space above against the union
    non-dominated front of all 210 knapsack runs (104 points). The control's
    knapsack runs duplicate NSGA-II's, so adding them left this front, and every
    knapsack metric, unchanged. Knapsack IGD is
    therefore relative to the best set found, not the true front.
* **Spacing**: the survey's own definition (Section 2.2): Euclidean
  nearest-neighbour distances with a 1/N divisor, computed in the same
  normalised space as HV. pymoo's `SpacingIndicator` uses Schott's L1 distance
  instead.
* **Cost**: wall-clock time of the optimisation run (evaluations included,
  metric computation excluded), plus the evaluation count.
* **Statistics**: two-sided Wilcoxon rank-sum (Mann–Whitney U,
  `scipy.stats.mannwhitneyu`) of each QIEA against each classical MOEA, giving 8
  comparisons per problem and 64 per indicator. The p-values are Holm-adjusted
  over all 64 comparisons of an indicator (α=0.05); `stats.csv` also has the
  within-problem Holm variant. The control comparisons (each QIEA vs NSGA-II
  (bin): 16 per indicator) form a **separate Holm family**. The control was
  added after the main analysis, so keeping it separate leaves the original
  64-test family, and every main verdict, unchanged. The direction of each significant difference comes
  from Vargha–Delaney A12.

## The two QIEAs: documented vs. our choice

This is what the paper should state. "Documented" means documented in the
survey's own sections 3–6 and the sources it cites. Everything else is our
choice.

### Shared Q-bit machinery

| Component | Setting | Status |
|---|---|---|
| Representation | Q-bit chromosome (Han & Kim 2002), stored in angle form (α, β) = (cos θ, sin θ), θ ∈ [0, π/2], initial θ = π/4 | documented (angle storage is an equivalent implementation choice) |
| Observation | bit = 1 iff U(0,1) < sin²θ | documented |
| Rotation gate | Han & Kim (2002) lookup table, knapsack setting: Δθ = 0.01π (fixed, not adaptive) in rows (x=0, b=1, f(x)≥f(b) false) and (x=1, b=0, false), 0 elsewhere | documented for single-objective |
| "f(x) ≥ f(b)" with several objectives | read as "x weakly Pareto-dominates b" (no rotation in that case) | **our choice** |
| H_ε gate | probabilities clipped to [ε, 1−ε] after rotation (Han & Kim 2004) | documented |
| ε value | ε = 1/L (L = number of Q-bits: 480 for ZDT1–3, 160 for ZDT4/6, 112 for DTLZ1, 192 for DTLZ2, 250 for KP); pilot showed ε = 0.01 to be equal or slightly worse | **our choice** |
| Continuous decoding | 16 Q-bits per variable (Olvera et al. 2023); plain unsigned binary (not Gray), MSB first, mapped linearly onto [xl, xu] | bits/variable documented; code type and mapping **our choice** |
| Q-bit population size | n_q = 10 Q-bit individuals (Han & Kim's usual QEA size), decoupled from the archive/parent size N = 100 (92), so the returned set is as large as the classical algorithms' | n_q = 10 is QEA practice. The decoupling is **our choice**, made after the pilot (below). |
| Variation besides observation | none: no classical crossover or mutation; the H_ε floor is the only source of mutation-like exploration once Q-bits converge | **our choice** (pure QIEA, isolating the quantum-inspired operator) |
| Superposition sampling / entanglement / adaptive angles of the recent NSGA-II hybrids | not implemented | omitted (not specified in reproducible detail in the surveyed sources) |
| Knapsack repair | the same Zitzler–Thiele greedy repair as the classical algorithms, applied to each observed string before evaluation; the repaired string is the "x" used by the rotation table | as for the MOEAs |

### QMEA-style (Kim et al. 2006; MQEA line, Kim et al. 2009 / Ryu et al. 2014)

* Pareto-based. An external archive A is updated each generation as the
  non-dominated members of A ∪ P(t). **Documented.**
* Each Q-bit individual rotates toward a reference drawn uniformly at random
  from A ("global random migration"). **Documented.**
* The archive is bounded to N = 100 (92). Truncation first removes
  objective-space duplicates, then protects the per-objective extreme points,
  then repeatedly deletes the member nearest to its nearest neighbour in
  min–max-normalised objective space. **Our choice**, both the bound and the
  truncation rule. Nearest-neighbour truncation rather than NSGA-II crowding
  distance was chosen to keep the QMEA-style variant distinct from the
  NSGA-II-style one. It is *not* a documented property of QMEA: Li & Rudolph
  (2007) describe QMEA as "based on the NSGA2", so the original may well use
  crowding distance.
* Output: the archive.

### QNSGA-II-style (Guzel et al. 2022; NSGA-II hybrids incl. Olvera et al. 2023's SQMEA)

* A binary parent population P of size N, initialised by observing the fresh
  Q-bits. Each generation the n_q = 10 Q-bit individuals are observed into 10
  offspring, and R = P ∪ O is reduced back to N by unmodified NSGA-II fast
  non-dominated sorting plus crowding-distance truncation. Duplicate genotypes
  are moved behind all distinct ones. **Documented:** selection is NSGA-II's,
  unchanged.
* The rotation reference is the winner of an NSGA-II crowded binary tournament
  (rank first, then crowding distance) on the surviving population, drawn
  independently for each Q-bit individual. **Our choice.** The survey states that
  the sources do not specify how the NSGA-II hybrids choose the rotation
  reference.
* Output: the rank-0 set of the final P. With 10 offspring per generation this
  is a (100+10) NSGA-II, so it performs 2,500 survival steps per 25k evaluations
  instead of 250. That is the main reason for its higher wall-clock time than
  NSGA-II.

### Pilot calibration (`pilot.py`, `results_pilot/pilot.csv`)

The first implementation used n_q = N = 100 Q-bit individuals. On ZDT1 both
QIEAs reached IGD ≈ 0.23–0.25, against 0.005 for NSGA-II. Tracing showed the
cause was not a decoding or rotation bug: decoding was verified (all-zero → xl,
all-one → xu, MSB weighting), and the problem was that only 250 generations fit
in the budget. With references drawn at random each generation, the rotations
conflict, and only ~1 % of Q-bits had converged by the end.

A pilot on seeds 1000–1002 then compared n_q ∈ {10, 20, 50, 100} × ε ∈ {1/L,
0.01} on ZDT1, ZDT4, DTLZ2 and KP 250-2. HV decreased monotonically with n_q for
both QIEAs on ZDT1, DTLZ2 and KP. The one exception was QMEA on KP, where n_q=20
with ε=0.01 was marginally best. ZDT4 failed for every setting. ε made little
difference. n_q = 10, ε = 1/L was fixed for all problems. Δθ was not tuned. The
classical MOEAs use pymoo/literature defaults and were not tuned.

| HV, mean of 3 pilot seeds | n_q=10 | 20 | 50 | 100 |
|---|---|---|---|---|
| QMEA, ZDT1 (ε=1/L) | 0.864 | 0.853 | 0.773 | 0.547 |
| QNSGA-II, ZDT1 (ε=1/L) | 0.867 | 0.854 | 0.741 | 0.463 |
| QMEA, KP (ε=1/L) | 1.028 | 1.025 | 1.025 | 1.002 |
| QNSGA-II, KP (ε=1/L) | 1.037 | 1.036 | 1.017 | 0.983 |

## Runtime and environment

* The main run (1440 runs) took 2295 s (38 min). The NSGA-II (bin) control
  (240 runs) was run afterwards in 67 s with the same 6-worker pinning.
  The main run used 6 worker processes, one
  pinned to each physical performance core of an i7-12700H (logical CPUs 0, 2,
  …, 10). Hyper-thread siblings and E-cores were left idle so the per-run times
  are comparable. Each run is single-threaded (BLAS threads = 1). The pilot took
  ~30 s on 18 unpinned processes.
* Software: Linux 7.0.0, Python 3.12.3, pymoo 0.6.2 (moocore 0.3.2 for HV),
  numpy 2.5.1, scipy 1.18.0, pandas 3.0.5, matplotlib 3.11.1.
* The knapsack instance is generated with `numpy.random.default_rng(1999)`, not
  Zitzler & Thiele's original generator, so the instance differs from their
  published file. The distribution is the same (profits and weights uniform
  integers in [10, 100], capacity = ½ total weight).

## Headline results (30 runs; full numbers in `summary.csv` and the tables)

| Problem | Best mean HV | Best mean IGD | QIEAs vs. classical (HV) |
|---|---|---|---|
| ZDT1 | SMS-EMOA | SMS-EMOA | both QIEAs significantly worse than all 4 classical algorithms, but close (HV 0.864/0.866 vs 0.869–0.872; IGD 6.9e-3/5.8e-3 vs 3.6–5.8e-3) |
| ZDT2 | SMS-EMOA | SMS-EMOA | worse than all 4, small gap |
| ZDT3 | NSGA-II | NSGA-II | worse than all 4, small gap |
| ZDT4 (multimodal) | NSGA-II | NSGA-II | **both QIEAs fail** (HV 0, IGD ≈ 6 vs ≤ 0.03) |
| ZDT6 | QNSGA-II | QNSGA-II | **both QIEAs significantly better than all 4** |
| DTLZ1 (multimodal) | SMS-EMOA | SMS-EMOA | **both QIEAs fail** (HV 0, IGD 6–12 vs ≤ 0.04) |
| DTLZ2 | SMS-EMOA | NSGA-III | QMEA ≈ NSGA-II on HV and better than NSGA-II/SMS-EMOA on IGD, worse than NSGA-III/MOEA/D; QNSGA-II worse than all 4 |
| KP 250-2 | NSGA-II | QNSGA-II | HV: both QIEAs beat MOEA/D but lose to NSGA-II and SMS-EMOA; QMEA also loses to NSGA-III, while QNSGA-II ≈ NSGA-III. IGD (vs. union front): QNSGA-II significantly best; QMEA better than NSGA-III/MOEA/D and ≈ NSGA-II/SMS-EMOA. |

* **HV verdict counts, main family** (classical significantly better / ≈ /
  worse, over 32 comparisons per QIEA): QMEA 26/1/5, QNSGA-II 26/1/5. The 5 QIEA wins are ZDT6
  ×4 and KP vs MOEA/D.
* **IGD verdict counts, main family:** QMEA 22/2/8, QNSGA-II 23/1/8. These
  counts are unchanged by the control.
* **Spacing** is mixed. It also rewards evenly spaced but poorly converged sets
  (on ZDT4 and DTLZ1 it is not meaningful for the QIEAs), so it should be read
  only alongside HV/IGD.
* **Cost (mean wall-clock per run, 2-objective / DTLZ):**
  * QMEA 0.9–1.2 s / 1.1–2.7 s
  * NSGA-II and NSGA-III 1.0–2.0 s / 1.7–1.9 s
  * QNSGA-II 2.9–4.2 s / 3.2–3.8 s
  * MOEA/D 7.8–13 s / 21–22 s
  * SMS-EMOA (steady-state) 29–31 s / 50–53 s

  The budgets are equal, so these times are algorithm overhead, given that the
  benchmark functions are cheap. The time figures are pymoo/numpy implementation
  costs, not intrinsic complexities.

### Binary-encoding control: NSGA-II (bin)

The control is NSGA-II on the QIEAs' exact representation, so the
representation is held fixed and only the variation operator changes. HV and
IGD means (30 runs) are below. "vs QMEA / vs QNSGA-II" is the control-family
Holm verdict from the control's viewpoint: + means NSGA-II (bin) is
significantly better, − significantly worse, ≈ no significant difference.

| Problem | HV: QMEA | QNSGA-II | NSGA-II | NSGA-II (bin) | bin vs QMEA / QNSGA-II | IGD: QMEA | QNSGA-II | NSGA-II | NSGA-II (bin) | bin vs QMEA / QNSGA-II |
|---|---|---|---|---|---|---|---|---|---|---|
| ZDT1 | 0.8639 | 0.8660 | 0.8696 | 0.8652 | + / ≈ | 6.94e-3 | 5.80e-3 | 4.83e-3 | 6.34e-3 | + / − |
| ZDT2 | 0.5225 | 0.5326 | 0.5362 | 0.5272 | + / − | 1.04e-2 | 5.26e-3 | 4.85e-3 | 8.38e-3 | + / − |
| ZDT3 | 0.7096 | 0.7129 | 0.7248 | 0.7204 | + / + | 1.05e-2 | 8.94e-3 | 5.46e-3 | 1.11e-2 | + / + |
| ZDT4 | 0 | 0 | 0.8657 | 0.0301 | ≈ / ≈ | 5.79 | 6.66 | 6.32e-3 | 1.84 | + / + |
| ZDT6 | 0.6108 | 0.6109 | 0.5968 | 0.6105 | − / − | 3.43e-3 | 3.35e-3 | 8.16e-3 | 3.59e-3 | − / − |
| DTLZ1 | 0 | 0 | 1.0515 | 0.0129 | ≈ / ≈ | 6.45 | 12.1 | 3.92e-2 | 1.32 | + / + |
| DTLZ2 | 0.6945 | 0.6155 | 0.6989 | 0.7111 | + / + | 6.50e-2 | 9.02e-2 | 7.28e-2 | 7.00e-2 | − / + |
| KP 250-2 | 1.0289 | 1.0362 | 1.0486 | 1.0486 (= NSGA-II) | + / + | 1.04e-2 | 8.06e-3 | 1.09e-2 | 1.09e-2 | ≈ / − |

Control-family tallies (NSGA-II (bin) better / ≈ / worse, over 8 problems):

| | vs QMEA | vs QNSGA-II |
|---|---|---|
| HV | 5/2/1 | 3/3/2 |
| IGD | 5/1/2 | 4/0/4 |

What the control shows:

* **ZDT6 is mostly an encoding effect.** Against real-coded NSGA-II the QIEAs
  lead by ~0.014 HV (0.611 vs 0.597). Against binary NSGA-II on the same
  decoding the lead shrinks to ~0.0004 (0.6108/0.6109 vs 0.6105). It is still
  statistically significant for both QIEAs on HV and IGD (Holm p ≤ 3e-6) but
  practically negligible. The 16-bit binary representation, not the
  quantum-inspired operator, accounts for ~97 % of the ZDT6 HV gap.
* **The multimodal failures are also largely an encoding effect.** Binary
  NSGA-II also fails on ZDT4 (HV 0.03, IGD 1.8) and DTLZ1 (HV 0.013, IGD 1.3),
  far from real-coded NSGA-II. The QIEAs are still significantly worse than
  the control on IGD (5.8–12 vs 1.3–1.8). On HV all three are ≈ 0, which gives
  ties.
* **On the smooth problems, the operator comparison at fixed encoding is
  mixed.** QNSGA-II beats binary NSGA-II on ZDT2 (HV and IGD) and ZDT1 (IGD;
  HV tie). It loses on ZDT3, DTLZ2 and the knapsack HV, but wins on knapsack
  IGD. QMEA loses to the control on most problems; it wins only on ZDT6 and
  on DTLZ2 IGD.
* The knapsack verdicts against the control repeat those against NSGA-II,
  since the two are identical there.

### Reading for the paper

The limitations the survey identifies are not only literature gaps.

* The surveyed QIEA-MOO designs, implemented as documented (rotation toward
  archive or elite references, H_ε floor, 16-bit binary decoding, no other
  variation), fail on the two multimodal problems (ZDT4, DTLZ1). The control
  shows this is largely a consequence of the binary decoding (the
  representation limitation the survey names) and is aggravated by the
  quantum-inspired operator.
* They are slightly but consistently worse than the real-coded classical
  MOEAs on the smooth continuous ZDT1–3.
* Their apparent ZDT6 advantage is almost entirely an encoding effect.
* At a fixed binary representation, the QNSGA-II-style operator is roughly on
  par with classical binary operators (4–4 on IGD), while the QMEA-style one is
  mostly worse.

## Caveats a reviewer could raise

1. **Representative re-implementations, not the original codes.** Neither
   QIEA is the authors' code. Superposition sampling (QNSGA-II), entanglement
   crossover and adaptive angles (EAH-QNSGA-II), and the dynamic angle magnitude
   of Olvera et al. are omitted. The results speak for the documented core
   (Q-bit + lookup-table rotation + H_ε + MO reference rule), not for every
   published variant.
2. **QIEA parameters were piloted; classical ones were not.** n_q and ε came
   from a small pilot on disjoint seeds. This biases in the QIEAs' favour, and
   they still lose on most problems.
3. **Encoding bias.** The ZDT1–3 and ZDT6 optimum has its distance variables
   at the lower bound, which the all-zeros bit string represents exactly. This
   favours bit-string methods. The NSGA-II (bin) control (above) addresses
   this: it shows the ZDT6 win is almost entirely an encoding effect. The
   control uses one operator setting (two-point crossover, bit-flip 1/L) and was
   not tuned. Shifted or rotated problems, or Gray coding, were not tested.
4. **Knapsack instance and IGD.** The instance comes from our own RNG seed,
   not ZT99's file, so absolute profits are not comparable with the literature.
   Knapsack IGD is relative to the union front of these 180 runs, not the true
   front. HV uses an LP bound with a zero-profit nadir, which compresses
   differences (all values lie within 1.02–1.05).
5. **Output-set size.** All algorithms return at most 100 (92) points, but
   QMEA's archive keeps elites from every generation, whereas the classical
   algorithms return only their final population. This is standard practice,
   but it is a design asymmetry.
6. **Budget and generations.** Each QIEA performs 10 evaluations per
   generation, i.e. 2,500 (4,000) generations. Larger budgets might change the
   ZDT1–3 gaps. The multimodality failures (ZDT4, DTLZ1) occur at every pilot
   setting, and the binary control fails there too (less badly).
7. **Timing.** Wall-clock times come from pinned P-cores under 6-way concurrent
   load (shared L3, turbo). Ratios are reliable to the extent of the large gaps,
   not to ±10 %.
8. **Multiple testing.** Holm is applied across the 64 comparisons per
   indicator, not across indicators. Of the 123 significant HV/IGD verdicts,
   117 have p_holm < 1e-6 and all have p_holm < 0.02, so the family choice does
   not change the conclusions.
9. Only 2- and 3-objective problems are tested; no many-objective (m > 3) and no
   constrained continuous problems.
