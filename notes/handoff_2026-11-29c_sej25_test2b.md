# Handoff 2026-11-29c: SEJ 2025 test 2b (finite reservoir, lagged onset) and the email review

Session 2d4c513f (launched from FaIRtoFrEDI; all work in SLR-RFF-BRICK `ladrillo-dev`, commits `bdd4e54`…`ff0fb84`,
pushed). It picked up from `handoff_2026-11-29b_sej25_tests.md`. Read with `~/.claude/CLAUDE.md`, CHANGELOG
2026-11-29c, `outputs/sej25/README.md` (product folder: file map, test 2a with its revision, test 2b pre-registration
and results), and the memory `sej2025_vs_ladrillo_dais` (section "11-29 (c)", linked from `INDEX_ais.md`).
Units: AIS in mm SLE relative to 2005 (the SEJ's zero), GSAT in °C above 1850–1900.

## 1. What was worked on

**A. Review of Marcus's draft email to Bob Kopp** (he pasted it mid-session; whether it was sent is unknown). Facts
checked against the files and the SEJ repo are appended to `notes/sej25_questions_for_bob_2026-11-29.md` (two new
sections at the end). In brief:
- The repo is Bob's (github.com/bobkopp/ice-sheet-sej-2025, created 2026-06-24, last push 11-17, commits by Liz
  Davis). "Davis, 2026-10-26" is the date of the FACTS2 pick script. The repo now has CMIP7 variants, after Zenodo v1.
- "Keep … IMBIE" is inaccurate: L27's Antarctic likelihood term is Frederikse 2020; IMBIE-2026 is out of sample.
- Negative discharge: Greenland in every cell (≤ 4.5 %, min −100 mm) and East Antarctica at 5 °C (≤ 2.6 %, min −540 mm),
  all beyond the 5th percentile. West Antarctica never.
- The baselines question is answered by the instrument (p. 7).
- Snowfall: the median barely moves (+6 % from 2 to 5 °C at 2100), its 5th percentile (largest gain) grows 73 %, and
  P(net Antarctic gain) FALLS with warming (0.355 / 0.312 / 0.299 at 2100), so the gain probability does not come from
  the snowfall tail. The repo's trajectory code anchors to IMBIE 2023 (`scripts/interpolation/inputs/core_imbie_helpers.py`),
  which sharpens A3.
- Recommended adding back, in order: double counting (Q9), what "probabilistic inversion onto Ladrillo" means (Q9b),
  the 5 °C timing question (Q12a, in its CORRECTED wording, see below), which decision maker + SH polar amplification,
  citation timing.
- ⚠ The first Q12a wording given to Marcus in chat ("wider than any path linear from 2100 to 2300 can give") is WRONG
  (test 2b LP). He was told; the corrected wording is in the Bob list, section "Correction to 12a after test 2b".

**B. Test 2b: can a finite reservoir or a lagged onset give DAIS the SEJ's 5 °C timing?**
- Diagnosis first: test 2a's held-out 5 °C / 2200 miss sits mostly in the SEJ's 5–25 % bin (0.044 of 0.20). Every DAIS
  draw reaches 50–51.5 % of its 2100–2300 rise by 2200; the SEJ's 5th / 25th percentiles reach ~36 %, its 75th / 95th
  ~58 %. A reservoir (concave paths) cannot fill the low bin, so a lagged onset (convex paths) was added.
- `julia/antarctic_icesheet_resv_component.jl`: fork of the magdep component with R0 (rate λ(1 − F/R0), F = cumulative
  fast loss) and τ (first-order lag of the onset trigger). R0 = ∞ and τ = 0 are literal skips.
- Design: 125 L27 rows × 480 box candidates (λ logU 1e-3–0.2, T_crit U −18 to −12, R0 logU 0.3–50 m, τ logU 3–300 yr;
  seed 20261201), four arms on shared draws (control = stock, resv, lag, both), three SEJ paths. 720k runs.
- **Pre-registered held-out 2200 test: every arm fails** (5 °C worst bin error 0.166 / 0.181 / 0.124 / 0.114 for control
  / resv / lag / both vs a line of 0.020; same at half density). Predictions 1–2 held, 3 partly.
- **Post hoc exact LP** (`python/sej25_lp_feasibility.py`): stock DAIS fits all three 5 °C cells exactly with rows at
  equal weight. Test 2a's "structural timing limit" is withdrawn: the miss is a PREDICTION failure (2100 + 2300 do not
  determine 2200). The exact-fit conflict is across warming levels (2 °C cells + 5 °C / 2300, ~0.05 probability mass;
  every single-scenario subset is exact). Reservoir + lag removes it with rows reweighted, not with rows fixed (0.084).
  Test 2a's exact `joint` fit was draw-dependent. Implied (λ, T_crit) replicate (P(g_crit < 2 °C) 0.73–0.74).

## 2. Decisions and rationale

- **"Continue work" read as approval of the 11-29b handoff's proposed step 2** (scope a finite reservoir). The lag arm
  was added by me on the bin diagnosis, and flagged as such; it is scoping, not a build into any calibration.
- **Choices made in the component, all open:** the reservoir is drawn down by the fast-dynamics term only; the lag
  smooths the surface-temperature trigger (the ocean-temperature inputs on the SEJ paths are SSP stand-ins); the term
  still switches off below T_crit; the R0 and τ boxes.
- **Pass criterion written before the run** (README): an arm passes if its worst held-out 2200 error ≤ the control's
  larger error at 2 and 3.5 °C (an ordering between measured quantities), and the verdict holds at half density.
- **The LP is labelled post hoc** everywhere it appears. It was added because the IPF stalled at near-identical residuals
  in every arm, which the global rules treat as a bug signal.
- **Pending Marcus:** keep the reservoir / lag terms in scope, or plan the joint calibration with stock DAIS fitted to
  all nine cells (after Bob answers A3)? Asked at the end of the session; no answer yet.

## 3. Files

- **Committed (SLR-RFF-BRICK ladrillo-dev):** `julia/antarctic_icesheet_resv_component.jl`, `julia/sej25_resv_gate.jl`,
  `julia/sej25_resv.jl`; `python/sej25_pi_resv.py`, `python/sej25_lp_feasibility.py`;
  `outputs/sej25/pi_resv_n125k480/sej25_pi_{fit,params}.csv`, `sej25_lp_feasibility.csv`; `outputs/sej25/README.md`
  (file map, test 2a revision, test 2b pre-registration + results); `notes/sej25_questions_for_bob_2026-11-29.md`
  (two sections appended); CHANGELOG 2026-11-29c; `.gitignore` (test 2b candidates and logs).
- **Local only (git-ignored, regenerable):** `outputs/sej25/sej25_resv_cands_n125k480_c{1..6}of6.csv` (807 MB in all;
  the long provenance string on every row is most of it), `outputs/sej25/log_sej25_resv_c*of6.txt`,
  `outputs/sej25/pi_resv_n125k480/sej25_pi_weights.csv` (612 MB).
- **Memory:** `sej2025_vs_ladrillo_dais` (the "TIMING limit" line marked withdrawn; new section 11-29 (c)); the
  `INDEX_ais.md` pointer line revised in place. ⚠ `INDEX_ais.md` is 17,816 B of its 18,432 B ceiling: split it before
  adding anything.
- **Not from this session, left alone:** SLR-RFF-BRICK's modified `data/RFF-SP-emissions/csv/INPUTS.manifest.json` and
  the untracked vvHL/vvH/vvL/vvML `fair_cube_gmst_*` CSVs; FaIRtoFrEDI's untracked files.

## 4. Open items and next steps

1. **Marcus:** send (or revise) the Bob email. Use the corrected Q12a wording from the Bob list.
2. **Marcus decides:** reservoir / lag in scope, or stock DAIS with all nine cells. Measured facts for the decision:
   neither term is needed to represent the 5 °C timing; the only exact-fit conflict for stock DAIS is ~0.05 probability
   mass across warming levels; reservoir + lag removes it only if L27 rows may be reweighted (i.e. if the SEJ is allowed
   to move the observationally calibrated parameters).
3. **Joint calibration (test 2), when Bob answers A3 / Q9 / Q9b:** target all three horizons (2200 carries information
   2100 and 2300 do not). Mechanics from the 11-29b handoff: `julia/calibrate_mcmc_ext.jl` runs 1850–2026; an SEJ term
   needs the three SEJ paths run to 2300 inside `logposterior` (add before `return ll + lp`, near line 1880; ~20 ms per
   evaluation); λ and T_crit must be freed from `--cut-fastdyn`. Consider Torch before launching.
4. **Possible measurement, not started:** which part of the SEJ drives the cross-warming conflict (the 2 °C upper tail or
   the 5 °C lower tail), e.g. LP subsets at the bin level. Only worth doing if item 2 goes toward stock DAIS.
5. **Pulse implication (11-29b item 4), still unmeasured:** with onset below 2 °C global (p ≈ 0.74), a pulse acts mainly
   by moving the onset date; with a reservoir that effect would decay as R0 empties. The SEJ file cannot decide which.
6. **Carried, unchanged:** the panel F DeConto / Bamber rows and the 11-27b items (see `handoff_2026-11-29_facts_pulse_paths_kopp.md` §4).

## 5. Non-obvious state

- **The resv component keeps magdep's mass floor**, so draws that exhaust the sheet finish at ~57 m instead of throwing
  like stock DAIS. 34 control candidates exceed 50 m at 5 °C / 2300. Test 2a's 9 "failed runs" are this case: 3
  candidates × 3 paths, λ 0.18–0.20, T_crit below −17.4. `[IDENT]` compares only non-exhausting runs.
- **The candidate driver reads HEAD when it writes its output (end of run)**: do not commit while it runs. Run it from a
  frozen copy (`git show <commit>:julia/sej25_resv.jl > julia/_frozen_sej25_resv_<commit>.jl`; deleted after this run).
- **Chunking:** `--chunk=i/n` runs a contiguous block of rows; all candidates are drawn before chunking, and the smoke
  design was verified byte-identical between 1/1 and 1/2 + 2/2.
- **The arms are alternatives on shared draws, not nested**: R0 and τ are drawn per candidate, so the reservoir arm
  cannot choose R0 = ∞. That is why it fits worse than control.
- **`lt_only` never converges**, in test 2a or 2b (the LP shows exact `lt_only` fits do not exist). Read every held-out
  error against the fitted-cell residual (0.02–0.025).
- **LP: where an L1 minimum puts the violation is not unique**; locate conflicts with cell subsets. A `joint` LP needs
  the sum-to-one constraint (now in the script). Its `[NEG]` control removes one bin's candidates and expects ≥ 2p.
- **Imports chain:** `sej25_pi_resv.py` imports the IPF and constants from `sej25_pi_lamtc.py`;
  `sej25_lp_feasibility.py` imports `ARMS`, `CANDS_GLOB`, `load` from `sej25_pi_resv.py`. Every script refuses to
  overwrite its outputs; use `--out` for reruns.
- **pandas:** `pivot_table` drops all-NaN rows (test 2a's failed runs), so align masks by index (`reindex`), not by
  position.
- **Bash 3.2:** a `run_in_background` command using arrays (`pids+=(…)`) was refused by the harness; use `cmd & … ; wait`.
- Reproducibility: the inversion rerun is identical in every value (provenance differs only in the commit); the LP rerun
  is byte-identical; the gate passes; candidate runs took 17 min on 6 local processes (load ~2 on 10 cores).
