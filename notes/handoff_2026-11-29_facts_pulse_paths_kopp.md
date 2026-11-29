# Handoff 2026-11-29: FACTS DeConto/Bamber pulse paths, pulse peak timing, and the Bob Kopp exchange

Session 0a6f9d79 (launched from FaIRtoFrEDI; the work was done 2026-11-28; code in
`FaIRtoFrEDI/magicc_comparison/poster_agu26/`). It picked up from `handoff_2026-11-27b_pulse_ordering_ch4_lifetime.md`
(session b18d2ca8). Read with `~/.claude/CLAUDE.md`, the FaIRtoFrEDI CHANGELOG entries 2026-11-28 through 2026-11-28 (e),
and the memories `facts_blind_modules_expected_response`, `ch4_pulse_heat_peak_timing`, `rising_seas_post_published`,
`facts_post2100_module_audit` and `facts_version_plan` (the first three linked from `INDEX_cmp_pulse_dur.md`, the last two from `INDEX_cmp.md`).
Units below: mm of sea level per GtCO2e (GWP100 27.9), paired mean, mean of the six van Vuuren scenarios, poster basis
(`AGU26_AIS_STEP=daily`), unless stated.

## 1. What was worked on

**A. The published Rising Seas post, checked** (CHANGELOG 2026-11-28). Published 2026-11-27 at
thesaraphreport.substack.com/p/rising-seas. The published text is saved as
`~/Documents/2026/Substacks/RisingSeas/RisingSeas_published_2026-11-27.txt`; the local HTML and captions docx are stale
drafts. Three small mismatches were reported to Marcus and not edited:
- Panel D caption "0.82–0.87" should be 0.82–0.86 (shipped medians 0.821 and 0.8647; the 0.87 was typed into
  `make_captions_docx.py`).
- "MAGICC is more responsive in the Medium and High scenarios" holds at 2300; at 2100 only in High. The sentence names no year.
- "Bamber and DeConto would likely yield comparably high numbers" fits CH4 (0.282 / 0.310) but not CO2 (0.119 / 0.133
  against 0.146–0.165).

**B. Pulse peak timing for Bob Kopp's Bluesky question** (11-28 b). `diag_peak_timing_agu26.py` →
`answers/peak_timing_2026-11-28/` (66 gates; `shift` mutation fails). No model run.
- CH4: temperature peaks 2035–2037. Heat peaks 2059–2070 (FaIR, total Earth heat) and 2051–2056 (MAGICC, ocean heat),
  when temperature is at 43–46 % and 55–57 % of its peak. CO2 heat is still rising in 2300.
- Ladrillo, BRICK 2.0 and FACTS expansion peaks in the year of the heat they are given. MAGICC's expansion peaks 4–5
  years before its heat (per-layer coefficient, `MAGICC7.f90` 18853–18893); heat loss is about 79–87 % of its
  expansion fall by 2300.
- Marcus's draft explanation was checked. Its first two sentences were wrong: the quantity that peaks is surface
  temperature, not "atmospheric heat"; the upper ocean starts losing heat at the temperature peak (~2036); and what
  turns over at 45 % / 55 % is total heat, when the loss to space overtakes the deep ocean's gain. Suggested version:
  > "Surface temperature peaks about 6 years after the pulse. The upper ocean starts losing heat then, partly to the
  > deep ocean and partly to space. Once temperature has dropped to about 45% of peak (FaIR) or 55% (MAGICC), the loss
  > to space overtakes the deep ocean's gain and total heat starts to fall. Ladrillo, BRICK, and FACTS don't have
  > differential expansion with depth. MAGICC does, and its expansion peaks before its heat."

**C. A bigger pulse does not rescue the DeConto/Bamber lottery** (11-28 b). About 25 flips per cell needs 250–990x the
pulse (250–710 GtCO2; 3.6–9.9 GtCH4 against a ~5 Gt burden). The exact expectation already scripted on 11-27 is the
many-member limit. Past 2100 both modules replay the chosen published set, so the expected CH4:CO2 ratio is fixed by
2000–2099 integrated warming.

**D. DeConto and Bamber expected paths to 2300** (11-28 c). `diag_facts_blind_expected_paths_agu26.py` →
`answers/facts_paths_2026-11-28/` (156 gates; mutations pick, output, match, pick_bamber, output_bamber each fail;
reproduces FACTS output to 2300). Module paths only; no workflow totals past 2100 (09-12c).

| | 2100 | 2300 | 2300 ÷ 2100 |
|---|---|---|---|
| DeConto Antarctica, CO2 / CH4 | 0.050 / 0.126 | 1.74 / 4.40 | ~35 |
| Bamber Antarctica, CO2 / CH4 | 0.049 / 0.123 | 0.25 / 0.62 (peak 2240–2250) | 4.7–5.4 |
| Bamber Greenland, CO2 / CH4 | 0.030 / 0.073 | 0.118 / 0.29 | 3.7–4.5 |

CH4:CO2 stays 2.2–2.8 (moves < 2 % 2100 → 2300); Ladrillo and BRICK 2.0 Antarctic ratio falls 2.3 → 1.0–1.1. The
post-2100 growth is the published sets' divergence (DeConto RCP8.5 9.9 m vs RCP4.5 1.2 m by 2300). Non-causal: a
switch replaces the whole path, so DeConto's 2050 value is still slightly negative.

**E. Figure: normalized CO2 vs CH4 paths** (11-28 d). `fig_facts_paths_normalized_agu26.py` →
`answers/facts_paths_2026-11-28/fig_normalized_co2_ch4{.png,_values.csv}`. Top row DeConto AIS, Bamber AIS, Bamber GIS
(expected); bottom row Antarctic response of Ladrillo, BRICK 2.0, MAGICC-SLR. Each line ÷ its 2100 value. At 2300 the
FACTS lines coincide (35.1/34.9, 5.1/5.1, 4.0/4.0); the poster models separate (CO2 2.6–4.5, CH4 1.2–1.6).

**F. Why the FACTS lines coincide** (11-28 e; Marcus challenged it as a possible bug). `diag_facts_gas_shape_tests_agu26.py`
→ `gas_shape_tests.csv` (48 gates; `swap` mutation fails). Structure, not a bug: the inputs are distinct pulses (T1);
a CO2-shaped pulse with CH4's 2000–2099 GSAT sum reproduces the CH4 path to 0.03 % (T2); per-member weighting moves it
≤ 2.6 % (T3); the upper gap (RCP4.5 → 8.5) sets the shape for both gases (T4, which also shows the curve could have
differed). The gases differ only in level.

**G. Bob Kopp reply** (not committed anywhere; the texts are here). Bob had replied to Marcus's 11-27 email that a
larger pulse should work in principle, that the new SEJ uses a similar algorithm, and that inverse calibration of
parametric Greenland/Antarctic models to SEJ is worth discussing.
- Claude drafted a long reply, then, on request, a short one focused on post-2100. Marcus then wrote his own email and
  asked for a review. The reviewed version Claude suggested (items 1–6 applied), with the improved FittedISMIP sentence
  substituted:
  > If I understand FACTS right, the Bamber and DeConto approaches pick their sample sets based on the integral of GSAT
  > over 2000–2099. That poses problems for the timing of the pulse response in the 21st century, and worse problems
  > after 2100: CH4 and CO2 pulses with the same integrated 2000–2099 warming would have the same post-2100 behavior,
  > even though CO2's warming persists and CH4's does not. A larger pulse would make the response visible at n=200, but
  > wouldn't fix this. Emulandice has too much noise for Antarctica and glaciers at n=200, and ends in 2100. And
  > FittedISMIP extends the 2080–2100 rate after 2100, so again it can't differentiate between CO2 and CH4 pulses that
  > yield similar warming in that time frame. Turning the extension off doesn't help, because the fitted equation
  > misbehaves after 2100: in a scenario where warming falls from about 2 °C to 0.6 °C, it more than doubles
  > Greenland's median loss by 2300, from 46 to 112 cm. I think being able to differentiate between CO2 and CH4 pulses
  > is important for the SC-GHG, so this could use some thought.
- Source of the 46 → 112 cm: `facts_post2100_module_audit` (`crateyear_end: 0` run, vvHL p50, GSAT 2.05 °C in 2084 →
  0.58 °C). Flagged to Marcus: the 2100 extension became the default in a 2023 FACTS commit by Bob (413c110e, v1.1.1),
  so a question about intent may land better than "flaw".

**H. Brief description of every FACTS workflow and its pulse response** (chat answer only). Shared modules: tlm follows
the pulse in time; AR5 glaciers integrate warming (CH4 effect persists, capped); land water has no climate input. Ice
sheets: FittedISMIP extends its 2080–2100 rate; AR5 AIS dynamics ignore temperature (slightly negative response);
LARMIP responds causally but its 200-yr response functions truncate (kept to 2150); DeConto/Bamber lottery as above;
emulandice has no memory, stops at 2100, and its AIS/glacier parts are noise at n=200. Conclusion: through 2100 only
wf1f and wf2f give a clear, time-following total; no workflow gives a total past 2100.

**I. Can DeConto and Bamber go on the poster?** Recommendation given, no decision yet: add FACTS-DeConto (wf3f:
0.119 CO2 / 0.282 CH4) and FACTS-Bamber (wf4: 0.133 / 0.310) as two 2100 rows in **panel F** (`G_slr_per_gt.png`), not
as lines in panel C, because only the 2100 value is a clean quantity (each member's pick depends on its whole
2000–2099 sum, and the pre-2100 path shape is set divergence).

## 2. Decisions and rationale

- **Expected value, not a bigger pulse:** the expectation is exact given the module's own draws and is the limit a
  bigger pulse would approach, without leaving the linear range.
- **Peak timing choices:** peaks of the mean-over-members path; "heat" = cumulative heat content (uptake rate also
  reported, peaks 2031–2032). FaIR's heat is total Earth heat (integrated TOA imbalance), MAGICC's is ocean heat.
- **Expected paths use the annual climates** (poster basis). bamber19's OUTPUT-MATCH uses the decadal pulse runs,
  because bamber19 fails at step 1 (`facts_fittedismip_step_dependent`).
- **Figure palette:** Saraph Report blue #1b4f6b failed the dataviz validator; #2f7bb0 (CO2, solid) and #c0392b (CH4,
  dashed) pass all checks on cream. Gas identity is never colour alone.
- **"No difference" challenge handled by tests** (per `~/.claude/CLAUDE.md`), not re-explanation; T4 was added so the
  null had measured power.
- **Poster rows go in panel F with intervals from a bootstrap over the 200 FACTS members** (TE, glaciers, Greenland
  from the runs plus each member's expected Antarctic term), a distinct marker (no median draw exists for an
  expectation) and a legend/caption line. Mixing realised (AR5, LARMIP) and expected values in one panel is Marcus's call.

## 3. Files

- **FaIRtoFrEDI `heat-ed-morbidity`, committed and pushed:** 45d7784, d539944, 447d723, d846ff0, cc761ba, da16330,
  2d33946, a0d6eae, 6c4acd4. Scripts in `magicc_comparison/poster_agu26/`: `diag_peak_timing_agu26.py`,
  `diag_facts_blind_expected_paths_agu26.py`, `fig_facts_paths_normalized_agu26.py`,
  `diag_facts_gas_shape_tests_agu26.py`. Answers in `answers/peak_timing_2026-11-28/` and
  `answers/facts_paths_2026-11-28/`, each with a README. Every output was run twice and found byte-identical; the
  provenance column or PNG metadata carries the script commit.
- **Outside the repos:** `~/Documents/2026/Substacks/RisingSeas/RisingSeas_published_2026-11-27.txt`.
- **Memory:** new `rising_seas_post_published`, `ch4_pulse_heat_peak_timing`; addenda to
  `facts_blind_modules_expected_response` (bigger pulse, 2300 paths, gas-shape tests) and `facts_version_plan` (11-28
  exchange); pointer lines in `INDEX_cmp_pulse_dur.md`.
- **Not from this session, left alone:** the many untracked/modified files in FaIRtoFrEDI's `git status` (docx edits,
  `FrEDI/`, poster layout notes docx, `processed/pulse2500_paths_vv.csv`, etc.) and SLR-RFF-BRICK's
  `INPUTS.manifest.json` and vvHL `fair_cube_gmst_*` CSVs.
- Nothing in this session changed a poster panel.

## 4. Open items and next steps

1. **Marcus to decide:** add the two panel F rows? If yes, build here or in the `agu26-pulse-poster` session (which
   holds the layout context; sixth-round approval was 11-25)? Estimated 1–2 h of new code with its own gates, then
   re-render panel F and the layout and rerun the layout checks. Poster text about them would be Marcus's to draft.
2. **Marcus:** the Bob Kopp email (sent status unknown). Post-AGU: possible work with Bob and/or Kelly McCusker on
   SEJ pulse weights that respond to post-2100 warming, and on inverse-calibrating parametric ice-sheet models to SEJ.
   Whether to offer Ladrillo's ice-sheet modules for that is Marcus's call.
3. **Marcus:** the three Rising Seas mismatches (section 1A) are his call on the live post.
4. **Carried from 11-27b, unchanged:** the offered ~4-min MAGICC rerun with the CH4 lifetime feedback off and the
   starting lifetime retuned; a ruling on a CH4 lifetime-uncertainty arm; MAGICC's NOx response vs its CH4
   self-feedback (not separated); a constant-background MAGICC GWP (not attempted).

## 5. Non-obvious state

- `diag_facts_blind_expected_paths_agu26.py` and `diag_facts_gas_shape_tests_agu26.py` both import
  `diag_facts_blind_expected_pulse_agu26` as `b` (constants, pick rule, `extract`). Changing `b` changes all three.
  Each takes `--moddata <dir>` (module data tarballs are extracted there) and refuses to overwrite `--out`.
- `bamber19_icesheets_preprocess.ExtractSamples` re-references the .mat arrays in place; extract each core once per load.
- `fig_facts_paths_normalized_agu26.py` asserts `AGU26_AIS_STEP=daily`, like the poster panel scripts.
- node is not installed; the dataviz palette validator runs under macOS JavaScriptCore (`jsc -m`). The browser pane
  shows a local HTML file as a static snapshot, so its scripts do not run there.
- FittedISMIP integrates at the output step: decadal runs understate the CH4 Greenland pulse by 10–15 %. The pulse runs
  are annual except bamber19.
- The expected DeConto/Bamber values must never be quoted as a pulse response past 2100 (they are set divergence times
  pick-probability change); see the memory's ⛔ line.
