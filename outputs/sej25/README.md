# SEJ 2025 vs Ladrillo's Antarctic module (DAIS): product folder

Work on whether the 2025 ice-sheet structured expert judgement (Kopp et al., Zenodo 10.5281/zenodo.23543612)
can constrain Ladrillo's DAIS jointly with the observational calibration (Marcus 2026-11-29: the SEJ is to inform
the full model in addition to the observations; a snowfall-gain degree of freedom is in scope). Not for the AGU poster.

## Pieces (shared prefix `sej25_`)
| piece | path |
|---|---|
| downloaded SEJ samples + format notes | `data/sej2025/README.md` (CSV ignored by git; md5 there) |
| SEJ marginals and dependence | `python/sej25_marginals.py` → `sej25_marginals.csv`, `sej25_dependence.csv` |
| test 1 driver (reachability) | `julia/sej25_reach.jl` → `sej25_reach_draws.csv` (110 MB, ignored; regenerable) |
| test 1 summary | `python/sej25_reach_summary.py` → `sej25_reach_summary.csv`, `_tails.csv`, `_process.csv` |
| shared scenario paths, REF_YEAR, channels | `julia/sej25_common.jl` |
| test 2a candidates | `julia/sej25_lamtc.jl` → `sej25_lamtc_cands{,_n500k40,_n125k160}.csv` (ignored; regenerable) |
| test 2a inversion + its gate | `python/sej25_pi_lamtc.py` → `sej25_pi_{fit,params}.csv` (+ `pi_n500k40/`, `pi_n125k160/`); `python/test_sej25_ipf.py` |
| questions for Bob Kopp | `notes/sej25_questions_for_bob_2026-11-29.md` |
| test 2b component (finite reservoir R0, lagged onset tau) + its gates | `julia/antarctic_icesheet_resv_component.jl`; `julia/sej25_resv_gate.jl` |
| test 2b candidates (four arms on shared draws) | `julia/sej25_resv.jl` → `sej25_resv_cands_n125k480_c*of6.csv` (ignored; regenerable) |
| test 2b inversion | `python/sej25_pi_resv.py` → `pi_resv_n125k480/sej25_pi_{fit,params}.csv` (+ weights, ignored) |
| exact-feasibility check (LP), tests 2a and 2b | `python/sej25_lp_feasibility.py` → `pi_resv_n125k480/sej25_lp_feasibility.csv` |
| test G1 driver (Greenland reachability) | `julia/sej25_gis_reach.jl` → `sej25_gis_reach_draws_*.csv` (ignored; regenerable) |
| test G1 summary | `python/sej25_gis_reach_summary.py` → `sej25_gis_reach_{summary,sep,joint,tails}.csv` |
| G1 check against the SSP projections | `julia/sej25_gis_ssp_check.jl` → `sej25_gis_ssp_check.csv` |
| SEJ Greenland gain draws by process | `python/sej25_gis_gain_decomp.py` → `sej25_gis_gain_decomp.csv` |
| SEJ Antarctic gain draws by sheet and process | `python/sej25_ais_gain_decomp.py` → `sej25_ais_gain_decomp.csv` |
| SEJ preprint, expert answers, temporal-correlation inputs | `data/sej2025/preprint/`, `data/sej2025/expert_panels/`, `data/sej2025/temporal_correlation/` (notes in `data/sej2025/README.md`) |
| LP at the elicited 5 / 50 / 95 only | `python/sej25_lp_elicited.py` → `pi_resv_n125k480/sej25_lp_elicited.csv`, `log_sej25_lp_elicited.txt` |
| within-cell dependence vs the preprint's Table S9 | `python/sej25_dependence_vs_s9.py` → `sej25_dependence_vs_s9.csv` |
| DAIS cross-horizon correlation vs the FACTS2 coupling (Table S12) | `python/sej25_temporal_corr.py` → `sej25_temporal_corr.csv` |
| FACTS2 module's coupled file vs Zenodo, Table S12 and the rebuild | `python/sej25_coupled_file_check.py` → `sej25_coupled_file_check.csv` (mutation run: `mutation_sej25_coupled_file_check.csv`) |
| why its 5 °C Antarctic total misses the rebuild | `python/sej25_coupled_ais_decomp.py` → `sej25_coupled_ais_decomp.csv` |
| Monte Carlo tails vs the classical model's intrinsic range | `python/sej25_overshoot_check.py` → `sej25_overshoot_check.csv`, `log_sej25_overshoot_check.txt` |
| quarantined runs | `outputs/quarantine/20261129_sej25_wide_kappa_level/`, `outputs/quarantine/20261129b_sej25_reference_year/`, `outputs/quarantine/20261130_sej25_overshoot_missing_code/` |

## Test 1 (2026-11-29): which SEJ values can DAIS produce?
Three ensembles on the SEJ's three GSAT paths (FaIR ssp245 mean to 2020, then 2.0 / 3.5 / 5.0 °C in 2100, flat to 2300):
L27 (2,000 draws), the AIS priors as coded in the L27 calibration (10,000), and a wide design (10,000: λ log-uniform
1e-3–0.2 m/yr, T_crit −18 to −12 °C, κ 0–0.15 /K at fixed present-day precipitation). "Record" = AIS 1979–2023
within ±3σ of IMBIE 2026 (1.328 ± 0.14 cm), a crude screen. AIS in mm SLE relative to 2005 on both sides (the SEJ's
zero, from its elicitation instrument; a first run used 2000 and is quarantined, ~1 mm difference). Every output was
run twice and is byte-identical.

- **The SEJ's net-gain tail is out of reach once the record is imposed.** DAIS can gain ice (prior, unscreened:
  P(AIS < 0 at 2100, 2 °C) 0.24 vs the SEJ's 0.355), but those draws gain ice today: their 1979–2023 change has a
  median z of −70 against IMBIE, and P(gain) stays 0.14–0.15 even within ±20σ. Under the ±3σ screen, 29–41 % of the
  SEJ's 2 °C / 2100 distribution lies below every DAIS draw (L27 0.41, prior 0.35, wide 0.29).
- **Snowfall sensitivity does not close it.** In the wide design, record-passing draws with κ 0.085–0.15 /K (above the
  prior's bound) reach net gains of at most 39 mm by 2100 (SEJ 5th percentile −271 mm); no record-passing draw falls
  below the SEJ's 5th percentile in any scenario × year. DAIS's median gross accumulation already rises more with
  warming than the SEJ's: L27 2 → 5 °C +13 % by 2300 (−1331 → −1509 mm) vs the SEJ's +7 % (−1772 → −1904).
- **The upper tail needs λ above the paleo range.** At 5 °C, 16–18 % of the SEJ's 2200 / 2300 distribution lies above
  every record-passing L27 draw, and 7 % above every wide draw with λ and T_crit inside the paleo range. Of the
  record-passing wide draws above the SEJ's 95th percentile at 5 °C / 2300, the 5th–50th percentile of λ is
  0.047–0.103 m/yr, against a paleo maximum of 0.029.
- **The middle disagrees in the other direction.** L27's medians are 48 / 298 / 491 mm at 2100 (2 / 3.5 / 5 °C) vs the
  SEJ's 74 / 142 / 177: L27 is lower at 2 °C and 2.1–2.8× higher at 3.5–5 °C, because the paleo threshold fires
  near 2.6 °C global with λ ≈ 1 cm/yr. The difference of medians between 5 and 2 °C at 2100 is 443 mm in L27 and
  102 mm in the SEJ (a difference of medians: the SEJ file carries no per-draw link between scenarios).
- OHC for the idealised paths moves L27's AIS by < 2 % (swap test). Four wide draws (λ ≈ 0.18–0.20, T_crit < −17)
  exhaust the ice sheet and fail; they would fail the record screen anyway.

## Test 2a (2026-11-29): what (λ, T_crit) does the SEJ imply, given everything else L27 fixed?
Each L27 row was paired with box candidates (λ log-uniform 1e-3–0.2 m/yr, T_crit −18 to −12 °C) and run on the SEJ
paths; candidates whose fast dynamics fires by 2025 are dropped, as products drop them. Probabilistic inversion by
IPF (`python/sej25_pi_lamtc.py`; synthetic gate `python/test_sej25_ipf.py` passes and both its mutations fail) puts
the SEJ's 5 / 20 / 25 / 25 / 20 / 5 % quantile masses into each scenario × year cell, starting from equal weights on
the box. The SEJ is first cut at the lowest value the candidates reach (12–40 % of each cell, the part the record
rules out, as in test 1). `lt_only` keeps every L27 row at equal total weight, so only λ and T_crit move and the
observational fit is untouched; `joint` also reweights rows. Three candidate densities (2000 rows × 10, 500 × 40,
125 × 160; each run twice, byte-identical).
- **The implied pair is stable across densities and variants** (excluding the unconverged 10-per-row `lt_only` fit).
  Onset expressed in global warming, g_crit = (T_crit − T_ANT0) / amp: P(g_crit < 2 °C) 0.67–0.75 (0.74–0.75 at the
  densest) vs 0.09–0.13 for L27's paleo pairs; median 1.83–1.84 °C vs 2.62–2.65. λ: median 0.008–0.011 m/yr (paleo
  0.0097), 95th percentile 0.073–0.086 (paleo 0.015–0.017); 22–26 % of the weight above the paleo maximum (0.029). In DAIS's form, the SEJ's substantial loss under 2 °C with a weak scenario
  dependence at 2100 can only come from an onset crossed soon after 2025 on every path, with a wider spread of rates.
- **λ and T_crit alone can fit 2100 and 2300.** With the 2200 cells held out, the `lt_only` fit's worst bin error
  falls with candidate density (0.29 → 0.053 → 0.017 at 10 / 40 / 160 per row) and is 0.002–0.016 in the fitted cells
  at 160 per row. The
  `joint` variant converges at every density but on an effective ~60 rows, which differ from L27 as a whole by
  < 0.5 sd in every parameter (a sampling concentration, not a preference for other physics).
- **The 2200 held-out check passes at 2 and 3.5 °C and fails at 5 °C.** Fitted on 2100 and 2300, the weighted
  ensemble predicts the SEJ's 2200 distribution to a bin error of 0.001–0.057 at 2 and 3.5 °C, but 0.15–0.19 at 5 °C,
  in every fit except the unconverged 10-per-row `lt_only` one. The SEJ's 5 °C upper tail slows after 2200 (75th percentile +2.56 m over 2100–2200, +1.67 m over
  2200–2300); DAIS's fast dynamics is a constant rate once it starts, so it cannot. That cell is also what keeps the
  all-cells `lt_only` fit from converging (worst bin 0.054 at 160 per row). A structural limit on response timing,
  not sampling.

**Revised 2026-11-29 after test 2b (the two statements above that it changes; the parameter findings stand and
replicate):**
- *"λ and T_crit alone can fit 2100 and 2300"* holds to a bin error of about 0.02, not exactly. An exact linear-programme
  check (`python/sej25_lp_feasibility.py`) finds no exact `lt_only` fit of the 2100 + 2300 cells on test 2a's densest
  candidates (minimum total misplacement 0.068) or on an independent draw at three times the density (0.10). Test 2a's
  `joint` fits converged exactly; the independent draw's do not (0.10), so that convergence depended on the draw.
- *"A structural limit on response timing"* is withdrawn. Stock DAIS matches all three 5 °C cells exactly, 2200
  included, with the L27 rows at equal weight: at this bin resolution the SEJ's 5 °C distributions are a reweighting
  of constant-rate draws. The 5 °C / 2200 miss is a failure to PREDICT 2200 from 2100 and 2300 (the minimum-information
  weights), so the 2200 cells carry information of their own. The conflict that does stop an exact fit is across
  warming levels: the 2 °C cells together with 5 °C / 2300 (every single-scenario subset fits exactly).
- The implied (λ, T_crit) replicate on the independent draw (test 2b control arm, 480 per row): P(g_crit < 2 °C)
  0.73–0.74, median onset 1.81–1.84 °C, λ median 0.010, 95th percentile 0.065–0.081 m/yr.

## Test 2b (2026-11-29, PRE-REGISTERED before the run): can a finite reservoir or a lagged onset fix the 5 °C timing?
**Why.** In test 2a's held-out fit (125 rows × 160) every DAIS draw at 5 °C reaches 50–51.5 % of its 2100–2300 rise
by 2200, because the fast-dynamics rate is constant after onset. The SEJ's 5th and 25th percentiles reach about 36 %,
its 75th and 95th about 58 %. Most of the missing weight is between the SEJ's 5th and 25th percentiles at 2200 (0.044
against 0.20); the bins above the median are short by less (0.151 against 0.20 in the 75–95 bin).
**Terms** (`antarctic_icesheet_resv_component.jl`, a flagged fork of the magdep component): a finite reservoir R0,
rate λ(1 − F/R0), which makes post-onset paths concave; and a first-order lag τ on the onset trigger, which lets onset
come after GMST stops rising in 2100 and makes those paths convex. R0 = ∞ and τ = 0 reproduce stock DAIS bit for bit
(gate `[IDENT]`, 96/96 runs incl. 86 firing; mutations R0 = 1e6 and τ = 20 yr fail it; the two closed forms hold to
1e-14 and fail under mutation; 1850–2025 unchanged for draws that do not fire by 2025).
**Design.** 125 L27 rows × 480 box candidates (λ logU 1e-3–0.2 m/yr, T_crit U −18 to −12 °C, R0 logU 0.3–50 m SLE,
τ logU 3–300 yr; seed 20261201), each run in four arms on the same draws: control (stock), resv, lag, both. Inversion
as in test 2a, per arm, with the SEJ truncated and binned identically in every arm. Choices made here, open: the
reservoir is drawn down only by the fast-dynamics term; the lag smooths the surface-temperature trigger (the ocean
temperature inputs on the SEJ paths are SSP stand-ins); the R0 and τ boxes; the term still switches off below T_crit.
**Predictions (from the bin diagnosis above):**
1. Control reproduces test 2a: held-out 5 °C / 2200 worst bin error ≥ 0.15, the 5–25 % bin under-filled.
2. Resv alone improves the upper bins but leaves the 5–25 % bin below 0.10 (of 0.20): concave paths cannot put a draw
   low at 2200 that is not also low at 2300.
3. Lag fills the 5–25 % bin. Whether it also fixes the upper bins is open.
**Success line (per arm, `lt_only_heldout2200`, same candidate set):** the worst bin error over all three 2200 cells is
at most the larger of the control's held-out 2200 errors at 2 and 3.5 °C (an ordering between measured quantities; no
invented tolerance). The verdict must hold at half the density (candidates k ≤ 240 of the same run).

### Test 2b results (2026-11-29)
Candidates `sej25_resv.jl @ bdd4e54` (125 rows × 480, 0 failed runs; 10,262 of 60,000 dropped for firing by 2025 in
control and resv, 3,972 in lag and both); inversion `sej25_pi_resv.py` (rerun identical in every value; the provenance differs only in the commit, which moved between runs); `[ARMS]` integrity check passes (10,885
never-firing candidates identical in all arms to 0 mm).

**Pre-registered test: every arm fails, at both densities.** Worst held-out 2200 bin error (`lt_only_heldout2200`;
line = 0.020, the control's larger error at 2 and 3.5 °C):

| arm | 2 °C | 3.5 °C | 5 °C | 5 °C / 2200 bin masses (target .05 .20 .25 .25 .20 .05) | half density, worst |
|---|---|---|---|---|---|
| control | 0.015 | 0.020 | 0.166 | .039 .045 .416 .322 .135 .044 | 0.167 |
| resv | 0.027 | 0.034 | 0.181 | .038 .030 .431 .265 .173 .064 | 0.173 |
| lag | 0.034 | 0.068 | 0.124 | .038 .140 .363 .339 .076 .043 | 0.124 |
| both | 0.031 | 0.063 | 0.114 | .038 .111 .364 .321 .125 .041 | 0.122 |

Predictions: (1) held (control 0.166, 5–25 % bin 0.045); (2) held (the reservoir moves the upper bins toward target,
0.265 and 0.173, and leaves the 5–25 % bin at 0.030); (3) partly (the lag raises the 5–25 % bin to 0.140 but empties
the 75–95 % bin, and it worsens the 3.5 °C prediction to 0.068). The fitted (2100, 2300) cells end at 0.02–0.025 in
every arm. Weighted parameters: reservoir R0 median 13–14 m (box median 3.9 m; 5th percentile 1.5–1.7 m); lag τ
median 23 yr (box 35), 95th percentile 195 yr (box 242); in `both`, R0 median about 10 m and τ 25–33 yr.

**Post hoc, not pre-registered: exact feasibility (LP).** Added because the inversion stalled at about the same
residual in every arm. Minimum total misplaced probability mass (counted twice: short + over), `joint` / `lt_only`:

| candidates | all 9 cells | 2100 + 2300 | all but 2 °C / 2100 | 5 °C cells | 3.5 + 5 °C | 2 °C cells | 2 °C cells + 5 °C / 2300 |
|---|---|---|---|---|---|---|---|
| 2b control (stock) | 0.10 / 0.10 | 0.10 / 0.10 | 0 / 0.052 | 0 / 0 | 0 / 0 | 0 / 0 | 0.10 / 0.10 |
| 2b resv | 0.10 / 0.34 | 0.10 / 0.10 | 0.10 / 0.26 | 0 / 0 | 0 / 0 | 0 / 0 | 0.10 / 0.10 |
| 2b lag | 0.10 / 0.10 | 0.10 / 0.10 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0.10 / 0.10 |
| 2b both | 0 / 0.084 | 0 / 0.084 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0.084 |
| 2a n125k160 (stock) | 0 / 0.31 | 0 / 0.068 | | | | | |

(Negative control built in: removing every candidate in one bin of mass 0.05 gives 0.10. Run twice, byte-identical.)
- **The SEJ's 5 °C time profile does not need a new term.** Stock DAIS fits all three 5 °C cells exactly with rows at
  equal weight. The held-out miss is a prediction failure: 2100 and 2300 do not determine 2200, so a calibration must
  target all three horizons.
- **What stops stock DAIS fitting all nine cells is the warming dependence.** Each warming level alone fits exactly;
  the 2 °C cells together with 5 °C / 2300 do not. In DAIS one (λ, T_crit) per draw sets the response at every warming
  level, and the SEJ's scenario dependence is weak (test 1: difference of medians at 2100 of 102 mm against L27's 443).
  The misplaced mass is about 0.05 of probability.
- **Reservoir + lag removes that conflict** when rows may be reweighted (exact on all nine cells), not with rows at
  equal weight (0.084). The reservoir alone, with R0 drawn per candidate from the box, fits worse than the control,
  because the arms are alternatives on shared draws and not nested.
- **For pulse work:** the SEJ file has independent marginals per year and per scenario, so it does not constrain
  per-draw timing. Whether a pulse shifts an onset date or depletes a reservoir has to come from structure or from
  the experts (Bob list 12a, revised).

## Test G1 (2026-11-29, Greenland): which SEJ Greenland values can Ladrillo's Greenland module produce?
The Greenland analogue of test 1 (Marcus 11-29: "run the Greenland reachability test"). Driver
`julia/sej25_gis_reach.jl` → `sej25_gis_reach_draws_*.csv` (ignored; regenerable); summary
`python/sej25_gis_reach_summary.py`. Same SEJ paths, reference year and units as test 1 (GrIS net, mm SLE rel 2005).
- **Ensembles:** L27 (2,000 draws) and the Greenland priors as coded in the L27 calibration (10,000; truncated normals,
  `gis_slow_w` flat, the `--gis-ordered` wedge by rejection), each with the volume tap OFF and as SHIPPED (onset 4.69 K,
  V 5.64 m, τ 800 yr); and `tapwide` (10,000): L27 rows with the tap drawn from a design box (onset U(1.5, 5.0) K
  global, V U(0.25, 7.42) m, τ log-U(100, 5000) yr), in the shipped form (2-stage cascade, whole sheet, ramp 1 K).
  Seed 20261130.
- **Record screen:** Greenland Dec 1978 → Dec 2023 within ±3σ of IMBIE 2026 (1.816 cm, σ 0.13 cm = IMBIE's cumulative
  uncertainty at 2023; `data/observations/raw/imbie2026/imbie3_greenland_mm_partitioned.csv`). Crude, as in test 1.
- **Comparison on the net only.** The SEJ's A / R / D are gross fluxes; the module's fast / slow channels are loss
  anomalies, so a process comparison needs a baseline-balance convention (not chosen here). Fast / slow / tap are recorded.
- **Expectations, written after the 20-draw smoke run and before the full run.** The smoke showed L27 (tap off) at
  62 / 104 / 123 mm at 2 °C (2100 / 2200 / 2300) against the SEJ's medians 155 / 350 / 651, and the shipped tap inert
  at 2 and 3.5 °C. E1: no record-passing draw has a cumulative net loss below zero after 2005 at any horizon (all
  module parameters are non-negative and the paths never cool), so the SEJ's 5–13 % net-gain mass lies below every draw.
  E2: under the record screen, more than a quarter of the SEJ's 2 °C / 2100 distribution lies above every prior draw.
  E3: reaching the SEJ's 2 °C / 2300 median needs a tap onset below 2 °C (only those can fire on that path).
  E4: few or no design draws sit inside the SEJ's 25–75 % range at 2300 in all three scenarios at once.
- **Results** (`sej25_gis_reach_{summary,sep,joint,tails}.csv`; 102,000 runs, none failed, 3.5 min on 4 local processes;
  record screen passes 1,982 of 2,000 L27 draws, 1,207 of 10,000 prior draws, 9,910 of 10,000 design draws; a full rerun gave byte-identical draws files and summaries).
  - **E1 holds.** No draw in any ensemble, screened or not, has a cumulative net below zero at any horizon. The SEJ's
    net-gain mass (P 0.05–0.13) lies below every draw; with the small positive values below the minimum, 8–18 % of each
    SEJ cell lies below every L27 draw.
  - **At 2100 the gap comes from the record (E2 holds).** L27 at 2 °C: medians 62 / 107 / 133 mm (2100 / 2200 / 2300)
    against the SEJ's 155 / 350 / 651; 73 / 72 / 76 % of the SEJ lies above every L27 draw (55–76 % over all nine cells, tap off).
    The shipped tap only changes 5 °C after 2100 (2300: 318 → 479 mm, SEJ 1180). Unscreened, the prior reaches the
    SEJ's 2100 middle (1.7 % of the 2 °C / 2100 SEJ above every draw), but each of the 1,580 prior draws reaching its
    median loses at least 4.3 cm over 1979–2023 (5–95 %: 5.4–13.2) against IMBIE's 1.82 ± 0.13. Record-screened, 73 % lies
    above every prior draw. Context: the instrument's Greenland baseline rates (650 / −500 / −470 Gt/yr) imply a net
    loss of 0.88 mm/yr, against IMBIE 2026's 0.69 mm/yr over 2005–2023; L27's 2005–2100 mean at 2 °C is 0.65 mm/yr.
  - **A low, fast tap reaches the SEJ (E3 holds).** Every design draw above the SEJ's 2 °C / 2300 median has an onset
    ≤ 1.89 K; above its 2 °C / 2100 median, onset ≤ 1.79 K and τ ≤ 221 yr. 222 design draws (2.2 %) sit inside the SEJ's
    25–75 % range at 2300 in all three scenarios at once (E4: few): onset 1.51–1.82 K (5–95 %), V 0.7–7.1 m (median 3.3),
    τ 157–1234 yr (median 608), ψ = 100 V/τ 0.29–0.91 cm/yr (median 0.57; shipped cell 0.71). Their onsets crowd the
    design floor (1.5 K, chosen to keep the tap out of the record), so the box edge bounds them from below.
  - **Warming dependence.** SEJ median ratio 5 °C / 2 °C: 1.52 / 2.15 / 1.81 at 2100 / 2200 / 2300. L27: 1.98 / 2.43 /
    2.39 with the tap off and 1.98 / 2.88 / 3.60 with the shipped tap; per draw, L27's 5–95 % range at 2100 (1.71–2.28)
    excludes 1.52. The shipped tap moves the 2300 ratio away from the SEJ's.
  - **Time profile.** At 2 °C, L27 adds 26 mm over 2200–2300 (median) and the SEJ 301 mm: on a flat path the module's
    commitment is nearly reached by 2200, while the experts' median keeps losing about 3 mm/yr.

## Test G1 checked, and the SEJ's Greenland gain draws by process (2026-11-30)
Marcus 11-30 asked (a) to double-check G1's medians, since the module was built to match the literature, and (b) whether
a snowfall term could give the module the SEJ's future net gain.

**(a) The check.** Three parts, all agree with G1.
- **SEJ side.** Recomputed from the raw file: the Greenland net equals A + R + D to within 15 mm (3 significant figures) in
  every cell; 2 °C medians 155 / 350 / 651 mm. The SEJ's zero is 2005, treated as the 1995–2014 mean (instrument p. 7);
  in IMBIE 2026 the two differ by 0.08 cm, and 2005 → 2015 adds 0.78 cm.
- **Model side** (`julia/sej25_gis_ssp_check.jl` → `sej25_gis_ssp_check.csv`; same 2,000 L27 draws and code path as G1,
  151 s). The SEJ rows reproduce G1 to the digit. On the FaIR mean SSP files the same code gives 6.40 / 7.49 / 10.06 cm at
  2100 (ssp126 / 245 / 585, rel 1995–2014), against the paper's joint arm 6.23 / 7.31 / 9.84
  (`outputs/ladrillo_model_comparison_L27.csv`); at 2300 12.3 / 19.2 / 86.5 cm (shipped tap) against 11.7 / 17.9 / 79.4.
  FaIR ssp126 holds 1.8–1.9 °C to 2300, so it is the closest standard scenario to the SEJ's 2 °C path: L27 gives 64 / 101 /
  123 mm on it against 62 / 107 / 133 on the SEJ path. L27's 5–95 % at 2 °C / 2100 is 50–72 mm.
- **Literature** (medians, cm, 2100 rel 1995–2014; FACTS rows on the shared FaIR 2.2.4 calib 1.6.0 driver; the
  benchmark's `_fixed/literature_rows.csv`):

  | | ssp126 | ssp245 | ssp585 |
  |---|---|---|---|
  | L27 (joint arm) | 6.2 | 7.3 | 9.8 |
  | FACTS FittedISMIP | 8.3 | 9.6 | 12.2 |
  | FACTS emuGrIS | 6.4 | 8.1 | 11.7 |
  | MAGICC-SLR (Nauels 2025) | 6.4 | 9.3 | 13.5 |
  | FACTS bamber19 (SEJ, Bamber et al. 2019) | 13.8 | 14.5 | 17.2 |

  SEJ 2025 at 2100: 15.5 / 16.1 / 23.5 cm at 2 / 3.5 / 5 °C. PROTECT (Goelzer et al. 2025, rel 2015, add 0.78 cm for
  rel 2005): SSP1-2.6 3.2 / 7.1 / 9.8 cm at 2100 / 2200 / 2300, SSP2-4.5 4.7 / 11.7 / 15.4 (four ice-sheet models at 2100,
  NORCE-CISM only after). MAGICC-SLR at 2300: 15.0 (ssp126), 35.8 (ssp245).
- **Reading.** G1's L27 numbers are right. At 2100 L27 is 0.79–0.97× the model-based median (benchmark WARN at ssp245
  and ssp585). The SEJ 2025's 2 °C median is 1.6–2.4× the model-based medians at ssp126 / ssp245, and 4–6× PROTECT's
  SSP1-2.6 at 2200–2300. The model-based medians (64–96 mm) sit at the 22nd–31st percentile of the SEJ's 2 °C / 2100
  cell. The earlier expert elicitation (Bamber et al. 2019, through FACTS) sits at the same level as the 2025 one at 2100.
  The gap in G1 is between the SEJ and the process-model literature, and L27 sits with the latter.

**(b) What makes the SEJ's Greenland net-gain draws** (`python/sej25_gis_gain_decomp.py` → `sej25_gis_gain_decomp.csv`;
rerun byte-identical). Within a cell the SEJ samples A, R and D jointly, so the gain draws (G < 0, P 0.05–0.13) can be split
by process: shift = mean over gain draws minus mean over all draws, per process (the three sum to the net shift).
- **Snowfall carries a minority of the move into gain**: 26 % (2 °C), 58 % (3.5 °C), 50 % (5 °C) at 2100, and 5–15 % at
  2200–2300. Runoff carries 56–69 % at 2200–2300 and discharge 22–38 % throughout.
- **Many draws lie below today's rates carried forward** (instrument GrIS 650 / −500 / −470 Gt/yr from 2005): cumulative
  runoff in 21–27 % of 2 °C draws (5–13 % at 3.5–5 °C), cumulative discharge in 34–50 % of draws in every cell.
  Cumulative discharge is negative in 1–4.5 % of all draws and 10–25 % of gain draws.
- **The experts' median snowfall response is small**: median A at 2100 is −179 / −184 / −187 mm against −170 at today's
  rate (+5 / +8 / +10 %).
- **Reading.** A snowfall term would address the smaller part of the SEJ's gain tail at 2100 and little of it after.
  Ladrillo's Greenland module has no accumulation term (it fits net change, and the 2026-08-23 ruling keeps a precipitation level out of it),
  so a snowfall sensitivity would be identified only through the net record, where loss has grown with warming. Test 1
  measured the Antarctic version (snowfall sensitivity up to 0.15 /K gave at most 39 mm of gain against a 5th percentile
  of −271 mm). Not built or run for Greenland.

## The SEJ's Antarctic net-gain draws by sheet and process (2026-11-30)
Marcus 11-30: "what is driving the SEJ tails showing Antarctic net gain? Is that more snowfall related than Greenland?"
`python/sej25_ais_gain_decomp.py` → `sej25_ais_gain_decomp.csv` (rerun byte-identical). Same method as the Greenland
split: gain = Antarctic total (E + W) below zero; shift = mean over gain draws minus mean over all draws. Net = A + R + D
holds within the 3-significant-figure rounding bound in every row (up to 94 mm at E 5 °C / 2300, where discharge
reaches 11,900 mm).
- **Discharge carries most of the move into gain: 57–73 %** in every cell. Accumulation carries 22–36 %, runoff 2–9 %.
  At 2 °C / 2100 the largest single shift is West Antarctic discharge (−97 mm), then East discharge (−59), West snowfall
  (−44) and East snowfall (−38).
- **Against today's rates** (instrument: WAIS 970 / −1070, EAIS 1075 / −1105 Gt/yr): 80–87 % of gain draws have more
  snowfall than today's rate carried forward (median +20 % at 2 °C / 2100), and 55–82 % have less discharge (median
  −11 %). Over all draws, 60–72 % have more snowfall than today's rate in every cell, and 14–40 % have less discharge.
- **P(gain) follows P(discharge below today's rate)**: 0.35 / 0.40 (2 °C, 2100), 0.31 / 0.37, 0.27 / 0.36; at 5 °C
  0.30 / 0.30, 0.16 / 0.15, 0.12 / 0.14. The snowfall share above today's rate barely moves with warming. P(gain) falls
  with warming because the experts' discharge rises with warming, and fewer draws keep it below today's rate.
- **Why the Antarctic tail is larger than Greenland's (P 0.12–0.35 vs 0.05–0.13).** The Antarctic net is a small
  difference of two large gross fluxes (about 536 mm of accumulation against 570 mm of discharge by 2100 at today's
  rates), each elicited with a spread of order 100 mm per sheet and combined with weak dependence (A–D Spearman −0.23 to
  −0.25). East Antarctica alone is close to even odds (P(gain) 0.49 at 2 °C / 2100, median net 2 mm).
- **Compared with Greenland.** Snowfall's share of the move into gain is 33–36 % for Antarctica at 2100 against
  26–58 % for Greenland, and 22–36 % against 5–15 % at 2200–2300. The second process is discharge in Antarctica and
  runoff in Greenland (after 2100).

## The elicited percentiles only, and where the Monte Carlo tails come from (2026-11-30, after Bob Kopp's reply)

Bob Kopp (email 11-30): fit the elicited percentiles rather than the Monte Carlo draws, and take the correlation
structure from the Monte Carlo samples. The preprint (Kopp et al., ESSOAr 10.22541/essoar.15011810/v1, posted 2026-11-06;
`data/sej2025/preprint/`) is the study behind the Zenodo file used in every test here. Its Table 1 matches the file
(AIS 2 °C / 2100: 7 (−27 to 55) cm; file 74.5 (−271 to 547) mm).

**What the preprint says about the file** (sections 2.2, 2.5, 3 and the data statement):
- The file holds the performance-weighted decision maker with a statistical-accuracy cut-off of 0.1 (six weighted
  experts in each panel; every expert helps fix the range).
- Per-process answers were combined into sheet and total contributions with the dependence structure elicited in the
  2018 SEJ (Bamber et al. 2019), applied with a vine copula (Text S5, Table S9). So the within-cell dependence in the file
  (E–W Spearman 0.42–0.53, A–D −0.20 to −0.25, Greenland near zero) is the 2018 panel's elicited dependence.
- Dependence across 2050 / 2100 / 2200 / 2300 is imposed downstream from DeConto et al. 2021 (EAIS, WAIS) and fitted
  ISMIP6 (GrIS) (Table S12). None was elicited. Scenarios are mixed by inverse-distance weighting on cumulative warming at
  2100 and 2200, with FaIR 2.1.4 inside FACTS.
- IMBIE (Otosaka et al. 2026) sets the historical trajectories and the end-of-record rate of the time series. The experts
  saw Otosaka et al. 2023 decadal-mean rates. No step conditions the marginals on the observed imbalance.
- The paper attributes the lower 5th percentile, relative to the 2018 SEJ, mainly to the revised Antarctic accumulation.
  That compares the two elicitations. Within the 2025 file, discharge below today's rate carries 57–73 % of the move
  into net gain (section above). The two statements answer different questions.

**Tails** (`python/sej25_overshoot_check.py`, against the expert answers in the Zenodo workbook). The classical model
spreads each expert's outer 5 % uniformly to the intrinsic range, 10 % beyond the panel's outermost answers. Every
column's minimum and maximum lie at that range (78 of 81 to the file's rounding; GD2_21 and GD35_23 exceed the upper
bound by 0.2 and 0.4 % of the range, GD5_23 the lower bound by 0.002 mm). So the samples beyond the elicited 5th and 95th percentiles are that uniform overshoot, and
the negative gross fluxes come from it: EAIS discharge at 5 °C down to −540 mm, Greenland discharge and runoff, EAIS
runoff (negative in up to 5.1 % of draws). WAIS discharge and runoff are floored at exactly zero in all 14 columns whose
range extends below zero; EAIS and Greenland are not floored.
- ⚠ The first run read Excalibur's no-answer code −999.6 as an answer (exprt023 on all 27 Greenland items, exprt029 on
  10). Quarantined: `outputs/quarantine/20261130_sej25_overshoot_missing_code/`.
- The workbook's tab names are swapped against its answer blocks: tab "GrIS" holds the WAIS / EAIS answers, tab "AIS"
  the Greenland ones. Each tab's scoring block matches its name. Below the expert rows, tab "AIS" has 495 unlabelled
  rows of further answers. The decision maker's per-item quantiles are not in the record.

**LP at the elicited percentiles** (`python/sej25_lp_elicited.py`; the test 2a / 2b candidates and kept-filter; AIS net
E + W; min total L1 violation, joint / L27 rows at equal weight). Three target sets per cell, four bins each:
T = 5 / 50 / 95 % of the record-allowed SEJ; E1 = the elicited 5 / 50 / 95 with their full masses; E2 = the elicited
edges with the record-allowed masses. Gates: [NEG] on each set; L1 ≥ 2 × the target mass in candidate-free bins
(every row); T ≤ the 11-29 six-bin result (60 rows, a coarsening can only relax). All pass.

| candidates | T, all 9 cells | E1, all 9 cells | E2, all 9 cells | E2, 5 °C cells |
|---|---|---|---|---|
| 2b control (stock DAIS) | 0 / 0 | 0.9 / 0.9 | 0.008 / 0.008 | 0.008 / 0.008 |
| 2b resv | 0 / 0 | 0.9 / 0.9 | 0 / 0 | 0 / 0 |
| 2b lag | 0 / 0 | 0.9 / 0.9 | 0.008 / 0.008 | 0.008 / 0.008 |
| 2b both | 0 / 0 | 0.9 / 0.9 | 0 / 0 | 0 / 0 |
| 2a n125k160 (stock) | 0 / 0 | 0.9 / 0.9 | 0.020 / 0.020 | |

- **The 11-29 conflict across warming levels sat in the 25th / 75th percentile bins, which were not elicited.** At the
  elicited percentiles of the record-allowed part, stock DAIS fits all nine cells exactly, with L27's rows held at equal
  weight (six-bin: 0.10 / 0.10). With the elicited bin edges (E2) it misplaces 0.4 % of the mass; every cell subset
  without 5 °C / 2200 fits exactly, and the reservoir arm fits all nine.
- **E1 = 2 × 9 × 0.05 exactly:** the bin below the elicited 5th percentile is empty in all nine cells and everything else
  fits. The elicited 5th percentiles are −271 to −919 mm; the record-allowed draws start at +26 to +175 mm. 14–40 % of
  the SEJ's AIS net lies below every record-allowed draw (0.40 at 2 °C / 2100, 0.14 at 5 °C / 2300).
- Four bins per cell are a weak target. Many weightings satisfy them, so the inversion's prior (minimum information from
  it) decides how a draw's 2100, 2200 and 2300 values and its 2 °C and 5 °C responses go together. The samples carry no
  dependence across horizons or scenarios (|Spearman| ≤ 0.012) to inform that choice.
- No Ladrillo output matches an elicited item: DAIS has one Antarctic volume, and the Greenland module is net only. Their
  targets have percentiles only through the 2018 dependence in the samples, which is what Bob's suggestion supplies.

### From the supplement (2026-11-30, later; `data/sej2025/preprint/2025_sej_ms_preprint_si.pdf`)
- **Support rule (Text S2):** all experts' answers plus an analyst factor, typically 10 %, "compliant with physical
  constraints (for example, runoff and discharge must be non-negative)". The file applies the floor to WAIS only. EAIS and
  Greenland discharge and runoff keep their negative levels (EAIS discharge at 5 °C / 2300: −540, −371, −146 mm, 2.6 % of
  draws).
- **Format:** each process marginal is a 101-point percentile grid (75 of 81 columns have exactly 101 distinct values in
  near-equal shares), so about 1 % of the draws sit exactly at each end of the support.
- **Dependence (Text S5, Table S9):** elicited in 2018 for 5 °C / 2100 only, as rank correlations among eight processes
  (WD, EA, GR, ED, WA, WR, GD, GA; EAIS runoff is not among them), and used for every cell. `python/sej25_dependence_vs_s9.py`:
  seven cells reproduce S9 within 0.05 (mean |diff| 0.01; none within the 0.02 set from the table's rounding and
  sampling). Two cells depart. At 5 °C / 2100, the elicitation cell, Greenland accumulation's row differs: GA–WA −0.15
  against +0.22, GA–EA 0.07 against 0.20, GA–GR −0.16 against −0.27. At 3.5 °C / 2300, WR–ED is 0.19 against 0.35. Both are
  smooth across deciles; no pairwise relabelling fits better. EAIS runoff is independent of the other processes
  (|Spearman| ≤ 0.012).
- **Temporal coupling (Text S8, Table S12):** FACTS2 rank-matches whole cells across 2050 / 2100 / 2200 / 2300 to Gaussian-copula
  targets from DeConto et al. 2021 (Antarctica) and fitted ISMIP6 (Greenland), separately per warming level, preserving the
  marginals and the within-year dependence. Target rank correlations 2100–2300: EAIS 0.88 / 0.76 / 0.76, WAIS 0.81 / 0.78 /
  0.47, GrIS 0.84 / 0.89 / 0.97 at 2 / 3.5 / 5 °C. These are model-derived. A Ladrillo draw has one parameter set across
  all horizons, so its own 2100–2300 rank correlation is set by DAIS.
- **"Correlation from the Monte Carlo samples" has two readings.** The Zenodo file carries Table S9 only (within a cell).
  FACTS2's coupled trajectories (Bob's repo) add Table S12 across years. Using the second as a target would make
  DeConto 2021's time structure part of the calibration.

## DAIS's cross-horizon correlation against the SEJ / FACTS2 coupling (2026-11-30, Marcus: "measure DAIS's temporal correlation against Table S12")

`python/sej25_temporal_corr.py`. Metric: Gaussianized-rank correlation, as in the coupling script (weighted for IPF
ensembles). Table S12 is per sheet, so the Antarctic-total target was rebuilt the way
`02_TEMPORAL_COUPLING_EMULANDICE2050_12VAR_MAXDET.py` builds it: the DeConto 2021 / FittedISMIP blocks from the Zenodo CSVs,
the file's same-year E/W/G dependence, maximum-determinant completion, then a Gaussian copula mapped through the file's
EAIS and WAIS marginals and summed. The emulandice 2050 E–W value is not available; 0, 0.5 and 0.9 move the result by
at most 0.01. Gates: rebuilt blocks equal Table S12's targets (max 0.0005; mutation-tested: swapping the DeConto
scenarios gives 0.34, the wrong ISMIP6 scenario 0.054); simulation reproduces its matrix (0.003); the six-bin IPF rerun
reproduces test 2b's stored ESS exactly; the elicited-percentile fits converged. Expectations were written in chat before
the first run.

Antarctic total, rank correlation 2100–2200 / 2100–2300 / 2200–2300:

| ensemble | 2 °C | 3.5 °C | 5 °C |
|---|---|---|---|
| FACTS2 target, rebuilt (AIS total) | 0.89–0.90 / 0.86–0.87 / 0.96 | 0.88 / 0.81–0.82 / 0.95–0.96 | 0.80 / 0.67–0.68 / 0.95 |
| Table S12, EAIS (for reference) | 0.89 / 0.88 / 0.96 | 0.91 / 0.76 / 0.91 | 0.88 / 0.76 / 0.97 |
| Table S12, WAIS (for reference) | 0.88 / 0.81 / 0.98 | 0.84 / 0.78 / 0.98 | 0.66 / 0.47 / 0.88 |
| L27 on the SEJ paths, record-screened (n 1,373) | 0.99 / 0.98 / 1.00 | 0.78 / 0.71 / 0.99 | 0.84 / 0.78 / 0.99 |
| stock DAIS, box prior (uniform) | 0.99 / 0.99 / 1.00 | 0.97 / 0.97 / 1.00 | 0.95 / 0.94 / 1.00 |
| stock DAIS fitted to the elicited 5 / 50 / 95 (joint; ESS 3,268) | 0.93 / 0.91 / 1.00 | 0.98 / 0.97 / 1.00 | 0.87 / 0.84 / 1.00 |
| reservoir + lag fitted to the elicited 5 / 50 / 95 (joint; ESS 3,446) | 0.82 / 0.75 / 0.96 | 0.86 / 0.72 / 0.90 | 0.67 / 0.53 / 0.92 |
| stock DAIS fitted to the six-bin targets (test 2b, joint; not converged) | 0.92 / 0.89 / 1.00 | 0.98 / 0.97 / 1.00 | 0.43 / 0.39 / 1.00 |

(Rows-fixed fits differ from the joint ones by at most 0.009 for stock DAIS on the elicited targets, 0.043 for
reservoir + lag, and 0.069 for the non-converged six-bin stock fit; all values in the CSV.)
- **Stock DAIS fitted to the elicited percentiles holds its draws' ranks more than the FACTS2 coupling at every warming
  level:** 2100–2300 at 0.91 / 0.97 / 0.84 against 0.87 / 0.81 / 0.68, and 2200–2300 at 1.00 against 0.95–0.96.
- **Reservoir + lag fitted to the same targets is below the target at every warming level:** 0.75 / 0.72 / 0.53.
- So the two readings of Bob's suggestion give different calibrations. With the Zenodo file alone, the 2100–2300 coupling
  at 5 °C is whatever the structure and the prior give (0.53 to 0.84 across the two structures). A target taken from
  FACTS2's trajectories would place it near 0.68, which neither structure's minimum-information fit gives, and the
  extra target would discriminate between them.
  - **Corrected 2026-12-09:** the FACTS2 module's coupled file gives 0.57 at 5 °C, below this rebuild's 0.68 (last
    section). Reservoir + lag (0.53) is within 0.04 of it; stock DAIS (0.84) is 0.27 above.
- The six-bin targets (with the non-elicited 25 / 75 bins) pull stock DAIS's 5 °C 2100–2300 correlation down to 0.39;
  that is the 5 °C / 2200 timing constraint of test 2b, from a fit that does not converge.
- At 3.5 °C the rebuilt total (0.81) is more correlated across 2100–2300 than either sheet in Table S12 (0.76, 0.78).
- Caveats: DAIS's single Antarctic volume against FACTS2's E + W; a Gaussian copula in place of FACTS2's rank matching of
  intact panels; minimum-information fits stay close to the box prior (uniform in log λ and T_crit), so another prior
  would give other values; sampling error of a weighted correlation at ESS 2,400–3,400 is about 0.005–0.01.

## The FACTS2 module's coupled file against our rebuild (2026-12-09, Marcus: "download the liz davis file")

Input: `data/sej2025/facts2_module/SEJ25_emulandice2050_recoupled_by_warming.csv` from `liz-davis/SEJ2025-icesheets`
@ 831b388 (the module samples whole rows of it). It was committed there on 2026-11-17, 80 minutes after the 7fe3e73
update of the coupling script in `bobkopp/ice-sheet-sej-2025`. Scripts `python/sej25_coupled_file_check.py` and
`python/sej25_coupled_ais_decomp.py`. Expectations were written in chat before the first run. Tolerances are three
sampling standard errors of a Gaussianized-rank correlation, 3 (1 − ρ²) / √n (n 50,000; 200,000 for the rebuild).

What the file is:
- Each scenario × year block (E, W, G, their A / D / R processes and SLR; 13 columns) is the Zenodo block's rows reordered:
  maximum deviation 0 in all nine blocks. Same-year dependence is the Zenodo file's (difference ≤ 2e-15).
- Rows are not matched across warming scenarios (|ρ| ≤ 0.006), as the module's README says.
- Emulandice 2050 E–W correlation 0.068 / 0.065 / 0.069 at 2 / 3.5 / 5 °C. The rebuild ran 0 / 0.5 / 0.9; at the
  measured value its Antarctic totals move by at most 0.002.
- Per sheet, the cross-year correlations match Table S12 within sampling in 8 of 27 cells; the others are 0.004–0.017
  below (largest GrIS 2200–2300, 0.978–0.984 against 0.995–0.999). The 2050 rows are below the regularized DP21 /
  FittedISMIP blocks by 0.04–0.07 (EAIS), 0.03–0.05 (WAIS at 2 °C) and about 0.01 (GrIS).

Antarctic total (E + W), rank correlation 2100–2300 (2100–2200 at 5 °C in brackets):

| ensemble | 2 °C | 3.5 °C | 5 °C |
|---|---|---|---|
| FACTS2 coupled file | 0.86 | 0.80 | 0.57 (0.73) |
| FACTS2 target, rebuilt 11-30 | 0.87 | 0.81 | 0.68 (0.80) |
| rebuild's Gaussian copula on the coupled file's measured 12 × 12 matrix | 0.87 | 0.81 | 0.59 (0.75) |
| stock DAIS fitted to the elicited 5 / 50 / 95 (joint; ESS 3,268) | 0.91 | 0.97 | 0.84 |
| reservoir + lag fitted the same way (joint; ESS 3,446) | 0.75 | 0.72 | 0.53 |

- The 5 °C gap (0.108) is mostly the matrix: with the coupled file's measured matrix the rebuild's copula gives 0.587,
  so 0.092 of it comes from the correlation matrix and 0.006–0.016 at every warming level from the Gaussian copula in
  place of intact panels.
- The entries that differ are cross-sheet and cross-year. At 5 °C: E2100–W2300 0.28 against 0.45 in the max-determinant
  completion, E2300–W2100 0.28 against 0.41, E2050–W2100 0.26 against 0.36. At 2 and 3.5 °C every E–W entry is within
  0.03 of the completion. No source specifies these entries: the completion fills them, and the coupling script's swap
  refinement (`refine` @ 7fe3e73) weights cross-component cross-year pairs 0.10, against its PAIR_PRIORITY for
  same-component pairs. At 5 °C they end 0.06–0.17 below the completed target that script builds.
- Reading: a FACTS2-trajectory target at 5 °C is 0.57. Reservoir + lag (0.53; sampling se about 0.01; joint against
  rows-fixed spread 0.043) is within 0.04 of it, and stock DAIS (0.84) is 0.27 above. Which value FACTS2 intends (the
  realized 0.57 or its completed target 0.68) is a question for Liz Davis.
- Mutation test (`--mutate`: WAIS at 5 °C / 2300 shuffled, seed 20261209): the panel, sheet-panel and same-year checks
  for that block fail, WAIS 5 °C 2100–2300 falls from 0.475 to 0.000 and the Antarctic total from 0.571 to 0.435.
- Caveat: the module is in development; Liz Davis (11-30) named the Zenodo record and Bob's repo as the versions to use.
  This file may change; the check pins its sha256.
