# Full-text extraction for Tables 3/4 (sections/05_feature_comparison.tex) and Sections 4-6

Date: 2026-11-18. Only legally open copies were used: publisher OA, an author-hosted copy, a university technical-report repository, and a PDF the user already had. No shadow libraries were used. A Wayback Machine attempt for the Hindawi PDFs was blocked by the tool-permission system and was not retried.

Files are in `paper_survey/fulltexts/`. That directory has a `.gitignore` containing `*`, and `git check-ignore` confirms the PDFs are ignored. Each obtained PDF sits next to a `.txt` made with `pdftotext -layout`, and Mousavi and Olvera also have a `.raw.txt` made without `-layout`. Page numbers below are the journal's printed page numbers.

Strictness convention: **"FT"** means the full text states it. **"not reported in full text"** means I looked and the paper does not say it. **"abstract only"** means the full text was not obtained. **"GUESS"** marks my own inference.

---

## 1. Retrieval status

| Key | Status | Source / where I looked |
|---|---|---|
| kim2006qmea (DOI found: **10.1109/CEC.2006.1688633**) | **Not available** | OpenAlex: closed, no repository copy. Unpaywall: closed. Semantic Scholar: CLOSED. Web search: KAIST repository/lab pages had no file. Abstract read via OpenAlex. Secondary descriptions obtained (see below). |
| li2007hqga | **Not available** | OpenAlex/Unpaywall/S2: closed. Web search found catalog records only. |
| kim2011mqeaps | **Not available** | OpenAlex/Unpaywall/S2: closed. KAIST KOASAS record 10203/96496 says "no files associated with this item". (Title is "Preference-Based Solution Selection Algorithm for Evolutionary Multiobjective Optimization", TEVC 16(1), 2012; matches the bib.) |
| zhang2012moqeavrp | **Obtained (user download, CC-BY)** | Downloaded manually by the user from Wiley/Hindawi (automated download had been blocked with HTTP 403). Read in full; record in Section 4.1. |
| lu2013apmqea | **Not available** | OpenAlex/Unpaywall/S2: closed. No abstract in OpenAlex. |
| wang2014powertrain | **Obtained (user download, CC-BY)** | Downloaded manually by the user from Wiley/Hindawi (automated download had been blocked with HTTP 403). Read in full; record in Section 4.2. |
| mousavi2019uav | **OBTAINED** (journal version) | Author-hosted copy: https://fafghah.people.clemson.edu/Papers/Adhoc19.pdf. It is the full Ad Hoc Networks 87:26-36 typeset article. An earlier 2-page workshop version is on arXiv:1802.07187 (checked, not kept). |
| deng2020gate | **Not available** | OpenAlex/Unpaywall/S2: closed. Web search found aggregator records only. |
| hussain2022moqiga | **Not available** | OpenAlex/Unpaywall/S2: closed. No abstract in OpenAlex. |
| deng2024moqead | **Not available** | OpenAlex/Unpaywall/S2: closed. Abstract read via OpenAlex. |
| guzel2022qnsga2 | **Not available** | OpenAlex/Unpaywall/S2: closed. The Gazi Univ. repository lists it as closed access. Abstract read via OpenAlex. |
| olvera2023continuous | **OBTAINED** (already on disk) | `/home/olivian/Documents/Medicus/Report1/Quantum-inspired_evolutionary_algorithms_on_contin.pdf`, copied to `fulltexts/`. Springer-delivered copy, complete pp. 13143-13164 including references. |
| kumar2026eahqnsga2 | **OBTAINED** | Publisher OA (gold): https://www.nature.com/articles/s41598-026-44141-z.pdf (also on PMC13156267). The algorithm boxes are images, so I read them visually from the rendered pages 6-7. |
| chou2022qcsynthesis | **Not available** | OpenAlex/Unpaywall/S2: closed. ACM DL PDF and abstract page return 403. Web search found no author copy. Abstract read via OpenAlex/S2. |

Secondary open sources also saved, all of which are legal:
- `secondary_rudolph_tudortmund_22807.pdf`: Z. Li and G. Rudolph, *A Framework of Quantum-inspired Multi-Objective EAs and its Convergence Properties*, TU Dortmund tech. report CI-228/07 (eldorado.tu-dortmund.de). It describes kim2006qmea secondhand.
- `secondary_gecco2007_p908.pdf`: the GECCO 2007 poster version of the same work.
- `secondary_ryu2014dmqea.pdf`: DMQEA, from SCITEPRESS OA. It is already cited in the survey.

Summary (updated 2026-11-18): **5 of 14 obtained** (olvera, mousavi, kumar; zhang and wang downloaded by the user). That is 5 of the 13 surveyed methods read in full. **9 are closed** (8 of the 13 plus chou2022qcsynthesis), with no legal open copy found.

---

## 2. Per-paper records

### 2.1 olvera2023continuous: Olvera, Montiel, Rubio, Soft Computing 27:13143-13164 (2023) [FT]

The paper contains **three** algorithms: two adaptations of earlier combinatorial QIMEAs, **QEMEA** (Kumari & Srinivas 2016) and **QMOEA** (Li et al. 2009), plus the authors' new **SQMEA**.

- **Representation / decoding.**
  - QEMEA/QMOEA: each decision variable is a register of n qubits. It is measured bit by bit (Alg. 2, p.13147) and then *decoded* to floating point. The decoding step was added by the authors (§3.1, p.13148).
  - Precision: "Individuals were coded using 16 bits and qubits" (§4.2, p.13152).
  - SQMEA: a *single* quantum register; individuals are classical chromosomes of K integer genes in [0, 2^n-1] obtained by measuring that register (§3.3.1, p.13150).
  - How integers are mapped to reals: not reported in full text beyond "decode".
- **Q-bit update rule.**
  - QEMEA/QMOEA adaptations: Ry(θ) rotation (Eq. 5). The direction comes from a lookup table (Table 2, from Zhijian et al. 2015): "a qubit will only rotate when its last measurement is different from the best solution on that position" (§3.1, p.13148).
  - The magnitude is dynamic and decreases linearly, θ = θmax - (θmax-θmin)·t/tmax (Eq. 9, p.13149). θmax/θmin values: not reported in full text.
  - The original QEMEA used a fixed table with θ1=θ3=0.1π, θ2=0 (Table 1, p.13147).
  - **SQMEA has no rotation gate.** It initializes with H⊗n and evolves through a "crossover" against a reference solution p*. A register is set to the state of p*; over a random substring of length a, an **H gate** is applied where p and p* agree and an **X gate** where they differ; the register is then measured (Alg. 6, §3.3.2, p.13150-13151). The substring length a is not reported in full text.
- **Reference solution the update moves toward.** The paper documents two new strategies and compares them:
  - (i) QEMEA adaptation: "For each individual of the population, two solutions are picked randomly from the first front. We will keep the one with the largest crowding distance" (§3.1, p.13149). This is a crowding-distance-based binary tournament.
  - (ii) QMOEA and SQMEA: archive and population are both sorted by the first decision variable, and each archive member is assigned to an equal block of individuals (§3.2, p.13149; §3.3.2, p.13151).
  - Comparison: "Exploring the two strategies ... revealed that the latter offered a higher accuracy rate and lower standard deviation in terms of convergence" (§3.3.2, p.13151).
  - The authors stress that the originals never specified the reference: "it never clearly specified the strategy used to select the best individuals" (§3.1, p.13149); "In the literature, there is no clear information of the procedure to select the 'best individual'" (§5, p.13158).
- **Other quantum-inspired operators.**
  - H gate for initialization in all three algorithms, and inside SQMEA's crossover.
  - X gate used "as a mutation operator" (§2.1, p.13146); a quantum mutation step was added to QEMEA (§3.1).
  - The original QMOEA (Li et al. 2009) compared Ry-only, H-only and Ry+X update strategies; the authors use Ry+X (§2.3, p.13148).
  - No interference, entanglement, migration or H_ε operator. Narayanan & Moore's interference crossover is mentioned only as history (p.13146).
- **Objective handling.** Pareto dominance throughout. No weighting or decomposition.
- **Environmental / mating selection.**
  - QEMEA: fast non-dominated sort on P(t) ∪ P(t-1) plus crowding-distance truncation (Alg. 1, §2.2).
  - QMOEA: external archive rebuilt from non-dominated solutions using non-dominated sorting and crowding distance (Alg. 3, §2.3).
  - SQMEA: NSGA-II-style merge, non-dominated sort and crowding (Alg. 4, lines 9-10), **plus** an external archive truncated by crowding distance when it exceeds the population size (p.13151).
  - SQMEA is "a quantum-inspired version of the traditional NSGA-II" (§3.3, p.13149).
- **Reference-point / HV-based / SPEA2-style selection:** none. Hypervolume is used only as a performance metric.
- **Constraint handling:** not reported in full text, although 4 of the 16 problems are constrained.
- **Benchmarks.** 16 bi-objective problems (§4.1, Tables 3-6):
  - unconstrained: SCH1, SCH2, FON, KUR, POL, ZDT1-3, LZ09_F1/F3/F4/F5;
  - constrained: BNH, SRN, TNK, CONSTR.
  - Number of variables n is 1-10.
- **Baselines.** NSGA-II real-coded (SBX + polynomial mutation), NSGA-II binary-coded, SMPSO (§4.2, p.13154), plus the three QIMEAs against each other.
- **Metrics.** GD, additive ε-indicator, Δ spread, IGD, HV (§4.3). The HV reference point is not reported.
- **Population / budget / termination.** Per problem, for example SCH 48×50, ZDT 100×200, LZ09 148×200, TNK 148×250, CONSTR 60×100. Crossover 0.9, mutation 0.01 (§4.2, p.13154). Termination is a fixed number of generations.
- **Statistics.** 30 runs per algorithm and problem. Two-tailed unequal-variance t-tests at α = 0.001, real-coded NSGA-II versus each other algorithm. **"Each data set contained 16 values"**, so the test compares the 16 per-problem means pooled *across problems*, not 30 runs within a problem (§5, step 3, p.13155). The result is "True" (no significant difference) for every algorithm on all metrics (Table 12).
- **Code.** "Software application can be shared under requirement" (on request; p.13162). Implemented in CUDA C/C++ on the authors' own quantum simulator (§4).
- **Findings relevant to the survey.**
  - "NSGA-II displayed an overall faster convergence"; "a slower convergence for the quantum-inspired algorithms in the ZDT3 problem" (p.13159).
  - On decision-variable count: "we can corroborate that the efficiency of the quantum-inspired algorithms is affected as the number of decision variables increases. **We theorize** that the main reason ... lies in the intrinsic uncertainty of quantum representation" (p.13158). This rests on the 10-variable problems (ZDT3, LZ09_F5) and Tables 8-9. **There is no controlled sweep over the number of variables.**
  - SQMEA "outperformed the QEMEA and performed better than the QMOEA in problems with complicated Pareto sets and in most constrained problems" (p.13162).
  - SQMEA "requires fewer qubits" (p.13162).

### 2.2 kumar2026eahqnsga2: Kumar et al., Scientific Reports 16:14666 (2026) [FT]

- **Representation.** Binary siting vector x_i ∈ {0,1}, one qubit per candidate site. |β_i|² is the probability of selecting site i. Measured to binary (p.5, "Quantum-inspired representation").
- **Q-bit update rule.**
  - Standard rotation matrix with adaptive angle Δθ_i = η·tanh((f(x_best) - f(x)) / (|f(x)| + ε)), with η = 0.05 (p.5; algorithm box p.6).
  - No lookup table. The text says it improves on "fixed-angle updates used in conventional QNSGA-II" (p.4).
- **Reference solution.** "x_best" (algorithm box p.6). **How x_best is chosen among non-dominated solutions, and which scalar f is used when there are three objectives, is not reported in full text.**
- **Other operators.**
  - "Entanglement-based correlation": |q_ij⟩ = α_ij|00⟩ + β_ij|11⟩ "between correlated charging station locations, ensuring that the state update of one qubit influences its entangled counterpart" (p.6).
  - It therefore couples **pairs of decision variables (qubits/sites) within an individual**, not pairs of individuals. How correlated pairs are chosen is not reported in full text.
  - Separate classical crossover (p = 0.9) and mutation (p = 0.1) (Alg. step 6, Table 3).
- **Objective handling.**
  - Three objectives: cost (min), coverage (max), grid load balance G = 1 - σ/μ (max) (p.5).
  - Pareto: "Perform non-dominated sorting and compute crowding distance", "Select next generation based on Pareto ranking and crowding distance" (Alg. steps 8, 11, p.7).
  - **Plus an external elitist archive** (size 100) pruned by crowding distance (p.6).
  - The hybrid local search (HLS) ranks moves by a **weighted sum** Score = λ1·ΔCoverage - λ2·ΔCost - λ3·ΔGridPenalty, and accepts a move if it Pareto-dominates the parent, or improves crowding distance within a tolerance (p.6-7).
- **HLS timing.** "applied to elite solutions stored in the external archive **after each generation**" (p.6); Alg. step 10 is inside the generational loop. Stopping rule: 5 non-improving attempts or 10 neighbourhood evaluations.
- **Reference-point / HV / SPEA2 selection:** none.
- **Constraint handling.**
  - Budget and voltage limits are formulated (p.5).
  - Infeasible HLS candidates are discarded (p.7).
  - The ±5% voltage band "is enforced as an operational feasibility constraint within the Hybrid Local Search (HLS) stage", and "the baseline algorithms ... do not explicitly impose this constraint" (p.11).
  - Handling in the main GA loop: not reported in full text.
- **Benchmarks / application.** Four data sets (Table 2, p.8):
  - Palo Alto charging sessions (2011-2020);
  - Boulder (2018-2022);
  - Multi-Faceted EV Charging Transactions (2024, 72,856 sessions);
  - IEEE 33-bus test system.
- **Baselines.** NSGA-II, MOEA/D, quantum-inspired PSO, quantum-inspired Jaya, EAQGA ("Entanglement-Aware Quantum Genetic Algorithm") (p.9). The abstract additionally names "AHQSOA", which does not appear in any results table.
- **Metrics.** HV, Spread Δ, GD, C-metric, runtime; grid metrics are peak-load imbalance, line losses and voltage deviation (Table 4, p.9).
  - The HV reference point is not reported.
  - How the "true Pareto front" needed for GD is obtained on real-world data is not reported.
- **Population / budget.** Population 100, 200 generations, archive 100 (Table 3). Sensitivity check over population {50, 100, 150}, Δθ {0.01, 0.05, 0.1} and archive size (Table 10).
- **Statistics.** 30 independent runs, reported as mean ± std (p.9). **No significance tests** are reported.
- **Complexity.** "comparable to classical NSGA-II, with an added overhead"; "Entanglement updates scale linearly with population size, while local search is applied only to a limited number of elite solutions"; "10-15% runtime increase" over NSGA-II (p.15).
- **Convergence.** HV-over-generations figure (Fig. 5): "converges faster and more stably compared to NSGA-II and MOEA/D" (p.11). Self-reported.
- **Reported results.**
  - HV 0.79 / 0.77 / 0.85 versus NSGA-II 0.61 / 0.59 / 0.58 on the three charging data sets (Tables 5-7).
  - Summary claims: HV +19-31%, GD -14-22%, spread -11-19% (p.14).
  - Ablation (Table 9): full model HV 0.742, without entanglement 0.701, without adaptive rotation 0.716, without HLS 0.723.
- **Internal inconsistencies (observation).** The ablation HV/GD values (0.742 / 0.031) match none of the Tables 5-7 values (HV 0.77-0.85, GD 0.28-0.29), and the data set used for the ablation is not stated. Table 2 is captioned "Details of benchmark functions" but lists data sets.
- **Code.** Not reported. The data sets are public, per the "Data availability" section.

### 2.3 mousavi2019uav: Mousavi, Afghah, Ashdown, Turck, Ad Hoc Networks 87:26-36 (2019) [FT]

- **Representation.** A string of m qubits measured to a binary string with a `measure` function (Eq. 11, §3.1, p.29).
  - What each bit encodes is not stated explicitly. GUESS: membership of candidate UAVs in the leader's coalition.
- **Q-bit update rule.**
  - Rotation matrix L(θ_i) (Eq. 14, p.30). The angle value or lookup table is not reported.
  - No crossover or mutation is used. Citing [36], they "do not significantly improve the performance of the QIGA" (p.30).
- **Reference solution.** A single best solution b: "Store the best solution b among P(t)" (Alg. 1); "the rotation operator attempts to push all individuals toward the best individual" (§3.1, p.29). This is well defined only because the objectives are scalarized (see below).
- **Other operators:** none. No migration, H_ε, entanglement or interference.
- **Objective handling: WEIGHTED SUM.**
  - "a Multi-Objective Optimization Problem (MOOP) as a weighted-sum of three objectives is defined": min O(S_k) = C(S_k) - η1 ln R(S_k) - η2 P(S_k) (Eq. 8, §2.3, p.28-29).
  - Fitness F = -(O + g), where g is a penalty (Eqs. 12-13, §3.2).
  - **This is a single-objective QIGA on a scalarized objective.**
  - Caveats: the paper's own parameter table lists "Number of objectives: 3" for MOQGA (Table 3, p.31). Fig. 5 shows "Pareto-optimal fronts ... provided by the proposed method (MOQGA) and NSGA-II" (p.34), but **how a front is obtained from a weighted-sum method is not reported in full text**. GUESS: different weight settings, or the final population.
- **Selection.** No Pareto ranking or crowding. Only the QEA "store best" step.
- **Reference-point / HV / SPEA2:** none.
- **Constraint handling.** Penalty function g(S_k) = γ·Σ max(0, τ_j^k - Σ e_ij) for resource coverage (Eq. 13).
- **Application.** Leader-follower coalition formation and task allocation in UAV networks. Each leader runs the QIGA (Alg. 2).
- **Scale.** Text: "tasks ranging from 4 to 24 ... UAVs ranging from 8 to 124" (p.27, p.35). Table 4 lists settings 8-2, 16-4, 32-8, 64-16 and 128-24 (UAVs-tasks), which is inconsistent with the text.
- **Baselines.** Distance-based coalition formation, merge-and-split [49], NSGA-II (p.30-31).
- **Metrics.**
  - Percentage of completed tasks and average resource violations over 30 missions (Table 4). MOQGA reaches 90-97% completed versus NSGA-II 80-92%, distance-based 39-67%, and merge-and-split 46-50% (text).
  - Number of completed tasks per mission (Figs. 3, 6).
  - Pareto-front plot (Fig. 5).
  - Reputation evolution (Fig. 7).
  - Selection of unreliable UAVs (Table 5).
  - No HV, IGD or other MOO indicator.
- **Population / budget.** Population 200 and 500 iterations for both MOQGA and NSGA-II (Table 3).
- **Statistics:** none.
- **Complexity.** Only "a low level of computational complexity" (p.35). No analysis.
- **Convergence:** not reported in full text.
- **Code:** not reported in full text.

### 2.4 Papers not obtained: what can and cannot be said

- **kim2006qmea.**
  - Abstract (OpenAlex): QMEA is proposed "by employing the concept and principles of quantum computing such as uncertainty, superposition, **and interference**"; it finds solutions "close to the Pareto-optimal front while maintaining a better spread".
  - Secondary source: Li & Rudolph (TU Dortmund CI-228/07, §3, p.4 of the report) write "Kim, Kim and Han's QMEA **based on the NSGA2**".
  - The DMQEA full text (Ryu et al. 2014, §2.1) calls kim2006 "MQEA" and describes, for MQEA-PS, "internal subpopulations ... sorted by fast nondominated sorting" and archive reference solutions drawn by "global random migration" (§3, Alg. 3).
  - None of these confirms or refutes the survey's "(no crowding distance)". The Li & Rudolph remark makes it doubtful. GUESS: QMEA likely uses NSGA-II-style sorting, possibly with crowding.
- **guzel2022qnsga2.**
  - Abstract: "exploits quantum bits and superposition of states to reduce the convergence time ... by evolving the probabilistic model"; motivated by "heavily constrained problems".
  - The abstract **does not mention a rotation gate or crowding distance**. Table 3's "Rotation gate + superposition-based sampling" and "NSGA-II crowding distance, unmodified" are therefore inferences, not abstract-level facts. (Kumar 2026 cites a different QNSGA-II, by Hua et al., not Guzel.)
- **deng2024moqead.** The abstract matches Table 3: decomposition into single-objective sub-GAPs, each Q-bit string solving one, and an "optimal crossover strategy to limit the randomness of observation operations". Nothing more can be confirmed.
- **chou2022qcsynthesis.**
  - Abstract (OpenAlex/S2): "The entangled local search mechanism further enhances the ability to discover the optimal solutions **on an efficient frontier**". It also mentions compact circuits, "the T-depth can attain an optimal value without ancilla bits", and exhaustive search to prove optimality.
  - **Whether the method is multi-objective cannot be determined from the abstract.** "Efficient frontier" is the economics term for a Pareto front, which suggests some trade-off (GUESS: gate count/cost versus T-depth). It may equally be loose wording for "best-found solutions". There is also an "entangled local search" operator.
  - The full text is needed. **Only an ACM DL / institutional copy would settle it.**
- **li2007hqga, kim2011mqeaps, zhang2012moqeavrp, lu2013apmqea, wang2014powertrain, deng2020gate, hussain2022moqiga:** no full text, so no new information. For zhang and wang, a manual browser download from the Hindawi links above is legal and should be tried before the next revision.

---

## 3. Proposed changes to Tables 3/4 and Sections 4-6 (and echoes in 07/08/09)

### 3.1 Table 3 (`tab:feature-comparison-taxonomy`)

| Row / cell | Currently | Proposed | Evidence |
|---|---|---|---|
| QMEA: Selection | "...external non-dominated archive (no crowding distance)" | Drop "(no crowding distance)" or mark it unconfirmed. A secondary source says QMEA is "based on the NSGA2". | Li & Rudolph CI-228/07 §3. No full text available. |
| QMEA: Operator | Rotation gate toward random archive solutions (cited to kim2009/ryu2014) | Keep, but note that it is documented for the later MQEA, not confirmed for the 2006 QMEA. The QMEA abstract names "interference" among its principles (see claim d). | DMQEA §3; kim2006 abstract |
| QGA for UAV (mousavi): Representation | Not confirmed | "Q-bit string observed to binary (one Q-bit per bit; bit semantics not stated)" | Eq. 11, §3.1 |
| mousavi: Operator | "QEA-inspired leader-follower coalition formation" | "Han-Kim-style rotation gate toward the single best solution; no crossover/mutation (angle not reported)" | Eq. 14, Alg. 1, p.29-30 |
| mousavi: Selection | "Not stated (three objectives...)" | **"Weighted sum of the three objectives, C - η1 ln R - η2 P, with constraint penalty; single best-solution reference (effectively single-objective)"** | Eq. 8, Eq. 12-13, §2.3 |
| Continuous QIEA-MOO (olvera): Operator | "Rotation gate (lookup-table direction, dynamic angle magnitude)" | "QEMEA/QMOEA adaptations: Ry rotation (lookup-table direction, linearly decreasing angle) + X-gate mutation. Proposed SQMEA: **no rotation gate**, Hadamard/X-gate crossover against an archive-assigned reference + H⊗n initialization" | §3.1, §3.3.2, Alg. 6 |
| olvera: Representation | "...decoded to floating-point" | Add: "16 Q-bits per variable; SQMEA measures a single register into integer genes" | §4.2, §3.3.1 |
| olvera: Selection | "NSGA-II-style fast non-dominated sorting + crowding distance" | Add: "+ external crowding-truncated archive (QMOEA, SQMEA)" | Alg. 3-4, p.13151 |
| QNSGA-II (guzel): Operator and Selection | "Rotation gate + superposition-based sampling"; "NSGA-II crowding distance, unmodified" | Mark both as **inferred from the abstract / not confirmed**. The abstract mentions only qubits, superposition and "evolving the probabilistic model". | OpenAlex abstract |
| EAH-QNSGA-II (kumar): Operator | "Adaptive rotation gate + entanglement-driven crossover + post-hoc local search" | "Adaptive rotation gate (tanh-scaled angle toward an unspecified x_best) + entanglement operator coupling **pairs of correlated decision variables** (|00⟩+|11⟩) + classical crossover/mutation + **per-generation** hybrid local search on archive members" | p.5-7, Alg. box p.7 |
| kumar: Selection | "NSGA-II crowding distance, unmodified" | "NSGA-II non-dominated sorting + crowding, **plus an external elitist archive (size 100) pruned by crowding distance**; HLS ranks moves by a weighted sum and accepts by Pareto dominance or crowding gain" | p.6-7 |
| kumar: Domain | "EV charging-station siting (real-world infrastructure)" | Add: "three public charging-session data sets + IEEE 33-bus system" | Table 2 |
| MOQEA (zhang), APMQEA (lu), powertrain (wang), IPOQEA (deng2020), MOQIGA (hussain) | Not confirmed | **No change possible.** Full text not obtained. For zhang/wang, download manually from the OA Hindawi links and re-check. | Section 1 |

### 3.2 Table 4 (`tab:feature-comparison-performance`)

| Row / cell | Currently | Proposed | Evidence |
|---|---|---|---|
| mousavi: Complexity | Not confirmed | "Not reported (only 'a low level of computational complexity' asserted)" | p.35 |
| mousavi: Scalability | "Simulations with large numbers of UAVs" | "8-128 UAVs, 2-24 tasks (Table 4; text says 8-124 / 4-24); single scale per setting, no MOO indicators" | p.27, Table 4 |
| mousavi: Convergence | Not confirmed | "Not reported in full text" | n/a |
| mousavi: Reported performance | "Better than the compared models across scenarios (self-reported)" | "90-97% tasks completed vs NSGA-II 80-92%, distance-based 39-67%, merge-and-split 46-50%; fewer resource violations; pop 200 / 500 iterations; 30 missions, no statistical tests (self-reported)" | Tables 3-4, p.31-32 |
| olvera: Scalability | "Performance ... degrades as the number of decision variables (and hence Q-bits) grows, attributed by the authors to the representation's intrinsic uncertainty" | Soften to: "Authors observe weaker quantum-inspired results on the 10-variable problems (e.g. ZDT3, LZ09_F5) and **theorize** this is due to representation uncertainty growing with Q-bit count; no controlled variable-count sweep" | p.13158 ("We theorize") |
| olvera: Reported performance | "(30 runs, t-tests): no statistically significant difference from NSGA-II" | Keep, but specify: "Welch t-tests at α=0.001 on the 16 per-problem means (pooled across problems), not per problem; baselines NSGA-II real + binary, SMPSO; metrics GD, ε+, Δ, IGD, HV; code on request" | §5 step 3, p.13155, 13162 |
| olvera: Complexity | "...SQMEA uses a single quantum register, requiring fewer qubits..." | OK ("requires fewer qubits", p.13162). Add "no complexity analysis reported" | n/a |
| kumar: Complexity | "...local-search pass ... **applied after the main GA loop rather than during it**" | **Wrong.** HLS runs after *each generation* (Alg. step 10, inside the loop). Authors: comparable to NSGA-II, entanglement linear in population size, 10-15% more runtime than NSGA-II. Also fix the analogy to the case study's post-hoc LAS, which no longer holds. | p.6, p.7, p.15 |
| kumar: Scalability | "Evaluated on a single real-world EV-charging-siting case study" | **Wrong.** "Four data sets (three charging-session data sets + IEEE 33-bus); no size sweep" | Table 2 |
| kumar: Convergence | Not confirmed | "HV-vs-generation plots: faster, more stable convergence than NSGA-II and MOEA/D (self-reported, Fig. 5)" | p.11 |
| kumar: Reported performance | "improved siting trade-offs ... relative to baseline planning approaches; specific metrics not confirmed" | "vs NSGA-II, MOEA/D, QPSO, QJaya, EAQGA: HV 0.77-0.85 vs NSGA-II 0.58-0.61; HV +19-31%, GD -14-22%, spread -11-19%; 30 runs mean±std, **no significance tests**; voltage constraint enforced only for the proposed method; ablation values inconsistent with main tables" | Tables 5-9, p.9-14 |
| QMEA: Complexity | "direct Pareto ranking without NSGA-II's fast non-dominated sort suggests..." | Remove the speculation. A secondary source says QMEA is NSGA-II-based. | Li & Rudolph |

### 3.3 Claims in Sections 4-6 (and echoes)

**(a) "None of the surveyed methods pairs Q-bit with reference-point, SPEA2-style or hypervolume-driven selection"** (04 §selection; 05 closing paragraph; 06 selection paragraph; 08; 09).
- **Holds for all three full texts read.** Olvera, Kumar and Mousavi use HV only as a metric (Olvera, Kumar) or not at all (Mousavi), with no reference points and no SPEA2 strength/density.
- **Caveat 1:** 9 of the 13 rows rest on abstracts, so the claim should say "among the methods whose full text could be checked" or keep its current scoping with a note on the evidence base.
- **Caveat 2 (outside the 13):** Li & Rudolph 2007 cite "Meshoul, Mahdi and Batouche's algorithm **based on SPEA2**" (*A quantum inspired evolutionary framework for multi-objective optimization*, Progress in AI, 2005). That would be a Q-bit + SPEA2 pairing in the wider literature. Secondary, not verified. Worth checking before stating, in 06/08/09, that the paradigm is "not yet adopted" by QIEA-MOO in general.
- **Caveat 3:** DMQEA (ryu2014dmqea, already cited) uses crowding distance as a *secondary objective* in a second non-dominated sort for archive building. This is a novel but still crowding-based mechanism, not HV- or reference-point-based.

**(b) "4 of the 13 don't state how they combine objectives"** (05 ¶ after tables; 06 selection ¶; 06 so-to-mo ¶).
- **mousavi2019uav must leave this group.** Its full text states a **weighted sum** (Eq. 8). It is effectively a single-objective QIGA on a scalarized fitness: it rotates toward one best solution and has no Pareto ranking.
- Updated claim: **3 of 13 (wang2014powertrain, deng2020gate, hussain2022moqiga) remain unknown**, and only because their full texts were not obtained, not because the full texts are silent. The wording "do not say in their abstracts" is accurate. For Mousavi, the hypothetical "which would make the method single-objective in practice" is now **confirmed**.
- Mousavi's "multi-objective" label rests on three criteria folded into one weighted objective, plus an unexplained Pareto-front figure (Fig. 5).
- Suggest also listing Mousavi under "weighted sums" next to li2007hqga in the selection-variety sentence (04 §selection; 05 closing ¶).

**(c) "Only three documented answers to the rotation-gate reference-solution question"** (04 §objectives; 05 ¶ before Table 5; 06 so-to-mo; 09 "only three of the surveyed methods document how they choose it").
- **Wrong as stated.** Full texts add:
  - (4) **Mousavi:** fixed-weight scalarization, so a single global best b (Alg. 1, §3.1).
  - (5) **Olvera, QEMEA adaptation:** binary tournament between two random first-front solutions, keeping the larger crowding distance (§3.1, p.13149).
  - (6) **Olvera, QMOEA/SQMEA:** sort archive and population by the first decision variable and assign archive members block-wise (§3.2, §3.3.2).
- Olvera **compare (5) against (6)** and report (6) better (p.13151). So the 06 sentence **"No method compares choosing the reference by crowding distance, by reference direction, or by hypervolume contribution" is false for crowding distance**. The 06 sentence "The only comparison between alternatives is within the MQEA line" is also false.
- **Kumar** (NSGA-II-hybridized): the full text gives Δθ in terms of f(x_best) - f(x) but **does not define x_best or the scalar f** for three objectives. The 04 statement about NSGA-II hybrids not stating the reference can therefore be upgraded from "could not be confirmed" to **"confirmed absent in Kumar's full text"**. Guzel is still unknown.
- Olvera also explicitly support the survey's thesis that the reference choice is under-specified: "In the literature, there is no clear information of the procedure to select the 'best individual'" (p.13158). This is a citable quote for 06.

**(d) "No MO QIEA has an interference operator"** (04 §operator; 06 operator ¶; 08; 09; 02 entry 2; 07 ~l.849-860).
- **Holds for the three full texts.** Olvera, Kumar and Mousavi have no operator they call interference; Olvera mention Narayanan's interference crossover only historically.
- **Caveat:** the **kim2006qmea abstract claims QMEA employs "uncertainty, superposition, and interference"**. Without the full text it is unknown whether that refers to a distinct operator. GUESS: it names the rotation-gate update, as in Han-Kim's framing. The survey should acknowledge the abstract-level claim rather than ignore it.
- **Related error in 07 (case study, ~l.858-860):** "the Hadamard gate in olvera2023continuous's methods only initializes the population in equal superposition" is **wrong**. SQMEA's crossover applies an H gate to every compared qubit where the individual and its reference agree, during evolution (Alg. 6, p.13151). Li et al.'s original QMOEA also evaluated an H-gate *update* strategy (Olvera §2.3).
- Hence 07's "No surveyed multi-objective QIEA has such an operator" should be softened. SQMEA's H-on-agreeing-bits re-randomizes converged positions every generation, though it is not stagnation-triggered.

**(e) "No MO QIEA on a quantum-computing problem domain" (chou2022qcsynthesis)** (04 §application; 05 intro; 06 application ¶; 08 l.26-28).
- **Unresolved.** The full text was not obtained.
- The abstract's "discover the optimal solutions on an efficient frontier" and "entangled local search" leave open whether Chou et al. optimize a trade-off, for example circuit cost versus T-depth.
- Listing it under single-objective QIEAs (04 §application, 08 l.26) is **an assumption, not a finding**. Suggest either:
  - (i) flag chou2022qcsynthesis explicitly as "objective handling not determinable from the abstract; it refers to an 'efficient frontier'", and phrase (e) as "no QIEA explicitly framed as multi-objective was found"; or
  - (ii) obtain the full text through the user's network or by asking the authors before resubmission.

### 3.4 Other corrections found

1. **06 hybridization ¶ and 05 closing ¶ ("only QIEA-MOO-to-QIEA-MOO comparisons are against the authors' own variants"; Kumar compares against "conventional planning approaches").**
   - Kumar's baselines are NSGA-II, **MOEA/D, quantum-inspired PSO, quantum-inspired Jaya, EAQGA**. That is three independently published quantum-inspired methods, though whether any of them is itself a QIEA-MOO is unclear (EAQGA is not clearly cited).
   - "Conventional planning approaches" comes from Kumar's abstract framing, not from its experiments.
   - Mousavi compares against NSGA-II, merge-and-split and a distance heuristic. Olvera compare against NSGA-II (×2) and SMPSO.
   - The "self-comparative" claim needs rewording: Kumar does compare against other quantum-inspired algorithms, but without significance tests.
2. **06 application ¶ ("one EV-charging-siting case study").** Wrong. Kumar uses four data sets. Mousavi uses five UAV/task scales.
3. **05/06 Olvera variable-count claim** ("surfaces a limitation (degrading performance as the number of decision variables grows)"; 06 representation ¶ "a measurable cost"; 06 scalability ¶; 09 conclusion).
   - The authors' evidence is a cross-problem observation plus a stated *theory*, not a size sweep.
   - Recommend: "the authors observe weaker results on their 10-variable problems and theorize...".
   - Also, the 05 description "30 runs each, with statistical hypothesis testing" should note the tests pool per-problem means across 16 problems at α = 0.001. That is a weak design: non-significance is unsurprising with n = 16 heterogeneous means. Presenting it as "the more rigorous alternative" (06 benchmarking ¶) should be tempered.
4. **04 §hybridization, "three most recent methods ... outer non-dominated-sorting-plus-crowding-distance loop left otherwise intact".**
   - Kumar adds an external archive and per-generation local search with weighted-sum move scoring.
   - Olvera's SQMEA adds an archive and replaces the rotation gate with an H/X crossover.
   - "Otherwise intact" is roughly right for selection only.
5. **04 §operator / 06 operator ¶, "entanglement-driven crossover operator that couples pairs of individuals".** Wrong. It couples pairs of correlated decision variables (sites) within the Q-bit string.
6. **04 §operator, "every method ... rotation gate".** SQMEA, Olvera's proposed method, uses no rotation gate. That is a counterexample to "rotation-gate-plus-one-bolt-on throughout" (08 l.83-84) and to "Q-bit chromosome plus rotation gate on both sides" (05 ¶ before Table 5).
7. **Bib comment for kumar2026eahqnsga2** says "author list may be incomplete". The entry's five authors match the full text, so only the stale comment needs updating. Bib not edited, per instructions.


---

## 4. Added later on 2026-11-18: the two Hindawi papers (user-downloaded)

Page numbers are the article's own (pp. 1-19 for Zhang, 1-11 for Wang). Text extracted with `pdftotext` into `fulltexts/zhang2012moqeavrp.txt`, `fulltexts/wang2014powertrain.txt` (layout), `fulltexts/zhang.raw.txt` and `fulltexts/wang.raw.txt` (raw).

### 4.1 zhang2012moqeavrp: Zhang, Wang, Zhao, Cattani, Math. Probl. Eng. 2012:879614 (19 pp.) [FT]

| Field | Finding (location) |
|---|---|
| Representation / decoding | Q-bit string of rL Q-bits, with r = ceil(log2 L) Q-bits per customer (Sec. 3.3, p. 9). Observation gives a binary string, which is converted to integers. These are used as **random keys** to sort the customers into a permutation, with ties broken by order of appearance (Sec. 3.4, p. 10). "Route first, cluster second": a new vehicle is dispatched when the time window or capacity cannot be met (p. 10). Note: the observation rule is written as bit = 1 if \|alpha_i\|^2 > eta (p. 10), which inverts Han-Kim's convention (\|beta\|^2 = P(1)). It is immaterial to the method. |
| Q-bit update and reference | Han-Kim lookup-table rotation gate (Table 1, p. 10; Eq. 3.6). **Reference: "a non-dominated solution is randomly selected as the current objective solution from the non-dominated solution set"** (Sec. 3.5, p. 10). This is the same answer as the QMEA/MQEA archive draw. |
| Rotation angle | **Adaptive by crowding: theta = 0.5 s pi / n**, where n is the extrusion coefficient (number of individuals in the grid cell) and s is in (0,1). The angle is large in sparse cells and small in crowded ones (Eq. 3.7, p. 11). s = 0.2 was chosen by a parameter study (Tables 2-3, p. 11; Sec. 4.2, p. 15). |
| Other quantum-inspired operators | **None.** No interference, H, NOT or H_eps. Step 8 copies the Q-bit individuals that correspond to archive members over randomly chosen individuals of Q(t) (p. 13; the flowchart says "reproduce the Q-bit population corresponding O(t) to Q(t)"). This is a migration-like elitist replacement. |
| Objective handling | **Pareto.** Two objectives: minimize customer non-satisfaction (Eq. 2.4) and minimize total cost (travel + fixed vehicle + waiting, Eq. 2.5). The authors explicitly reject weighted sums (p. 2). The non-dominated set is built with "Challenge Cup" rules (Sec. 3.1, p. 7). |
| Selection and archive | External archive O(t) of fixed size m (value not reported). It is updated by dominance (Step 5). If smaller than m it is filled at random from NDset(t); if larger, it is truncated by a **self-adaptive grid** that deletes a random member of the most crowded cell. The number of cells per dimension is rescaled each generation by the ratio of the first generation's front range to the current one (Eq. 3.1-3.3, pp. 7-9; Step 6, p. 13). PAES and PESA are cited as the grid's origin (p. 7). |
| Reference-point / HV / SPEA2 selection | None. |
| Constraint handling | Capacity, depot-capacity, single-visit and time-window constraints are in the MILP model (Eq. 2.6-2.12, pp. 5-7). Capacity and time windows are enforced **constructively in decoding** (a new vehicle starts when the next customer cannot be served). Other constraint handling is not reported. |
| Benchmarks / application | Multi-depot VRP with time windows benchmark library (pr01: 48 customers and 4 depots; pr02: 96 customers and 4 depots; pr07: 72 customers and 6 depots). Desired service times were generated at random from the given windows (Eq. 4.1, p. 14). |
| Baselines | **One:** HMOEA (GA + PFIH + lambda-interchange local search, using Challenge Cup), on pr02 and pr07. Only the least-cost solution of each method is compared (Table 7, Sec. 4.4, pp. 16-17). |
| Metrics | No multi-objective indicator. Reports the Pareto set points for pr01 (p. 16, Fig. 7) and the vehicle number, non-satisfaction and cost of the least-cost solution. |
| Population / budget / termination | Population 30, 2000 iterations (p. 16). The archive size m is not reported. |
| Statistical tests / runs | Not reported. The number of runs is not stated, so these are apparently single runs (GUESS). |
| Code | Java (p. 16). Code availability is not reported. |

### 4.2 wang2014powertrain: Wang and Sun, Discrete Dyn. Nat. Soc. 2014:956521 (11 pp.) [FT]

| Field | Finding (location) |
|---|---|
| Representation / decoding | Q-bit amplitudes (Eq. 10-12, Sec. 11, pp. 5-6). There are eleven continuous design variables: planetary-gear ratio k, final ratio i0, rated and peak powers of motors A and B, rated and maximum speeds, and battery capacity C (Eq. 13, Sec. 12, p. 6). The flowchart has "assign real value to each [pixel] encoded in population" (Fig. 2, p. 6; "pixel" appears to be leftover wording). **The number of Q-bits per variable and the decoding are not reported.** |
| Q-bit update and reference | "Quantum revolving door update populations" (the rotation gate) and "select the best individual as next-generation evolutionary goals" (Fig. 2, p. 6). The reference is therefore **the single best individual under the scalar weighted fitness**. The rotation angle and lookup table are not reported. |
| Other quantum-inspired operators | Figure 2 (p. 6) has a step **"Perform quantum interference"** between evaluating Q(t0) and evaluating Q(t). The text never defines or describes it. Narayanan (1996) is mentioned only historically (p. 5). No H, NOT or H_eps is described. |
| Objective handling | **Weighted sum, explicitly single-objective:** "In order to convert the dual-objective optimization of dynamic and economic performances into a single objective optimization, the dynamic function and the economy function were weighted and then summed up", with each objective normalized by its design target (Sec. 13, Eq. 15, p. 7). The objectives are 0-100 km/h acceleration time f1 (Sec. 10.1) and NEDC driving range f2 (Sec. 10.2, p. 5). The weights omega1 and omega2 are > 0, but **their values are not reported**. The abstract nevertheless claims "good global optimization capability and convergence in dealing with multiobjective ... optimization". |
| Selection and archive | No Pareto ranking and no archive. The best individual is recorded each generation (Fig. 2). |
| Reference-point / HV / SPEA2 selection | None. |
| Constraint handling | Constraints in Eq. 14 (p. 7): total motor power <= P_total, acceleration time <= 13 s, range >= 120 km, \|dSOC\| <= 0.02, \|dE_bat\| <= 0.2 kWh. **How they are enforced is not reported.** |
| Benchmarks / application | A single dual-motor EV powertrain design. Each evaluation is a Matlab/Simulink + AVL-Cruise co-simulation over the NEDC cycle (Sec. 14.1, p. 7; Figs. 3-4). |
| Baselines | **No algorithm baseline.** The optimized design is compared with the preliminary (hand-matched) design (Table 5, Sec. 14.3, pp. 7-8) and with a conventional single-speed EV (the 15.6% figure in the abstract). |
| Metrics | Design outcomes: acceleration time -0.21 s, maximum speed +14.1 km/h, energy -8.21%, range +8.81% (p. 8), and one convergence curve of the scalar fitness (Fig. 5). |
| Population / budget / termination | Population 100, maximum 400 iterations; "after 400 iterations, the optimal objective value tended to remain the same" (Sec. 14.2, p. 7). |
| Statistical tests / runs | None. A single run (GUESS: only one convergence curve and one result table are shown). |
| Code | Not reported. |

### 4.3 Consequences applied to the manuscript (same day)

- **Evidence base:** 5 of the 13 methods are now read in full, so "ten of the 13 from abstracts" becomes "eight" in Secs. 4, 5 and 6.
- **Objective handling (Table `tab:objective-handling`):**
  - Zhang moves from Abs to FT. Pareto, unchanged.
  - Wang moves from Unknown to **weighted sum, "No"** (FT).
  - New counts: Pareto 7, decomposition 1, hybrid 1, **weighted aggregation 2** (Mousavi, Wang), **unknown 2** (deng2020gate, hussain2022moqiga).
  - Every "three methods do not state" becomes "two", in Secs. 4.4, 5, 6.1, 6.2, 9 and the abstract. The abstract now says "two ... do not state ..., two aggregate them into a fixed weighted sum".
- **Rotation reference:** still **six distinct documented answers**. Zhang adds a second documented instance of the random-archive answer, and Wang a second instance of the fixed-weighted-sum single-best answer. Still **two comparisons** (Kim; Olvera). Zhang's crowding-adaptive angle is described in Sec. 4.3 (operator) and in Sec. 6.2 (convergence).
- **Claim (a), reference-point / SPEA2 / HV selection:** still holds for all five full texts.
- **Claim (d), interference:** Wang *names* an interference step without defining it. Sec. 4.3, Sec. 6.1, the microgrid scenario (Sec. 7) and Sec. 8.2 now say that two surveyed methods (kim2006qmea in its abstract, wang2014powertrain in its flowchart) name interference without defining it, and that no multi-objective method defines one.
- **Tables 3/4:** both rows are filled from the full text (see above).
- **Sec. 5:** the "self-comparative" paragraph now notes Zhang's least-cost-only comparison and Wang's lack of any algorithm baseline.
- **Sec. 4.2:** Zhang's random-key permutation decoding is added, and Wang's unreported decoding is noted.
