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
- year: `21` = 2100, `23` = 2300. `22` is read as **2200** because the FACTS2 pick script lists the SEJ endpoints as
  "2100 / 2200 / 2300"; the repo README quotes 2150 values, which come from its interpolated trajectories. **Unconfirmed**
  until the elicitation instrument is read.

**Units:** mm of sea-level equivalent. The medians and 5–95 % ranges of `SLR2_21`, `SLR2_23`, `SLR5_21`, `SLR5_23` match the
repo README's cm values (e.g. `SLR2_21` 230 [−164, 755] mm ↔ 23 [−16, 76] cm).

**Findings from the file (measured 2026-11-29; script output in the session, not yet committed as a script):**
- Columns for different years and different scenarios are sampled **independently** (Spearman |ρ| ≤ 0.01 for every pair).
  A row is not a trajectory; the file gives marginals per scenario × year. Temporal coupling is applied downstream (FACTS2
  stage 02, DeConto 2021 and fitted-ISMIP6 correlation matrices).
- Within a scenario × year: E–W Spearman 0.42 (2 °C, 2100) and 0.53 (5 °C, 2300), with upper-tail dependence
  P(W > p95 | E > p95) = 0.42–0.52; Greenland is nearly independent of both (|ρ| ≤ 0.08). A–D Spearman −0.25 (E), −0.2 (W).
- `A` and `D` look like **gross cumulative fluxes**, not changes: their medians grow nearly linearly with time
  (EAIS `A`, 2 °C: −314, −656, −980 mm at 2100 / 2200 / 2300) and Greenland `D` (143 mm by 2100 ≈ 520 Gt/yr over a century)
  is of the order of present-day gross discharge. The reference year is consistent with 2000 but is not stated.
- The net spread equals what the gross-flux spreads and their weak correlation produce (EAIS 2 °C 2100: sd A 91, D 105,
  R 20, ρ −0.25 ⇒ 122 mm vs the measured net sd 124 mm).
- P(AIS = E + W < 0): 0.355 / 0.312 / 0.299 at 2100 and 0.267 / 0.143 / 0.116 at 2300 (2 / 3.5 / 5 °C).
- Median AIS accumulation barely depends on warming (2100: −583 / −588 / −617 mm; 2300: −1772 / −1794 / −1904);
  median AIS discharge does (2300: 2171 / 2870 / 3750 mm).
