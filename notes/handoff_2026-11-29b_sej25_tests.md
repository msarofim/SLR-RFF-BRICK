# Handoff 2026-11-29b: SEJ 2025 vs Ladrillo's DAIS (tests 1 and 2a)

Session 30fb8e47 (launched from FaIRtoFrEDI; all work in SLR-RFF-BRICK `ladrillo-dev`, commits `cc863aa`…`29455ed`,
pushed). It picked up from `handoff_2026-11-29_facts_pulse_paths_kopp.md`. Read with `~/.claude/CLAUDE.md`, the
CHANGELOG entries 2026-11-29 and 2026-11-29b, `outputs/sej25/README.md` (the product folder: file map and every
finding with its numbers), and the memory `sej2025_vs_ladrillo_dais` (linked from `INDEX_ais.md`).
Units: AIS in mm SLE relative to 2005 (the SEJ's zero), GSAT in °C above 1850–1900, unless stated.

## 1. What was worked on

**Trigger.** Bob Kopp's 11-29 email: the new SEJ module looks at 2200 as well as 2100; probabilistic inversion onto
Ladrillo would be a complementary use of the SEJ; emulandice1 cannot go past 2100; FittedISMIP "should work fine" with
no `crateyear` flags (pure out-of-sample past 2100). Marcus asked whether to recalibrate DAIS to the SEJ, whether other
Antarctic modules are better, and wants a physics-based model that matches the SEJ for pulse work.

**A. The SEJ itself** (Kopp, Bamber, Oppenheimer, Davis, Nane, Cooke, Aspinall; Zenodo 10.5281/zenodo.23543612, v1
2026-10-21; manuscript not yet citable). Three files downloaded with Marcus's OK (md5 match, git-ignored, documented in
`data/sej2025/README.md`): the Monte Carlo CSV (54 MB), the elicitation instrument PDF, the process-driver CSV.
- Scenarios: GSAT 0.7 °C in 2000, 1.2 in 2020, then 1.7 / 2.0 / 2.5 in 2050 and 2.0 / 3.5 / 5.0 in 2100, flat to 2300.
  Horizons 2100 / 2200 / 2300 (codes 21/22/23). Zero = 2005 (AR6 1995–2014 baseline), instrument p. 7.
- Experts gave 5/50/95 percentiles of GROSS cumulative accumulation, runoff and discharge per sheet, after being shown
  baseline rates (WAIS 970 / −1070 Gt/yr, EAIS 1075 / −1105); totals optional.
- The MC file is marginals only: every scenario × year column is independent (max |Spearman| 0.012). The net spread is
  the combined spread of the gross fluxes (A–D Spearman −0.2 to −0.25), so P(AIS < 0) = 0.355 at 2100 under 2 °C.
  2–4.5 % of discharge samples are negative (tails beyond the elicited quantiles).
- FACTS2 pick (`01_FaIR_to_SEJ_SCENARIO_SELECTION_DOUBLE_CHECKPOINT_TRUNCATION.py`): cumulative GSAT at 2100 AND 2200,
  inverse-distance probabilities over the 3 scenarios, truncation, one discrete draw per FaIR member.
- Precedent: Fuller, Wong & Keller 2017 (PLOS ONE 12:e0190115) inverted Pfeffer 2008 onto DAIS incl. λ/T_crit.

**B. Test 1: which SEJ values can DAIS produce?** (`julia/sej25_reach.jl`, `python/sej25_reach_summary.py`.) L27, the
AIS priors as coded, and a wide design, on the three SEJ paths; record screen = AIS 1979–2023 within ±3σ of IMBIE.
- Once DAIS matches the record it cannot produce the SEJ's net-gain tail: 29–41 % of the 2 °C / 2100 SEJ lies below every
  draw. Draws that gain ice by 2100 gain ice today (median z −70 vs IMBIE).
- Snowfall sensitivity κ up to 0.15 /K (at fixed present-day snowfall) gives at most 39 mm of gain vs the SEJ's 5th
  percentile −271 mm. DAIS's accumulation already rises more with warming than the SEJ's medians (+13 % vs +7 %).
- The 5 °C upper tail at 2200–2300 needs λ ≈ 0.05–0.10 m/yr (paleo max 0.029).
- L27's medians at 2100 are 48 / 298 / 491 mm vs the SEJ's 74 / 142 / 177: L27 is the more aggressive one at 3.5–5 °C.

**C. Test 2a: what (λ, T_crit) does the SEJ imply?** (`julia/sej25_lamtc.jl`, `python/sej25_pi_lamtc.py`, gate
`python/test_sej25_ipf.py`.) IPF inversion of the record-allowed SEJ onto (λ, T_crit), L27's other parameters fixed.
- Implied: onset below 2 °C global with p 0.67–0.75 (paleo pairs 0.09–0.13; median onset 1.83 vs 2.62 °C); λ median ≈
  paleo, 95th percentile 0.073–0.086 m/yr (paleo 0.015–0.017).
- Fitted on 2100 + 2300, it predicts 2200 at 2 and 3.5 °C but not at 5 °C (bin error 0.15–0.19): DAIS's fast dynamics
  is a constant rate once it starts, while the SEJ's 5 °C upper tail slows after 2200. Structural, not sampling.

## 2. Decisions and rationale

- **Marcus 11-29:** the SEJ is to inform the FULL model jointly with the observational constraints; a snowfall-gain
  degree of freedom is in scope; not for the poster; possibly a GMD revision (if Tony and the editor agree) or a short
  note. Greenland is in scope later; Antarctica first.
- **Snowfall-gain term: measured, not built.** Test 1 shows it moves DAIS away from the SEJ medians and does not reach
  the net-gain tail. Reported to Marcus; no build until he decides (pending Bob's A3).
- **Match "the parts of the SEJ the record allows"** (proposed, accepted with "run test 2a"): each cell's SEJ is cut at
  the candidates' minimum; the cut (12–40 %) is reported.
- **Inversion targets the elicited-quantile structure** (5/25/50/75/95 bins), uniform start over a box (λ log-uniform
  1e-3–0.2, T_crit −18 to −12); candidates firing by 2025 dropped, as products do.
- **OHC for the idealised paths:** FaIR ssp126 / ssp245 / ssp585 for 2 / 3.5 / 5 °C; a swap moves L27's AIS < 2 %.

## 3. Files

- **Committed (SLR-RFF-BRICK ladrillo-dev):** `data/sej2025/README.md`; `python/sej25_marginals.py`,
  `sej25_reach_summary.py`, `sej25_pi_lamtc.py`, `test_sej25_ipf.py`; `julia/sej25_common.jl`, `sej25_reach.jl`,
  `sej25_lamtc.jl`; `outputs/sej25/` summaries + `README.md` (+ `pi_n500k40/`, `pi_n125k160/`);
  `notes/sej25_questions_for_bob_2026-11-29.md`; two quarantine READMEs; CHANGELOG 2026-11-29 and 29b.
- **Local only (git-ignored, regenerable):** the three SEJ downloads; `outputs/sej25/sej25_reach_draws.csv` (110 MB),
  `sej25_lamtc_cands{,_n500k40,_n125k160}.csv`, `**/sej25_pi_weights.csv`; quarantined CSVs.
- **Memory:** `sej2025_vs_ladrillo_dais` (three dated sections); `facts_version_plan` addendum (Bob's 11-29 email);
  pointer in `INDEX_ais.md` (now 17.8 KB of its 18.4 KB ceiling: split it before adding more).
- **Not from this session, left alone:** SLR-RFF-BRICK's modified `data/RFF-SP-emissions/csv/INPUTS.manifest.json` and the
  untracked vvHL/vvH `fair_cube_gmst_*` CSVs; FaIRtoFrEDI's many untracked files.

## 4. Open items and next steps

1. **Marcus:** the email to Bob. The question list (`notes/sej25_questions_for_bob_2026-11-29.md`) is written as
   questions for him to turn into prose. The ones that change the work: A3 (how the analysts combined process answers
   into a net, and whether the observed imbalance was imposed), 8 (should the SEJ supersede or multiply the LIG
   constraint on λ), 9 / 9b (double counting; likelihood vs target distribution / Bayesian melding), 11 (what to do with
   the part of the SEJ the record rules out), 12a (is the 5 °C slowing after 2200 the experts' view), 12b (can the
   experts' SH polar-amplification answers be shared).
2. **Proposed next (Marcus asked for the handoff first; not yet approved):** scope a FINITE-RESERVOIR fast-dynamics term
   (e.g. the rate falls as a marine-ice reservoir empties) to see whether DAIS can reproduce the SEJ's 5 °C timing. Start
   from `julia/antarctic_icesheet_magdep_component.jl` (already has a magnitude-dependent rate and a mass floor) and the
   test 2a machinery; held-out 2200 at 5 °C is the success test.
3. **Full joint calibration (test 2):** wait for Bob on A3 and 12a. Mechanics from the code map: the calibrator
   (`julia/calibrate_mcmc_ext.jl`) runs 1850–2026 only; an SEJ term needs the three SEJ paths run to 2300 inside
   `logposterior` (add before `return ll + lp` near line 1880; ~6.4 ms per full-model run, so ~20 ms per evaluation). λ
   and T_crit are not sampled under `--cut-fastdyn` and must be freed. Consider Torch before launching.
4. **Pulse implication to test later:** if the SEJ-implied onset is crossed soon after 2025 on every path, a pulse acts
   mainly by shifting the onset date, which could give a CH4 pulse a persistent effect. Not measured.
5. **Carried, unchanged:** the panel F DeConto / Bamber rows and the 11-27b items in the previous handoff.

## 5. Non-obvious state

- `sej25_reach.jl` and `sej25_lamtc.jl` both `include` `julia/sej25_common.jl` (paths, `REF_YEAR = 2005`,
  `channels()`); editing it changes both. Run long jobs from a frozen copy (`git show <commit>:julia/<f>.jl >
  julia/_frozen_<f>_<commit>.jl`, same directory so `@__DIR__` works) and delete it after.
- DAIS writes precipitation as P0·exp(κ·T_ant) with ABSOLUTE T_ant (≈ −18 °C): vary κ at fixed
  `ais_precip_u = log P0 + κ·TBAR_ANT`, or the snowfall level moves too (quarantine `20261129_sej25_wide_kappa_level`).
- The kernel derives log P0 from `ais_precip_u` only when a row lacks `ais_precip0_LOG`; prior rows must not carry both.
- `sej25_lamtc.jl --nthin=N --k=K` writes `sej25_lamtc_cands_n{N}k{K}.csv` unless (2000, 10); point
  `sej25_pi_lamtc.py --cands` at it and use a separate `--out`, since output names are fixed and never overwritten.
- The SEJ CSV has CR line endings: `pd.read_csv(path, lineterminator="\r")`.
- In pandas, `df.tail` is a method: index a column named `tail` as `df["tail"]`.
- A `run_in_background` command that itself backgrounds with `&` "completes" at once; wait on the PID
  (`while kill -0 $pid; do sleep 20; done`), never on `pgrep -f`.
- Torch was not needed: test 1 ≈ 8 min and each test 2a density ≈ 6–8 min single-threaded on the M4.
