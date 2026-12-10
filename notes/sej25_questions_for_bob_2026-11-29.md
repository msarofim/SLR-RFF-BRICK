# Questions for Bob Kopp on the SEJ 2025 data and an inversion onto Ladrillo (draft list, 2026-11-29)

Working list for Marcus's email; the wording of the email is Marcus's. Each question carries the measurement that
prompted it. Sources: `data/sej2025/README.md`, `outputs/sej25/sej25_marginals.csv` and `sej25_dependence.csv`
(script `python/sej25_marginals.py`), Ladrillo L27 projection draws (`Ladrillo/outputs/projections/joint_draws_*.csv`).
SEJ values are mm SLE in the Zenodo file; Ladrillo values are cm relative to 1995–2014.

## A. Reading the SEJ file

**Answered by the elicitation instrument** (`data/sej2025/instrument/`, downloaded 11-29): the answers are cumulative
mm "relative to the 1995-2014 baseline level employed by AR6, which we treat as equal to zero in the mid-point year
2005" (p. 7); code `22` is 2200 (p. 10); accumulation, runoff and discharge are gross cumulative fluxes from 2005, and
experts were shown baseline rates (WAIS accumulation 970 and discharge −1070 Gt/yr; EAIS 1075 and −1105 Gt/yr;
pp. 13, 18); they gave 5 / 50 / 95 percentiles per process, and totals were optional (p. 9); the GSAT paths are as
in A7, relative to 1850-1900 (p. 7). So A1, A2 and A7 are closed; A3 narrows to how the analysts combined the
process answers into a net; A4 to how the tails beyond the elicited 5th and 95th percentiles were built.

1. **Year codes and reference year.** Is the `_22` column 2200? The FACTS2 pick script lists the endpoints as
   2100 / 2200 / 2300, while the repo README quotes 2150. And what is the reference year of the cumulative values (2000)?
2. **Accumulation, discharge, runoff: gross fluxes or changes?** Their medians grow nearly linearly with time at about
   present-day gross magnitudes (EAIS accumulation, 2 °C: −314 / −656 / −980 mm at 2100 / 2200 / 2300; Greenland
   discharge 143 mm by 2100 ≈ 520 Gt/yr). Were they elicited as gross rates at the target years, as cumulative amounts,
   or as changes from a reference?
3. **Is the net conditioned on the observed imbalance?** The net spread equals the spread of the gross fluxes combined
   with their weak correlation (A–D Spearman −0.25 EAIS, −0.20 WAIS; EAIS 2 °C 2100: sd A 91, D 105, R 20 mm ⇒ 122 mm,
   measured 124). That gives P(AIS < 0) = 0.355 at 2100 under 2 °C (0.30 under 5 °C; 0.12–0.27 at 2300). Was the
   present-day net imbalance (IMBIE) imposed anywhere?
4. **Tails beyond the elicited quantiles.** 2–4.5 % of discharge samples are negative (Greenland in every scenario;
   EAIS 5 °C 2300 down to −540 mm), which gross discharge cannot be. Are the tails the classical model's intrinsic-range
   overshoot? Which quantiles were elicited (5 / 50 / 95)? An inversion should target the elicited quantiles, not the tails.
5. **Dependence.** Every scenario × year column is sampled independently (max |Spearman| 0.012); the time coupling is
   added in FACTS2 stage 02. Was any dependence across years or scenarios elicited that the file does not carry?
6. **Snowfall response to warming.** Median AIS accumulation barely depends on the warming level (2100: −583 / −588 /
   −617 mm at 2 / 3.5 / 5 °C; 2300: −1772 / −1794 / −1904), about 6–7 % from 2 to 5 °C, while median discharge rises
   (2300: 2171 / 2870 / 3750). Is that low snowfall sensitivity the experts' view? DAIS's median gross accumulation
   already rises more with warming (L27: +13 % from 2 to 5 °C by 2300 vs the SEJ's +7 %), so a snowfall-gain term
   moves DAIS away from the SEJ medians.
7. **Scenario paths.** Confirm the GSAT paths the experts saw (0.7 °C in 2000, 1.2 in 2020, 1.7 / 2.0 / 2.5 in 2050,
   2.0 / 3.5 / 5.0 in 2100, flat to 2300) and their baseline (1850–1900?).

## B. Inverting the SEJ onto Ladrillo

8. **The λ paleo constraint.** Ladrillo's fast-dynamics rate λ has a paleo prior (DAISfastdyn ensemble) that in
   practice rests on the Last Interglacial alone; the other three paleo constraints are inert. MICI-scale rates need λ
   above the paleo maximum. Test 1 (`outputs/sej25/README.md`): at 5 °C, 16–18 % of the SEJ's 2200 / 2300 AIS
   distribution lies above every L27 draw that matches the 1979–2023 record, and 7 % above every draw with λ and T_crit
   inside the paleo range. The draws that reach above the SEJ's 95th percentile at 5 °C / 2300 have λ of 0.047–0.103
   m/yr (5th–50th percentile) against a paleo maximum of 0.029. Test 2a (a probabilistic inversion of the SEJ's
   record-allowed part onto (λ, T_crit), with L27's other parameters fixed): the SEJ implies an onset below 2 °C of
   global warming with probability 0.67–0.75 (paleo pairs 0.09–0.13; median onset 1.83 vs 2.62 °C), a λ median about
   unchanged (0.008–0.011 vs 0.0097 m/yr) and a 95th percentile of 0.073–0.086 (paleo 0.015–0.017). Should the SEJ
   supersede the LIG constraint on λ, or multiply with it? The experts presumably weighed the LIG evidence too.
8b. **The middle goes the other way.** L27's Antarctic medians at 2100 are 49 / 299 / 493 mm (2 / 3.5 / 5 °C) against the
   SEJ's 75 / 142 / 177, because the paleo threshold fires near 2.5 °C of global warming with λ ≈ 1 cm/yr. The SEJ
   appears to want a lower median at high warming and a longer upper tail, i.e. a wider spread of λ (or of the
   threshold), not simply a larger λ.
9. **Double counting.** The experts know IMBIE and the paleo record, and Ladrillo is calibrated to both. A joint
   likelihood (observations × SEJ) counts them twice. Options: the SEJ as the prior and observations as the likelihood
   (Fuller, Wong & Keller 2017); a tempered SEJ term; or restricting the SEJ term to post-2100 targets. Bob's view?
9b. **Likelihood or target distribution?** Using the SEJ density of the model's output as a likelihood
    (as Fuller et al. 2017 did) gives a posterior whose projections are the prior's projection density times the
    SEJ density. Those match the SEJ only if the prior's projections are flat. Probabilistic inversion, or Bayesian
    melding (dividing by the prior's projection density), targets the SEJ marginals themselves. Which does Bob intend
    by "probabilistic inversion onto Ladrillo", and how should it combine with the observational likelihood? Also, which
    SEJ decision maker is in the Monte Carlo file (performance-weighted or equal-weight)?
10. **Which targets.** DAIS has one Antarctic ice volume (no EAIS/WAIS split) but separate accumulation and discharge
    terms. Total AIS only, or process level too? All nine scenario × year cells?
11. **When the model cannot reach the SEJ.** Test 1: DAIS can gain ice by 2100 (24 % of prior draws at 2 °C), but those
    draws gain ice over 1979–2023 too (median 68σ from IMBIE). Among draws within ±3σ of IMBIE's 1979–2023 cumulative,
    29–41 % of the SEJ's 2 °C / 2100 distribution lies below every draw, and none falls below the SEJ's 5th percentile
    in any scenario or year, even with the snowfall sensitivity κ widened to 0.15 /K (2.5× the prior mean; the largest
    gain is 37 mm against the SEJ's −271 mm). If the SEJ's net-gain tail comes from gross-flux spread (A3), should an
    inversion target only the part of the SEJ the observed record allows, report the conflict, or let the SEJ pull
    against IMBIE?
12. **Pulse timing.** The SEJ fixes levels at three dates under three flat-after-2100 warming levels. The timing of a
    pulse response, and so the CO2-vs-CH4 difference, would come from DAIS's structure. The process-driver responses
    (Zenodo CSV) are categorical (dominant SMB, ocean and dynamical processes per sheet, scenario and century), so they
    carry no timescale information. Is there any other source of timing information in the elicitation?
12a. **Does the 5 °C upper tail slow after 2200 on purpose?** Fitted on 2100 and 2300, DAIS predicts the SEJ's 2200
    distribution well at 2 and 3.5 °C but not at 5 °C (bin error 0.15–0.19): the SEJ's 5 °C 75th percentile rises
    2.56 m over 2100–2200 and 1.67 m over 2200–2300, while DAIS's fast dynamics runs at a constant rate once it starts.
    Is the slowing the experts' view (e.g. marine basins emptying), or a by-product of combining marginals per year?
    It matters for pulse timing.
12b. **Southern Hemisphere polar amplification.** The instrument asked each expert for the SH polar amplification
    factor they assumed (p. 36). Ladrillo maps global to Antarctic warming with a sampled factor (prior N(1.09, 0.18)).
    Could the experts' answers be shared? A mismatch there would shift where DAIS's threshold fires on the SEJ's paths.
13. **Greenland.** Same exercise for Ladrillo's Greenland module? L27 GIS under SSP2-4.5 at 2300 is 17.9 cm
    (11.5–40.7) against the SEJ's 77 (−17 to 234), not like-for-like.
14. **Citation and timing.** When will the SEJ manuscript be citable (for a GMD revision or a short note)?

## Files read
- `ICE_SHEET_SEJ_elicitation_instrument.pdf` and `2025 SEJ Elicitation Responses Process Drivers.csv` (Zenodo
  23543612; md5 match), in `data/sej2025/instrument/` and `data/sej2025/process_drivers/`.

## Review of Marcus's draft email (2026-11-29, later): facts checked against the files and the repo
- **The repo** is github.com/bobkopp/ice-sheet-sej-2025 (owner Bob Kopp, created 2026-06-24, last push 2026-11-17; the
  recent commits are Liz Davis's). "Davis, 2026-10-26" is the header date of the FACTS2 pick script. The repo now also
  carries CMIP7 variants of the pick and trajectory scripts (`01B_…CMIP7…`, `03B_…CMIP7…`), after Zenodo v1 (10-21).
- **A3, sharpened from the repo code.** `scripts/interpolation/inputs/core_imbie_helpers.py` loads IMBIE 2023 (IMBIE3,
  E / W / G, 1979–2023), fits a quadratic to 4-yr means, and gives the value and slope at the last observation as the
  "historical boundary" of the annual trajectories; `reference_shifts_from_core_2005` converts 2005-referenced SEJ values
  to 1995–2014. So IMBIE anchors the FACTS2 trajectories, while the 2100 / 2200 / 2300 marginals in the Zenodo file
  still give P(AIS < 0) = 0.355 / 0.312 / 0.299 at 2100 (2 / 3.5 / 5 °C). Question: was the present-day imbalance used
  in building the marginals themselves?
- **Negative discharge, by sheet** (fraction of samples; minimum): Greenland 0.009–0.045 in every scenario × year (min
  −100 mm); East Antarctica only at 5 °C, 0.011 / 0.022 / 0.026 at 2100 / 2200 / 2300 (min −540 mm); West Antarctica
  none. Every cell's 5th percentile of discharge is positive, so all negatives are beyond the elicited 5th percentile.
- **Snowfall.** AIS accumulation median −583 / −588 / −617 mm at 2100 (+6 % from 2 to 5 °C), but its 5th percentile
  (largest gain) −895 / −1213 / −1545 (+73 %); at 2300 medians +7 %, 5th percentiles −3220 / −3930 / −4490 (+39 %).
  P(net AIS gain) falls with warming (2100: 0.355 / 0.312 / 0.299; 2300: 0.267 / 0.143 / 0.116), so the gain probability
  is largest where the snowfall tail is smallest.
- **12a, sharpened.** At 5 °C the SEJ's 5th / 25th / 50th / 75th / 95th percentiles reach 0.36 / 0.35 / 0.44 / 0.58 /
  0.58 of their 2100–2300 rise by 2200; every DAIS draw reaches 0.50–0.515. The test 2a miss is mostly between the 5th
  and 25th percentiles (0.044 of the 0.20 target), less in the upper bins.
- **Baselines** are answered in the instrument (p. 7): GSAT vs 1850–1900; ice relative to AR6 1995–2014, zero in 2005.
- **L27's Antarctic likelihood term is Frederikse 2020's AIS component;** IMBIE-2026 is out-of-sample in the GMD draft.

## ⚠ Correction to 12a after test 2b (2026-11-29, later; `outputs/sej25/README.md` test 2b)
The premise "DAIS's constant post-onset rate cannot slow like the SEJ's 5 °C upper tail" is withdrawn. An exact
linear-programme check (`python/sej25_lp_feasibility.py`) shows stock DAIS can match all three 5 °C cells at once,
2200 included, even with the L27 rows held at equal weight: at the inversion's bin resolution, the SEJ's 5 °C
distributions are a reweighting of constant-rate draws. What fails is PREDICTION: fitted on 2100 and 2300 only, the
minimum-information weights put 0.045 (of 0.20) between the SEJ's 5th and 25th percentiles at 2200. So the SEJ's
2200 marginal carries information the other two horizons do not, and the file (independent marginals per year) says
nothing about per-draw timing, which is what a pulse needs. Suggested wording for the email: "At 5 °C the SEJ's lower
quantiles rise less over 2100–2200 than over 2200–2300 and its upper quantiles more. If each draw kept its rank across
horizons, that would mean late onset for some draws and slowing for others. Is that intended, or a by-product of
eliciting each horizon separately? Is there any per-draw (or per-expert) timing information?"

## Second review of Marcus's draft (2026-11-29, session after test 2b): new facts from the marginals
Read from the committed `outputs/sej25/sej25_marginals.csv` (`python/sej25_marginals.py` @ 274223d); a direct scan of
the Zenodo CSV gives the same medians.
- **Greenland can gain mass too.** P(GrIS net < 0) is 0.05–0.13 in every cell (2 °C: 0.09 / 0.12 / 0.13 at
  2100 / 2200 / 2300; 3.5 °C: 0.07 / 0.06 / 0.08; 5 °C: 0.09 / 0.05 / 0.06). Under 2 °C it rises with time. Same
  question as A3 for Antarctica: is the net A + D + R per sample, with the gross fluxes nearly independent?
- **Greenland accumulation at 5 °C / 2200 looks wrong.** Median cumulative gross accumulation is 187 / 193 / 571 mm at
  2100 / 2200 / 2300 under 5 °C (25th percentile 239 / 397 / 741 is fine; 75th 137 / 148 / 397), so about 6 mm
  accumulates over 2100–2200 and 378 mm over 2200–2300. At 2 and 3.5 °C the median grows about 190 mm per century
  throughout (179 / 368 / 560; 184 / 374 / 564). A smaller oddity: median Greenland runoff at 2200 is higher at
  3.5 °C (647 mm) than at 5 °C (627). Ask before using the 2200 Greenland cells as targets.
- **Draft's snowfall bullet.** Its causal link runs the wrong way: the accumulation tail grows with warming (5th
  percentile +73 % from 2 to 5 °C at 2100) while P(net AIS gain) falls (0.355 / 0.312 / 0.299), so the gain
  probability is not produced by the snowfall tail.
- **Draft's first bullet.** "20th century observational constraints" is accurate for Antarctica (L27 fits Frederikse
  2020's AIS component from 1900). "In place of paleo constraints" applies to Antarctica only; Greenland's long-term
  part (the shipped tap: onset 4.69 K, V 5.64 m, τ 800 yr) was set from ice-sheet-model targets and is likelihood-inert.

## Correction (2026-11-30): when the CMIP7 scripts appeared and what they change
Checked against the repo history (`gh api repos/bobkopp/ice-sheet-sej-2025/commits`). The CMIP7 variants
(`01B_FaIR_to_SEJ_SCENARIO_SELECTION_CMIP7_…`, `03B_…_CMIP7.py`, `make_cmip7_si_long_tables.py`) arrived on 2026-10-26 in
Liz Davis's "reproducible metarepo" reorganization (`0c9298f`, reverted and restored the same day through PR #2). The
CMIP6 versions (`01_…`, `03_…`) arrived in the same commit, so the whole interpolation pipeline postdates Zenodo v1
(10-21); the CMIP7 scripts are not a later revision. What differs: `01B` reads CMIP7 FaIR GSAT files for the seven
pathways H, HL, L, LN, M, ML, VL instead of the CMIP6 SSPs and adds input checks (2000 / 2020 medians near the SEJ's
0.7 / 1.2 K); the selection method is unchanged. `03B` runs the same trajectory code (`run_family("CMIP7")`) with a
common-random-number seed keyed to FaIR sample ID. The script comments call the CMIP6 outputs canonical and send the
CMIP7 ones to SI tables. Neither touches the Zenodo Monte Carlo draws, which are what tests 1–2b and G1 use.

## Bob's reply (2026-11-30) and what the preprint answers
Bob's email (reply to Marcus's): bring in Kelly and Emma when new FACTS modules come up; for the SEJ, loop in Liz Davis
(Rutgers postdoc, much of the work on the new SEJ) and Roger Cooke (inversion of models onto SEJ results); build anything
new on the new SEJ (ESSOAr 10.22541/essoar.15011810/v1); fit the elicited percentiles rather than the Monte Carlo draws,
accounting for the correlation structure, perhaps most easily from the Monte Carlo samples.

**The "new SEJ" is the one every test used.** The preprint (posted 2026-11-06; `data/sej2025/preprint/`) cites Zenodo
23543612 as its data, and its Table 1 matches the Monte Carlo file. Q14 closed: citable as the ESSOAr preprint.

Answered by the preprint and the Zenodo expert workbook (details in `outputs/sej25/README.md`, last section):
- **A3 (net from processes):** combined with the 2018 SEJ's elicited dependence (Bamber et al. 2019; vine copula; Text S5,
  Table S9). Not conditioned on IMBIE, which enters only the time series (historical path and end-of-record rate).
- **A4 (tails):** beyond each item's 5th / 95th percentiles the samples spread uniformly to the classical model's
  intrinsic range (10 % beyond the panel's outermost answers); that is where the negative gross fluxes come from. WAIS
  discharge and runoff are floored at zero; EAIS and Greenland are not. ⇒ question for Liz Davis.
- **A5 (dependence across years / scenarios):** none elicited. Across 2050–2300 it is imposed from DeConto et al. 2021
  (Antarctica) and fitted ISMIP6 (Greenland), Table S12; scenarios are mixed by inverse-distance weighting.
- **Q9b, which DM:** performance-weighted, statistical-accuracy cut-off 0.1 (six weighted experts per panel).
- **Q9b, likelihood or inversion:** Bob: fit the elicited percentiles (inversion targets).
- Still open: Q9 (double counting), Q11 (the record-excluded gain tail), Q12 / 12a (per-draw timing), 12b (SH
  amplification answers), the Greenland baseline rate (0.88 vs IMBIE 0.69 mm/yr over 2005–2023), and the suspect GrIS
  5 °C / 2200 accumulation cell.

**What "elicited percentiles + Monte Carlo correlation" gives for Ladrillo** (`python/sej25_lp_elicited.py`):
- No Ladrillo output is an elicited item (DAIS has one Antarctic volume; Greenland is net only), so the targets are the
  5 / 50 / 95 of the AIS and GrIS nets computed from the samples. That uses the 2018 dependence, as Bob suggests.
- At those percentiles stock DAIS fits all nine record-allowed cells exactly with L27's rows at equal weight. The 11-29
  cross-warming conflict sat in the 25 / 75 bins, which were not elicited. The bin below the elicited 5th percentile is
  empty in every cell (elicited 5th percentiles −271 to −919 mm; record-allowed draws start at +26 to +175 mm).
- The samples carry no dependence across horizons or scenarios, so the timing of a calibrated draw (what a pulse needs)
  comes from DAIS and the inversion's prior.

**Questions for Liz Davis (from the Zenodo workbook), when Marcus writes:**
1. Are the DM's per-item 5 / 50 / 95 (the Excalibur output) available? The record has the expert answers only.
2. The workbook's tab names are swapped against the answer blocks (tab "GrIS" holds WAIS / EAIS answers). What are the
   495 unlabelled rows below the expert rows in tab "AIS"?
3. Why are WAIS discharge and runoff floored at zero while EAIS and Greenland keep negative gross fluxes? SI Text S2 says
   the support was made "compliant with physical constraints (for example, runoff and discharge must be non-negative)".
4. (From the SI, added later 11-30.) Two cells depart from Table S9: at 5 °C / 2100, the cell where the 2018 dependence
   was elicited, Greenland accumulation's correlations differ (GA–WA −0.15 vs +0.22, GA–EA 0.07 vs 0.20); at 3.5 °C / 2300,
   WR–ED is 0.19 vs 0.35. The other seven cells reproduce S9 within 0.05. Was a different structure used there?
5. EAIS runoff is not in Table S9 and is independent of every other process in the file. Intended?

**Which "Monte Carlo samples" did Bob mean for the correlation structure?** The Zenodo file carries only the 2018
within-cell dependence (Table S9). FACTS2's coupled trajectories (Bob's repo) add the across-year dependence of Table S12
from DeConto et al. 2021 / fitted ISMIP6 (2100–2300 WAIS rank correlation 0.81 at 2 °C, 0.47 at 5 °C). Targeting the
second would make that model-derived time structure part of a Ladrillo calibration. Worth asking Bob before building.

## Liz Davis's reply (2026-11-30) and the FACTS2 SEJ module
Liz (email pasted by Marcus): the `bobkopp/ice-sheet-sej-2025` repo and Zenodo 23543612 (v1, 2026-10-21) are still the
versions to use; the FACTS2 module `github.com/liz-davis/SEJ2025-icesheets` is in development (runs on its own, passes
outputs back to FACTS2, some manual configuration). She asked Marcus for the AGU poster and/or the manuscript preprint.

Checked the same day (`gh api`, Zenodo API; nothing downloaded):
- Our Monte Carlo file is md5-matched to that v1 record, so every SEJ test is on the version she names. Bob's repo has no
  commit after 2026-11-17 (Liz's edit to `02_TEMPORAL_COUPLING_…_MAXDET.py`), so the copy of that script read on 11-30
  is current.
- **The module samples whole rows from a pre-coupled file**, `data/input/monte_carlo_sej_samples/
  SEJ25_emulandice2050_recoupled_by_warming.csv` (Git LFS, 111,674,615 B, sha256 `abff3e44…`; repo HEAD `831b388`,
  2026-11-24): 50,000 rows × 208 columns, the output of Bob's 02 coupling script. Within one warming scenario a row is a
  trajectory (E / W / G at 2050, 2100, 2200, 2300, with the emulandice 2050 anchor attached); its README says rows are not
  matched across warming scenarios. It also carries the IMBIE-fit 2023 level, rate and acceleration per scenario.
  `sampling.py` (`sample_coupled_rows`) never samples components or years independently.
- **That file is not in the Zenodo record** (12 files: the Monte Carlo CSV, emulandice1.zip, the two temporal-correlation
  zips, CMIP7 FaIR trajectories, the workbook, instrument, process drivers, SA_Inf_MAPE.csv, slides, training list,
  ssp_fair2_FACTS2.zip). FACTS2's module requirements ask for archived input data with a DOI, so a later Zenodo record is
  likely but not stated.
- So the "which Monte Carlo samples" question now has two concrete objects: the Zenodo file (Table S9 within a cell) and
  the module's coupled file (S9 + S12 + emulandice 2050 + the IMBIE boundary). `sej25_temporal_corr.py` rebuilt the
  second; the coupled file would check that rebuild (0.87 / 0.81 / 0.68 at 2 / 3.5 / 5 °C) and settle the unknown
  emulandice 2050 E–W correlation. Download not yet approved.

### The coupled file, measured (2026-12-09; Marcus approved the download)
Results in `outputs/sej25/README.md` (last section), CHANGELOG 2026-12-09c.
- The file is the Zenodo samples with each scenario × year block reordered intact; within a scenario a row is a
  trajectory. Emulandice 2050 E–W correlation 0.065–0.069.
- Antarctic total 2100–2300: 0.86 / 0.80 / 0.57 (2 / 3.5 / 5 °C) against our rebuild's 0.87 / 0.81 / 0.68. At 5 °C the
  difference is in the cross-sheet cross-year entries (E2100–W2300 0.28 in the file, 0.45 in the max-determinant
  completion that the coupling script also builds as its target), which its swap refinement weights 0.10.
- So a FACTS2-trajectory target at 5 °C sits near reservoir + lag (0.53) and well below stock DAIS (0.84).

**Question for Liz Davis (new):** at 5 °C the coupled file's cross-sheet cross-year correlations end 0.06–0.17 below the
completed target `R` of `02_TEMPORAL_COUPLING_…_MAXDET.py`, which takes the Antarctic total's 2100–2300 rank correlation
from 0.68 (target) to 0.57 (file). Is the realized file the intended coupling, or the target? And will the coupled file
be archived with a DOI (the module is in development; the Zenodo record does not contain it)?
