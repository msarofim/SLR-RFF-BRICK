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
| questions for Bob Kopp | `notes/sej25_questions_for_bob_2026-11-29.md` |
| quarantined first test 1 run | `outputs/quarantine/20261129_sej25_wide_kappa_level/README.md` |

## Test 1 (2026-11-29): which SEJ values can DAIS produce?
Three ensembles on the SEJ's three GSAT paths (FaIR ssp245 mean to 2020, then 2.0 / 3.5 / 5.0 °C in 2100, flat to 2300):
L27 (2,000 draws), the AIS priors as coded in the L27 calibration (10,000), and a wide design (10,000: λ log-uniform
1e-3–0.2 m/yr, T_crit −18 to −12 °C, κ 0–0.15 /K at fixed present-day precipitation). "Record" = AIS 1979–2023
within ±3σ of IMBIE 2026 (1.328 ± 0.14 cm), a crude screen. AIS in mm SLE relative to 2000 on both sides (the SEJ's
reference year is assumed, not stated). Every output was run twice and is byte-identical.

- **The SEJ's net-gain tail is out of reach once the record is imposed.** DAIS can gain ice (prior, unscreened:
  P(AIS < 0 at 2100, 2 °C) 0.24 vs the SEJ's 0.355), but those draws gain ice today: their 1979–2023 change has a
  median z of −68 against IMBIE, and P(gain) stays 0.12–0.15 even within ±20σ. Under the ±3σ screen, 29–41 % of the
  SEJ's 2 °C / 2100 distribution lies below every DAIS draw (L27 0.41, prior 0.35, wide 0.29).
- **Snowfall sensitivity does not close it.** In the wide design, record-passing draws with κ 0.085–0.15 /K (above the
  prior's bound) reach net gains of at most 37 mm by 2100 (SEJ 5th percentile −271 mm); no record-passing draw falls
  below the SEJ's 5th percentile in any scenario × year. DAIS's median gross accumulation already rises more with
  warming than the SEJ's: L27 2 → 5 °C +13 % by 2300 (−1352 → −1529 mm) vs the SEJ's +7 % (−1772 → −1904).
- **The upper tail needs λ above the paleo range.** At 5 °C, 16–18 % of the SEJ's 2200 / 2300 distribution lies above
  every record-passing L27 draw, and 7 % above every wide draw with λ and T_crit inside the paleo range. Of the
  record-passing wide draws above the SEJ's 95th percentile at 5 °C / 2300, the 5th–50th percentile of λ is
  0.047–0.103 m/yr, against a paleo maximum of 0.029.
- **The middle disagrees in the other direction.** L27's medians are 49 / 299 / 493 mm at 2100 (2 / 3.5 / 5 °C) vs the
  SEJ's 75 / 142 / 177: L27 is lower at 2 °C and 2.1–2.8× higher at 3.5–5 °C, because the paleo threshold fires
  near 2.5 °C global with λ ≈ 1 cm/yr. The difference of medians between 5 and 2 °C at 2100 is 443 mm in L27 and
  103 mm in the SEJ (a difference of medians: the SEJ file carries no per-draw link between scenarios).
- OHC for the idealised paths moves L27's AIS by < 2 % (swap test). Four wide draws (λ ≈ 0.18–0.20, T_crit < −17)
  exhaust the ice sheet and fail; they would fail the record screen anyway.
