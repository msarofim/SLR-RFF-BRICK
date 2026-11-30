# Handoff 2026-11-30: SEJ 2025 Greenland test G1, its check, the net-gain tails by process, and the Bob email

Session 953359db (launched from FaIRtoFrEDI; all work in SLR-RFF-BRICK `ladrillo-dev`, commits `c61bc7a`…`f9a9b10`,
all pushed). It picked up from `handoff_2026-11-29c_sej25_test2b.md`. Read with `~/.claude/CLAUDE.md`, CHANGELOG entries
2026-11-29d, 29e, 30 and 30b, `outputs/sej25/README.md` (product folder: file map; sections "Test G1", "Test G1 checked…",
"The SEJ's Antarctic net-gain draws…"), `notes/sej25_questions_for_bob_2026-11-29.md` (last three sections), and the
memories `sej2025_vs_ladrillo_gis` (via `INDEX_gis.md`) and `sej2025_vs_ladrillo_dais` (sections 11-29 d and 11-30).
Units: mm SLE relative to 2005 (the SEJ's zero) unless stated; GSAT in °C above 1850–1900.

## 1. What was worked on

**A. Barriers to calibrating DAIS and Greenland on observations plus the SEJ 2100/2200 points** (answered in chat; no
runs). Shared: the SEJ is an output distribution (likelihood vs probabilistic inversion vs melding); double counting
(experts saw present-day rates; the repo's trajectories anchor to IMBIE 2023); net-gain tails the record excludes;
marginals only (no per-draw timing); which quantiles and which decision maker. DAIS: λ / T_crit unsampled under
`--cut-fastdyn`, the paleo T_on prior, multimodality. Greenland: the tap is fixed and likelihood-inert; no
within-scenario spread DOF (08-23 ruling); NH amplification.

**B. Test G1, Greenland reachability** (`julia/sej25_gis_reach.jl`, `python/sej25_gis_reach_summary.py`; 102k runs,
byte-identical rerun). The module never gains mass; under the 1979–2023 record (IMBIE 2026, 1.816 ± 0.13 cm) 72–76 % of
the SEJ at 2 °C lies above every L27 draw; the prior reaches the SEJ's 2100 middle only by losing ≥ 4.3 cm over
1979–2023; a tap with onset 1.5–1.8 K (the design floor binds) reaches the SEJ at 2300; the shipped tap moves the
5 °C / 2 °C ratio away from the SEJ (2300: 3.60 vs SEJ 1.81).

**C. G1 checked** (Marcus: "our median was designed to match the literature"). `julia/sej25_gis_ssp_check.jl`: same
draws and code path reproduce G1 to the digit, and on the FaIR mean SSP files give 6.40 / 7.49 / 10.06 cm at 2100 vs
the paper's joint arm 6.23 / 7.31 / 9.84. L27 is 0.79–0.97× the model-based literature median at 2100 (FittedISMIP,
emuGrIS, MAGICC-SLR; `benchmark/reference/_fixed/literature_rows.csv`). The SEJ 2 °C median (15.5 cm at 2100) is
1.6–2.4× those, about 5× PROTECT SSP1-2.6 at 2200–2300; Bamber 2019 (FACTS bamber19) is at the SEJ's level (13.8 cm).
FaIR ssp126 holds 1.8–1.9 °C to 2300, so it is the closest SSP to the SEJ's 2 °C path.

**D. What makes the SEJ's net-gain tails** (`python/sej25_gis_gain_decomp.py`, `python/sej25_ais_gain_decomp.py`; both
rerun byte-identical). Share of the move into gain (mean over gain draws minus mean over all):
- Greenland: snowfall 26–58 % at 2100, 5–15 % at 2200–2300; runoff 56–69 % after 2100; discharge 17–38 %.
- Antarctica: discharge 57–73 %, snowfall 22–36 %, runoff 2–9 %. P(AIS gain) tracks P(cumulative discharge below
  today's rate) in every cell (0.35 / 0.40 at 2 °C 2100; 0.12 / 0.14 at 5 °C 2300); the share with more snowfall than
  today stays 60–72 %. That is why P(gain) falls with warming.
- Median Antarctic accumulation rises about 6 % from 2 to 5 °C at 2100.

**E. Bob email, three review rounds** (Marcus drafts; I suggested edits). The latest draft (v3, 11-30) checks out
numerically. Outstanding suggested edits: "Greenland melt" → "contribution"; East Antarctic negative discharge max is
2.6 % (draft says 3 %); "cumulative discharge is below what today's rate would give"; closing sentence should not put
Greenland under DAIS. Proposed wording for the double-counting bullet (Marcus's two-step idea):
> I think we would use the SEJ in place of paleo constraints, but still keep the 20th century observational constraints
> - or would that still be double counting? Our current posterior can't reach much of the SEJ range, so I think we'd
> first need a new calibration with broader priors, and then use probabilistic inversion to reweight it toward the SEJ
> (though the net-gain tails would still conflict with the observed record).
Whether the email was sent is unknown.

**F. Explained likelihood vs target distribution** (chat): an SEJ likelihood term (the planned joint calibration)
gives projections narrower than the SEJ and zero weight to record-excluded tails; probabilistic inversion (tests 2a/2b,
Fuller, Wong & Keller 2017) reproduces the SEJ spread where reachable; Bayesian melding (Poole & Raftery 2000) is a
middle route. Bob's 11-29 email meant inversion.

**G. CMIP7 scripts in Bob's repo** (checked via `gh api`): `01B` / `03B` / `make_cmip7_si_long_tables.py` arrived
2026-10-26 in the same commit as the CMIP6 versions (`0c9298f`, Liz Davis's metarepo reorganization). `01B` only swaps
the FaIR inputs to the seven CMIP7 pathways (H, HL, L, LN, M, ML, VL) and adds input checks; `03B` runs the same
trajectory code with a sample-keyed random stream. CMIP6 outputs are canonical; CMIP7 go to SI tables. Neither changes
the Zenodo draws we use. ⚠ My earlier statement that the CMIP7 variants were a post-v1 revision was wrong (corrected in
the Bob list, `f9a9b10`).

## 2. Decisions and rationale

- **"yes, run the Greenland reachability test"** → G1 as designed (expectations E1–E4 written after the 20-draw smoke
  run, before the full run; all held). The tap design floor (1.5 K onset) was chosen to keep the tap out of the record;
  it binds.
- **The G1 check was run rather than argued**, per the push-back rule: regression against G1, the production
  projection, and the literature. Result: G1 stands; the gap is between the SEJ and the process models.
- **No snowfall term built** for Greenland or Antarctica. The decompositions show snowfall is the minority driver of
  both gain tails; test 1 already measured the Antarctic version (≤ 39 mm of gain vs the SEJ's 5th percentile −271 mm).
- **Net = A + R + D check uses the 3-significant-figure rounding bound per row** in the Antarctic script (a fixed
  20 mm tolerance failed at E 5 °C / 2300, 94 mm, where discharge reaches 11,900 mm; every row is within the bound).

## 3. Files (all committed and pushed unless noted)

- New: `julia/sej25_gis_reach.jl`, `julia/sej25_gis_ssp_check.jl`; `python/sej25_gis_reach_summary.py`,
  `python/sej25_gis_gain_decomp.py`, `python/sej25_ais_gain_decomp.py`.
- Outputs: `outputs/sej25/sej25_gis_reach_{summary,sep,joint,tails}.csv`, `sej25_gis_ssp_check.csv`,
  `sej25_gis_gain_decomp.csv`, `sej25_ais_gain_decomp.csv`; README sections and file-map rows; CHANGELOG 29d/29e/30/30b.
- `notes/sej25_questions_for_bob_2026-11-29.md`: second email review (11-29) and the CMIP7 correction (11-30).
- Local only (git-ignored, regenerable): `outputs/sej25/sej25_gis_reach_draws_*.csv`, `log_sej25_gis_reach_*.txt`,
  `log_sej25_gis_ssp_check.txt`.
- Memory: `sej2025_vs_ladrillo_gis` (new; G1 + the 11-30 check and Greenland decomposition), pointer in `INDEX_gis.md`
  (9.8 KB); `sej2025_vs_ladrillo_dais` (sections 11-29 d and 11-30, the Antarctic decomposition). ⚠ `INDEX_ais.md` is
  17,816 B of its 18,432 B ceiling: split it before adding a line.
- Not from this session, left alone: SLR-RFF-BRICK's modified `data/RFF-SP-emissions/csv/INPUTS.manifest.json` and the
  untracked vv `fair_cube_gmst_*` CSVs; FaIRtoFrEDI's untracked files.

## 4. Open items and next steps

1. **Marcus:** finish and send the Bob email (edits in §1E). The answers that change the work: A3 (how A / R / D were
   combined into a net; the A–D dependence largely sets the Antarctic gain tail), Q9 / Q9b (double counting; likelihood
   vs inversion), the Greenland baseline rate (0.88 mm/yr implied vs IMBIE 0.69 over 2005–2023).
2. **Marcus decides** (carried): reservoir / lag in DAIS scope or stock DAIS on all nine cells; for Greenland, (a) the 2100
   conflict with the record (cut the SEJ or let it pull against IMBIE), (b) freeing and sampling the tap with onset below
   1.5 K, (c) reversing the 08-23 between-scenario criterion.
3. **Calibration design** (Marcus's two-step idea in §1E): new calibration with broader priors (paleo dropped), then
   probabilistic inversion onto the SEJ (or its record-allowed part). Mechanics from the 11-29b handoff still apply
   (`julia/calibrate_mcmc_ext.jl`; free λ / T_crit from `--cut-fastdyn`; consider Torch).
4. **Possible measurements, not approved:** LP on the elicited 5/50/95 only; observational leverage by horizon (to size
   the double-counting overlap); a Greenland tap design with the onset floor below 1.5 K; sensitivity of P(AIS gain) to
   the A–D dependence (re-pair the marginals with a stronger rank correlation).
5. **Carried, unchanged:** pulse implication of an early SEJ onset (11-29b item 4); panel F DeConto / Bamber rows and
   the 11-27b items.

## 5. Non-obvious state

- **Julia project is `julia_v2`**: `julia --project=julia_v2 julia/<script>.jl`. `--project=.` fails to load CSV.
- **The IMBIE 2026 Greenland file has a `#` comment header**: `pd.read_csv(path, comment="#")`. IMBIE offsets: 2005 sits
  0.08 cm below the 1995–2014 mean; 2005 → 2015 adds 0.78 cm (for comparing with PROTECT / ISMIP6, which are rel 2015).
- **Literature comparators** live in `benchmark/reference/_fixed/literature_rows.csv` (FACTS on the shared FaIR 2.2.4
  calib 1.6.0 driver; MAGICC-SLR Nauels 2025); PROTECT summaries in `outputs/protect_greenland_gis_summary.csv`.
- **The G1 driver reads HEAD at write time**: don't commit while it runs (only the summary script's provenance was
  regenerated, `3f4e0fa`).
- **"Today's rate"** in the decompositions = the instrument's baseline rates carried forward from 2005 (GrIS 650 / −500 /
  −470; WAIS 970 / −1070; EAIS 1075 / −1105 Gt/yr; 362.5 Gt/mm); the instrument gives no Antarctic runoff rate.
- **The SEJ's 5 °C / 2200 Greenland accumulation cell is suspect** (median −193 vs −368 at 2 °C); see the dais memory 11-29 d.
- Copies of Bob's repo scripts fetched for the CMIP7 diff are in the session scratchpad (temporary, untrusted; not needed).
