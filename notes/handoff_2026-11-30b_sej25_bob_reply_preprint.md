# Handoff 2026-11-30b: Bob's reply, the SEJ preprint and supplement, elicited-percentile fits, temporal coupling

Session 5a1e4997 (launched from FaIRtoFrEDI; all work in SLR-RFF-BRICK `ladrillo-dev`, commits `3c6d8aa`…`d9f2737`, all
pushed). It picked up from `handoff_2026-11-30_sej25_greenland_and_gain_tails.md`. Read with `~/.claude/CLAUDE.md`,
CHANGELOG entries 2026-11-30c, d and e, the last three sections of `outputs/sej25/README.md`, the last two sections of
`notes/sej25_questions_for_bob_2026-11-29.md`, `data/sej2025/README.md`, and the memory `sej2025_vs_ladrillo_dais`
(sections 11-30 c, d, e; reached through `INDEX_ais.md`). Units: mm SLE relative to 2005 (the SEJ's zero) unless stated.

## 1. What was worked on

**Bob Kopp's reply (11-30, pasted by Marcus).** Bring Kelly and Emma in when new FACTS modules come up; for the SEJ, loop
in Liz Davis (Rutgers postdoc) and Roger Cooke (inversion of models onto SEJ results); build anything new on the new SEJ
(ESSOAr 10.22541/essoar.15011810/v1); fit the elicited percentiles rather than the Monte Carlo draws, accounting for the
correlation structure, perhaps most easily from the Monte Carlo samples. So Marcus's email was sent.

**A. The preprint is the SEJ every test used.** Posted 2026-11-06; cites Zenodo 23543612; its Table 1 matches the file.
What it settles: nets were combined from processes with the 2018 SEJ's elicited dependence (vine copula); no dependence
across years or scenarios was elicited (FACTS2 imposes DeConto 2021 / fitted ISMIP6); IMBIE enters only the time series;
the file is the performance-weighted DM with SA cut-off 0.1 (six weighted experts per panel). The paper credits its
lower 5th percentile (vs 2018) to Antarctic accumulation; the 11-30 decomposition found discharge decides which 2025
draws gain. Different comparisons.

**B. LP at the elicited 5 / 50 / 95 only** (`python/sej25_lp_elicited.py`). On the record-allowed SEJ, stock DAIS fits all
nine AIS cells exactly with L27's rows at equal weight (the 11-29 six-bin version left 0.10). The cross-warming conflict
of test 2b sat in the 25 / 75 bins, which the experts never gave. With the elicited bin edges, 0.4 % of mass is misplaced,
all from 5 °C / 2200. The bin below the elicited 5th percentile is empty in every cell (elicited p05 −271 to −919 mm;
record-allowed draws start at +26 to +175 mm; 14–40 % of the SEJ AIS net lies below every such draw).

**C. Where the Monte Carlo tails come from** (`python/sej25_overshoot_check.py`). Each column runs to the classical model's
intrinsic range (10 % beyond the panel's outermost answers; 78 of 81 columns to the file's rounding). The negative gross
fluxes are that overshoot. WAIS discharge and runoff are floored at zero; EAIS and Greenland are not, although SI Text S2
says runoff and discharge were kept non-negative.

**D. The supplement** (Marcus downloaded it). Each process marginal is a 101-point percentile grid (about 1 % of draws at
each support end). Table S9 (2018 dependence, elicited for 5 °C / 2100 only, applied everywhere) is reproduced within 0.05
in seven cells (`python/sej25_dependence_vs_s9.py`); 5 °C / 2100 (Greenland accumulation's row; GA–WA −0.15 vs +0.22) and
3.5 °C / 2300 (WR–ED 0.19 vs 0.35) depart. EAIS runoff is in no copula.

**E. DAIS's cross-horizon correlation vs the FACTS2 coupling** (`python/sej25_temporal_corr.py`; Marcus asked for it).
Antarctic-total target rebuilt with the coupling script's method. Rank correlation 2100–2300 at 2 / 3.5 / 5 °C:

| | 2 °C | 3.5 °C | 5 °C |
|---|---|---|---|
| FACTS2 target, rebuilt | 0.87 | 0.81 | 0.68 |
| stock DAIS fitted to the elicited 5 / 50 / 95 | 0.91 | 0.97 | 0.84 |
| reservoir + lag fitted the same way | 0.75 | 0.72 | 0.53 |
| L27, record-screened | 0.98 | 0.71 | 0.78 |

So the two readings of Bob's "correlation from the Monte Carlo samples" give different calibrations: the Zenodo file
carries Table S9 only (within a cell), leaving the time coupling to the structure and prior; FACTS2's trajectories add
Table S12 and would pin the 5 °C value near 0.68, which neither structure's minimum-information fit gives.

## 2. Decisions and rationale

- **Marcus approved** downloading the preprint PDF and SI and three Zenodo files (the expert-answer workbook and the two
  temporal-correlation zips); md5s in `data/sej2025/README.md`. The SI did not download through Chrome; Marcus fetched it.
- **The LP and temporal-correlation measurements were run on Bob's direction plus Marcus's "continue" / "yes"**; no
  calibration design was chosen. Target choice for the LP was stated before the run (T, E1, E2), with expectations.
- **No DM rebuild from the expert workbook.** Its tab names are swapped against its answer blocks and it has 495
  unlabelled rows, so a rebuild would rest on layout guesses. Asked of Liz Davis instead.
- **[CONV] re-scoped after the first run of `sej25_temporal_corr.py`.** It required the six-bin stock fits to converge,
  which the 11-29 LP had shown impossible; now it gates the elicited-percentile fits only, and the six-bin rerun is checked
  by reproducing test 2b's stored ESS exactly. Recorded in CHANGELOG 30e.
- **Overshoot check first run quarantined** (`outputs/quarantine/20261130_sej25_overshoot_missing_code/`, local; git-ignored):
  it read Excalibur's no-answer code −999.6 as an answer (exprt023 on all 27 Greenland items, exprt029 on 10).

## 3. Files (all committed and pushed unless noted)

- New scripts: `python/sej25_lp_elicited.py`, `python/sej25_overshoot_check.py`, `python/sej25_dependence_vs_s9.py`,
  `python/sej25_temporal_corr.py`.
- Outputs: `outputs/sej25/pi_resv_n125k480/sej25_lp_elicited.csv`, `outputs/sej25/sej25_overshoot_check.csv`,
  `sej25_dependence_vs_s9.csv`, `sej25_temporal_corr.csv`; README sections and file-map rows; CHANGELOG 30c, 30d, 30e.
- Data (git-ignored, md5 in the README): `data/sej2025/preprint/` (preprint + SI PDFs), `data/sej2025/expert_panels/`
  (Zenodo expert-answer workbook), `data/sej2025/temporal_correlation/` (zips, extracted in place).
- Notes: `notes/sej25_questions_for_bob_2026-11-29.md`, sections "Bob's reply (2026-11-30)…" with five questions for
  Liz Davis and the "which Monte Carlo samples" question.
- `.gitignore`: SEJ `.xlsx` / `.zip` inputs and all `outputs/sej25/log_sej25_*.txt`.
- Memory: `sej2025_vs_ladrillo_dais` (first line now cites the preprint; sections 11-30 c, d, e). `INDEX_ais.md` untouched
  (17.8 KB of 18.4; split before adding a line).
- Not from this session, left alone: `data/RFF-SP-emissions/csv/INPUTS.manifest.json` (modified), the untracked vv
  `fair_cube_gmst_*` CSVs and GMD docx copies in SLR-RFF-BRICK; FaIRtoFrEDI's untracked files.

## 4. Open items and next steps

1. **Marcus: reply to Bob, Liz Davis and Roger Cooke** (Marcus drafts; I check numbers). Questions that change the work:
   which "Monte Carlo samples" Bob meant for the correlation structure (Zenodo file = S9 only; FACTS2 trajectories =
   S9 + S12); the five Liz Davis questions (DM per-item quantiles; the workbook's swapped tabs and unlabelled rows; the WAIS-only
   zero floor; the two cells that depart from S9; EAIS runoff outside the copula). Still open from before: double
   counting (Q9), the record-excluded gain tail (Q11), per-draw timing (Q12 / 12a), SH amplification (12b), the
   Greenland baseline rate, the suspect GrIS 5 °C / 2200 accumulation cell.
2. **Marcus decides (updated):** reservoir / lag in DAIS scope looks unnecessary for an elicited-percentile fit (stock
   DAIS fits all nine cells), unless a FACTS2-trajectory target is adopted, in which case the time coupling separates the
   structures (stock 0.84, reservoir + lag 0.53, target 0.68 at 5 °C). The net-gain tail: cut it or let it pull against
   IMBIE. Greenland items (a)–(c) from the 11-30 handoff unchanged.
3. **Calibration design** (Marcus's two-step idea: broader-prior recalibration, paleo dropped, then probabilistic
   inversion onto the elicited percentiles). Targets would be the AIS and GrIS net 5 / 50 / 95 from the samples, since no
   Ladrillo output is an elicited item. Mechanics from the 11-29b handoff still apply (`julia/calibrate_mcmc_ext.jl`; free
   λ / T_crit from `--cut-fastdyn`; consider Torch).
4. **Possible measurements, not approved:** the prior's influence on the fitted time coupling (the minimum-information fits
   stay near the box prior); the Greenland equivalent of tests B and E; P(AIS gain) sensitivity to the A–D dependence.
5. **Carried, unchanged:** pulse implication of an early SEJ onset (11-29b item 4); panel F DeConto / Bamber rows and the
   11-27b items.

## 5. Non-obvious state

- **essopenarchive.org blocks scripted fetches** (HTTP 403, Cloudflare); Chrome passes after a few seconds. Chrome's
  PDF viewer is opaque to the browser tools; a same-origin `<a download>` from the article page saved the main PDF, but a
  second automatic download was held (Chrome multi-download prompt).
- **Expert workbook:** tab "GrIS" holds WAIS / EAIS answers and tab "AIS" the Greenland ones; each tab's scoring block
  matches its name. −999.6 = no answer. Read items by name (`python/sej25_overshoot_check.py`, `answers()`).
- **Bob's coupling script** (`scripts/interpolation/temporal_dependence/02_TEMPORAL_COUPLING_EMULANDICE2050_12VAR_MAXDET.py`)
  and `scripts/shared/core_config.py` were read through `gh api`; copies in the session scratchpad (temporary). Scenario map:
  DeConto rcp26 / 45 / 85, FittedISMIP ssp126 / 245 / 585 Pearson; eigen floor 1e-4; its DP21 total-AIS matrix is diagnostic only.
- **The emulandice 2050 E–W correlation** is unknown here (in the 150 MB `emulandice1.zip` on Zenodo, not downloaded);
  `sej25_temporal_corr.py` runs it at 0 / 0.5 / 0.9 (≤ 0.01 effect).
- **`sej25_temporal_corr.py` seeds** `numpy.default_rng(20261130)` immediately before each copula draw; stamped in the CSV.
  It recomputes the test 2b IPF weights rather than reading the 630 MB `sej25_pi_weights.csv`.
- **Julia project is `julia_v2`** (none run this session).
