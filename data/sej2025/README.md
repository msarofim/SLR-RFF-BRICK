# SEJ 2025 ice-sheet Monte Carlo samples (external data)

**Source:** Kopp R., Bamber J., Oppenheimer M., Davis E., Nane G., Cooke R., Aspinall W., "Structured-expert judgement
projections of the ice-sheet contribution to future sea-level rise", Zenodo dataset v1, published 2026-10-21,
DOI 10.5281/zenodo.23543612, CC-BY-4.0. Manuscript not yet published (README of github.com/bobkopp/ice-sheet-sej-2025:
"Publication metadata pending").

**File:** `SEJ_2025_Monte_Carlo_Data.csv` (Zenodo name `SEJ 2025 Monte Carlo Data.csv`, renamed only to drop spaces).
Downloaded 2026-11-29; 54,375,946 bytes; md5 `e2ae69dfe6abd1b0c4c7797473842029` (matches Zenodo). Not modified.

**Format:** CR line endings (no LF); read with `pandas.read_csv(path, lineterminator="\r")`. 50,000 rows × 117 columns,
no missing values. Values carry 3 significant figures.

**Columns:** `<sheet><process><scenario>_<year>`.
- sheet: `E` East Antarctic, `W` West Antarctic, `G` Greenland; `SLR<scen>_<yr>` is the sum E + W + G.
- process: `A` accumulation, `D` discharge, `R` runoff; no process letter = the ice sheet's net total (= A + D + R to rounding).
- scenario: `2`, `35`, `5` = GSAT reaching 2.0 / 3.5 / 5.0 °C in 2100, constant after (paths in the FACTS2 pick script:
  0.7 °C in 2000, 1.2 in 2020, then 1.7 / 2.0 / 2.5 in 2050).
- year: `21` = 2100, `22` = 2200, `23` = 2300 (instrument p. 10, e.g. `GrA-2-22`). The repo README's 2150 values come
  from its interpolated trajectories.

**Units:** mm of sea-level equivalent, cumulative relative to the AR6 1995-2014 baseline, zero in 2005 (instrument p. 7;
1 mm = 362.5 Gt of ice above flotation). The medians and 5–95 % ranges of `SLR2_21`, `SLR2_23`, `SLR5_21`, `SLR5_23` match the
repo README's cm values (e.g. `SLR2_21` 230 [−164, 755] mm ↔ 23 [−16, 76] cm).

**Findings from the file (measured 2026-11-29; `python/sej25_marginals.py` → `outputs/sej25/sej25_{marginals,dependence}.csv`):**
- Columns for different years and different scenarios are sampled **independently** (Spearman |ρ| ≤ 0.01 for every pair).
  A row is not a trajectory; the file gives marginals per scenario × year. Temporal coupling is applied downstream (FACTS2
  stage 02, DeConto 2021 and fitted-ISMIP6 correlation matrices).
- Within a scenario × year: E–W Spearman 0.42 (2 °C, 2100) and 0.53 (5 °C, 2300), with upper-tail dependence
  P(W > p95 | E > p95) = 0.42–0.52; Greenland is nearly independent of both (|ρ| ≤ 0.08). A–D Spearman −0.25 (E), −0.2 (W).
- `A` and `D` are **gross cumulative fluxes** from 2005 (confirmed by the instrument, which showed experts baseline rates:
  WAIS accumulation 970 / discharge −1070 Gt/yr, EAIS 1075 / −1105, GrIS 650 / runoff −500 / discharge −470; pp. 8, 13, 18).
  Experts gave 5 / 50 / 95 percentiles per process; totals were optional (p. 9).
- The net spread equals what the gross-flux spreads and their weak correlation produce (EAIS 2 °C 2100: sd A 91, D 105,
  R 20, ρ −0.25 ⇒ 122 mm vs the measured net sd 124 mm).
- P(AIS = E + W < 0): 0.355 / 0.312 / 0.299 at 2100 and 0.267 / 0.143 / 0.116 at 2300 (2 / 3.5 / 5 °C).
- Median AIS accumulation barely depends on warming (2100: −583 / −588 / −617 mm; 2300: −1772 / −1794 / −1904);
  median AIS discharge does (2300: 2171 / 2870 / 3750 mm).

## Other files from the same record (downloaded 2026-11-29, Marcus's OK; each in its own folder, md5 match)
- `instrument/ICE_SHEET_SEJ_elicitation_instrument.pdf` (570,979 bytes, md5 `ee2e16138a9ebf358a9d7324f8e266d0`): the
  calibration questions, the target-question conventions above, the rationale questions, and the SH / NH polar
  amplification each expert assumed (p. 36).
- `process_drivers/2025_SEJ_Elicitation_Responses_Process_Drivers.csv` (8,466 bytes, md5 `e5acad8a3b26533e55de0ee181cbc3bf`,
  CR line endings): categorical answers on the dominant SMB, ocean and dynamical processes per sheet, scenario and
  century. No timescale information.
