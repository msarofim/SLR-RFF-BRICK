# Papers linking short-lived climate forcer (SLCF) mitigation to sea-level rise

Collected 2026-12-09 for the CH4-vs-CO2 sea-level work (GC092 poster; the paper planned in
`research_plan_2026-07-09_ch4co2_slr_paper.md`, whose §2 this extends). Started from Hu et al. 2013.

**How it was searched:** Semantic Scholar forward citations of Hu 2013 (84 citing papers), Sterner 2014
(25) and Zickfeld 2017 (104), filtered by title; web searches; and AR6 WGI Chapter 7 §7.6 (local PDF). A
second pass (12-09, subagents) added OpenAlex forward citations with an abstract scan (Sterner 2014: 24;
Zickfeld 2017: 136; Hu 2013: 84), OpenCitations (Sterner 2014: 25), searches for other metric names, the
AGU25 and AGU26 program search (abstract text), EGU25 and EGU26 through NASA ADS, and the SURFER group's
2025–26 output. Google Scholar showed a bot check and was not read. This is still not a systematic Scopus
or Web of Science search.

"Verified" below means the design or number was read in the paper itself. "Abstract" means it was read only
in an abstract or bibliographic record.

## A. Emission-pulse experiments that report sea level per gas

1. **Sterner, E., Johansson, D. J. A., & Azar, C. (2014).** Emission metrics and sea level rise. *Climatic
   Change* 127(2), 335–351. doi:10.1007/s10584-014-1258-1. Papers: `Sterner.2014.s10584-014-1258-1.pdf`.
   (Verified.) Defines the Global Sea level rise Potential (GSP): the SLR at a time horizon from an emission
   pulse of a forcer, relative to the SLR from a CO2 pulse. The integrated form (IGSP) is the time-integrated
   SLR. Pulses of 1 Mt of BC, CH4, CO2, N2O and SF6, against a constant 389 ppm CO2 background (Bern3D-LPJ
   impulse response).
   - Main case, and every value in its tables: thermal expansion only, from an upwelling-diffusion energy
     balance model. It recedes as the ocean loses heat. For CH4 it peaks 18 yr after the pulse, falls to
     half of the peak by year 83, and is 32 % of the peak at 200 yr. GSPth for CH4 is 78, 18 and 3.9 at 20,
     100 and 500 yr (GWP 85, 28, 8.1). A Monte Carlo over climate sensitivity and ocean heat uptake covers
     this case only.
   - Section 4.4: total SLR from the Vermeer & Rahmstorf (2009) semi-empirical model, dSLR/dt = a(T − T0) +
     b dT/dt, with the Rahmstorf et al. (2012) best-estimate parameters. A pulse adds a·∫ΔT dt + b·ΔT, so its
     SLR can only level off and never falls: "SLR in the SE model does not relax back to its initial level".
     With b = 0 the metric equals IGTP. The CH4 step is constant here by the model's construction. Results
     are shown only in a figure (Fig. 4); there is no table.
   - Both the July research plan ("thermosteric-only") and Marcus's 12-09 reading describe only the main case.
   - Online resources (ESM, `10584_2014_1258_MOESM1_ESM.docx` on the Springer page; read 12-09, not saved).
     Everything in it is thermal expansion only; the semi-empirical model appears only as a parameter note.
     - Fig. OR11 extends Fig. 1 to 1000 yr (AGTP and AGSPth, split into top and below 260 m). No values are
       printed. A subagent digitised the curves: CH4 AGSPth is about 0.12e-6 m per Mt at 1000 yr, about 6 %
       of its 20-yr value (2.1e-6 m), and the CH4/CO2 ratio (GSPth) is about 1.5 at 1000 yr. The same
       digitisation gives 75, 18 and 4.0 at 20, 100 and 500 yr against Table 1's 78, 18 and 3.9, so treat
       the 1000-yr ratio as approximate (±10 %). At 500 yr about 90 % of the CH4 signal is below 260 m.
     - Tables OR1a/b: lifetimes and specific forcings (CH4 12.4 yr), and the Joos et al. 2013 CO2 impulse
       response. OR2: standard UD-EBM parameters (λ = 0.8, diffusivity 2 cm² s⁻¹, upwelling 4 m yr⁻¹). OR3:
       Monte Carlo parameter intervals. OR4: 5–95 % ranges from 10,000 members. For CH4 at 20/100/500 yr,
       GSPth is 72–79, 14–22 and 3.1–4.5, and IGSPth is 95–97, 37–41 and 10–12.
2. **AGU Fall Meeting 2013, abstract A53D-0207.** "Short Lived Climate Pollutants cause a Long Lived Effect
   on Sea-level Rise: Analyzing climate metrics for sea-level rise." ADS bibcode 2013AGUFM.A53D0207S.
   Proposes a sea-level-rise potential in response to Hu et al. 2013. Authors are Sterner and Johansson,
   according to OpenAlex and Semantic Scholar; ADS and the AGU abstract browser did not load, so the abstract
   itself was not read. It is the conference version of item 1.
3. **IPCC AR6 WGI Chapter 7, §7.6.1** (Forster et al. 2021). Local PDF `IPCC_AR6_WGI_Chapter07.pdf`.
   (Verified.) Lists global mean sea level among the physical metric endpoints, citing Sterner 2014. Citing
   Zickfeld 2017, it says short-lived GHGs matter more, relative to CO2, for sea-level rise than for
   temperature.
4. **Balcombe et al. (2018).** Methane emissions: choosing the right climate metric and time horizon.
   *Environ. Sci.: Processes Impacts* 20, 1323. doi:10.1039/c8em00414e. (Verified, open copy on Strathprints.)
   A review. Its Table 3 prints GSP 78, 18 and 3.8 and IGSP 95, 39 and 11 for CH4 at 20, 100 and 500 yr,
   citing Sterner 2014. Sterner's Table 1 gives GSPth 78, 18 and 3.9 and IGSPth 95, 39 and 11, so the 3.8 is
   a transcription difference. Cite Sterner's value.
5. **Social-cost-of-methane models run a CH4 pulse through a sea-level model, but report dollars.**
   - EPA (2023) SC-GHG report. Local PDF `epa_scghg_2023_report_final.pdf`. (Verified for DSCIM.) DSCIM takes
     the SLR from a pulse from the Kopp et al. 2016 semi-empirical model driven by FaIR, quantile-mapped to
     FACTS. The report notes that FACTS "cannot be applied to an individual emissions pulse". GIVE uses BRICK.
     The report shows the temperature response to a 1 Mt CH4 pulse (Fig. A.6.8) but no SLR response to it.
   - Errickson et al. (2021). *Nature* 592, 564–570. doi:10.1038/s41586-021-03386-6. SNEASY-based CH4
     cycle coupled to FUND and DICE damages. Not checked: whether its SLR comes from BRICK or from FUND's own
     sea-level equation.
   - Stoerk, Rising, Shindell & Dietz (2025). *Science*. doi:10.1126/science.adu7392. (A subagent searched the
     accepted version.) SC-CH4 from a 2020 CH4 pulse through the META model, which has sea-level damages and
     Greenland and Antarctic tipping modules. Reports dollars; no physical SLR per pulse was found.
6. **Own work:** the GC092 poster (FaIR into BRICK 2.0, Ladrillo, MAGICC-SLR and FACTS), and the Substack
   post "Rising Seas".

## B. Scenario experiments: mitigation, cessation and attribution

- **Hu, A., Xu, Y., Tebaldi, C., Washington, W. M., & Ramanathan, V. (2013).** Mitigation of short-lived
  climate pollutants slows sea-level rise. *Nature Climate Change* 3, 730–734. doi:10.1038/nclimate1869.
  Papers: `Hu.2013.nclimate1869.pdf`. (Verified, abstract page.) SLCP scenarios (CH4, tropospheric ozone,
  HFCs, black carbon) in an energy-balance model, fed to a semi-empirical SLR model, plus a coupled model
  for thermal expansion only. Mitigation lowers the 2100 SLR rate by 24–50 % and cumulative SLR by
  22–42 %. A 25-year delay reduces the effect by about a third.
- **Zickfeld, K., Solomon, S., & Gilford, D. M. (2017).** Centuries of thermal sea-level rise due to
  anthropogenic emissions of short-lived greenhouse gases. *PNAS* 114(4), 657–662.
  doi:10.1073/pnas.1612066114. Papers: `Zickfeld.2017.pnas.1612066114.pdf` (open copy from VLIZ).
  (Verified.) UVic ESCM, thermal expansion only. Emissions follow RCP8.5 to 2050, 2100 or 2150 and are then
  set to zero. The CH4 response is the CO2+CH4 run minus the CO2-only run. 200 yr after emissions stop, 60,
  53 and 54 % of the peak CH4 thermal expansion remains. Also covers an HFC phasedown and Montreal
  Protocol "world avoided" scenarios. **This is an emissions-cessation experiment, not a pulse.** The July
  research plan lists it as pulse prior art.
- **Shoemaker, J. K., Schrag, D. P., Molina, M. J., & Ramanathan, V. (2013).** What role for short-lived
  climate pollutants in mitigation policy? *Science* 342, 1323–1324. doi:10.1126/science.1240162. Policy
  forum; cites Hu 2013 for about 25 % less SLR this century. (Abstract.)
- **Sadai, S., et al. (2025).** Estimating the sea level rise responsibility of industrial carbon producers.
  *Environ. Res. Lett.* 20, 044012. doi:10.1088/1748-9326/adb59f. Papers:
  `Sadai.2025.1748-9326-adb59f.pdf` (open access, IIASA PURE). (Verified.) MAGICC7 with the MAGICC
  sea-level model v2 (thermal expansion, glaciers, Greenland, Antarctica, land water). Counterfactuals
  remove the 122 Carbon Majors' fossil and cement CO2 and CH4 together from 1854, 1950 or 1990 to 2020; all
  other species, aerosols included, are the same in every run. Result: 0.26–0.55 m by 2300 from their
  emissions through 2020. **No per-gas sea level:** the Table 1 caption says CO2 and CH4 are the two gases
  altered, and every SLR number covers both. No pulse. Cites Zickfeld 2017 for SLCF persistence.
- **Nauels, A., et al. (2019).** Attributing long-term sea-level rise to Paris Agreement emission pledges.
  *PNAS*. doi:10.1073/pnas.1907461116. (Verified by a subagent from the Europe PMC full text, PMC6876237;
  the PNAS SI did not load.) MAGICC6 with the MAGICC sea-level model v2.0. After 2030 all Kyoto GHGs go to
  zero together; country attribution removes each country's Kyoto-GHG total. No result by gas and no pulse.
  Not in Papers (PNAS refuses automated download).
- **Nauels, A., et al. (2025).** Multi-century global and regional sea-level rise commitments from
  cumulative greenhouse gas emissions in the coming decades. *Nature Climate Change* 15, 1198–1204.
  doi:10.1038/s41558-025-02452-5. Papers: `Nauels.2025.s41558-025-02452-5.pdf` (open access, IIASA PURE).
  (Verified, with the SI.) MAGICC v7.5.3 with the MAGICC sea-level model recalibrated to AR6. In each
  decade from 2020 to 2100, all Kyoto GHGs (CO2, CH4, N2O and F-gases) are set to zero at once, and other
  species are phased out; 2300 commitments are then plotted against cumulative net-positive CO2. **No
  per-gas sea level** and no pulse; a search of the SI for CH4 and non-CO2 found nothing.
- **Darnell, et al. (2025).** The interplay of future emissions and geophysical uncertainties for
  projections of sea-level rise. *Nature Climate Change* 15, 1205–1211. doi:10.1038/s41558-025-02457-0.
  (Verified by a subagent from the accepted manuscript on NSF PAR, which may differ from the version of
  record, and the publisher SI.) SNEASY-DOECLIM with MimiBRICK to 2200. The emissions model is CO2 only;
  non-CO2 forcing is taken from the SSP closest to each sampled CO2 path, so it is never varied on its
  own. No per-gas sea level and no pulse.
- **Larson, E. J. L., Portmann, R. W., Solomon, S., & Murphy, D. M. (2020).** Decadal attribution of
  historic temperature and ocean heat content change to anthropogenic emissions. *GRL* 47.
  doi:10.1029/2019GL085905. (Verified, arXiv preprint 1910.13651v1.) A temporal kernel from the CMIP5
  abrupt-4xCO2 runs, which the authors say is equivalent to a step-response model, convolved with the
  forcing of each past decade's emissions. Fig. 3 splits the 2017 GMST and OHC anomalies by decade and by
  agent (CO2, aerosols, CH4, CFCs, N2O). Thermosteric SLR is computed but shown only as a total (Fig. 4B);
  the text says its decadal split "look[s] very similar" to OHC's. Historical attribution, thermal
  expansion only, no ice and no per-tonne metric. Earlier in this note it was set aside on the abstract;
  the full text shows a per-gas split of OHC.
- **Laridon, Thiery, Smith, Rogelj, Nauels, Palmer et al. (2026).** EGU26-539,
  doi:10.5194/egusphere-egu26-539. (Abstract, read by a subagent.) Converts the CO2 and CH4 emissions of
  individual fossil-fuel projects into multi-century sea-level exposure. Project-level, not a per-gas pulse
  metric; the abstract does not say whether the two gases are separated or which sea-level model is used.
  No paper found yet. The closest in-progress work found; worth watching. Companion abstract EGU26-537 seen
  only as a search snippet.
- **Previdi, M., & Polvani, L. M. (2017).** Impact of the Montreal Protocol on Antarctic surface mass balance
  and implications for global sea level rise. *J. Climate*. doi:10.1175/JCLI-D-17-0027.1. Ozone-depleting
  substances and Antarctic SMB. Adjacent topic. (Title only.)
- "Long-term temperature and sea-level rise stabilization before and beyond 2100: Estimating the additional
  climate mitigation contribution from China's recent 2060 carbon neutrality pledge." *Environ. Res.
  Lett.* (2021). doi:10.1088/1748-9326/ac0cac. Not checked: authors or how non-CO2 gases are treated.
- **Wong, T. E. (2026).** Modeling the sea-level change from U.S. vehicle emissions. arXiv:2604.13446.
  Papers: `wongvehicleSLR.2604.13446v1.pdf`. FaIR into BRICK, SSP2-4.5 against an EPA-consistent reduction
  case. A scenario difference, with no per-gas pulse.

## C. Checked and set aside

- Sterner, E., & Johansson, D. J. A. (2017). *Environ. Res. Lett.* 12, 034019. doi:10.1088/1748-9326/aa61dc.
  (Verified, full text and supplement.) GWP and GTP for CH4, N2O, SF6 and BC with an explicit climate–carbon
  feedback model, using the 2014 UD-EBM. No sea-level metric; it does not revise GSP.
- **SURFER group** (Couplet, Martínez Montero, Crucifix). SURFER v3.0 (*GMD* 18, 3081, 2025; full text
  read by a subagent) takes CO2 and CH4 emissions, but its only pulse runs are CO2 pulses (LTMIP and cGENIE
  comparisons). Their 2025–26 output, read as abstracts (egusphere-2025-4959; arXiv 2611.29086; Laridon et
  al. EGU25-821; Martínez Montero et al. 2024), has no CH4 pulse. Couplet's 2025 PhD thesis was seen by title
  only. The model can run the experiment; no result is posted.
- **Conference abstracts, nothing per-gas.** AGU25: every methane hit was wetland, hydrate or paleo work.
  AGU26: the only hit was GC33I-0525, which is our GC092 poster (Errickson, Rennels, Sarofim, Srikrishnan,
  Wong). EGU25 and EGU26 through NASA ADS: nothing per-gas apart from Laridon EGU26-539 (§B); ADS missed
  that abstract in its index, so this null is weaker than the AGU one. Abstracts read: EGU26-22711 (Sadai,
  gases not separated), EGU26-6946 (SLEIP), EGU26-19036 (OSCAR permafrost), EGU26-14288 (Greenland).
- **Other metric names** ("sea level rise potential", "global sea level potential", "GSLP", "sea level
  emission metric", "methane pulse sea level"): GSP is the only named per-gas sea-level metric found. The
  only per-tonne CH4-vs-CO2 SLR figure the search engines returned is our Substack post "Rising Seas".
- Other citers of Sterner 2014 (abstracts): Collins 2020, Ou 2021, Edwards & Trancik 2022, Sun 2022 (sea
  ice), Shine 2015 (precipitation), and a 2025 aviation social-cost paper. None reports sea level.
- Predybaylo 2025 (*Climatic Change*, Global Methane Pledge): temperature and ozone only.
- Temperature-focused SLCF papers whose sea-level content was not checked: Bowerman et al. 2013 (*NCC*),
  Smith & Mizrahi 2013 (*PNAS*, doi:10.1073/pnas.1308470110), Rogelj et al. 2014 (*PNAS*,
  doi:10.1073/pnas.1415631111).

## D. Has anyone else run the pulse experiment?

One peer-reviewed study has: Sterner et al. 2014. It used pulses, a constant present-day background and a
pre-AR6 calibration. It had no separate ice-sheet or glacier components. Its two sea-level models bracket
the question of persistence:
- Thermal expansion alone recedes: 32 % of the CH4 peak remains at 200 yr, and about 6 % of the 20-yr
  value at 1000 yr (digitised from Fig. OR11). The GC092 poster's T10 finds CH4-pulse thermal expansion
  keeps 39–47 % of its peak in 2300, 270 yr after a 2030 pulse. The backgrounds and horizons differ.
- The semi-empirical total cannot fall, so a constant CH4 step is built into the model form.

In our emulators the CH4 step is an outcome of the components and depends on the estimator (memory
`ch4_slr_step_to_2500`). At 420 yr against 120 yr after the pulse, the mean is near flat in Ladrillo (0.95)
and BRICK 2.0 (0.91), and so is MAGICC-SLR's median (1.07). The median draw falls in the DAIS models (0.65
and 0.40), because thermal expansion and glaciers give back.

SC-CH4 models also run CH4 pulses through sea-level models but report damages. Zickfeld 2017 is a cessation
experiment.

**Research plan R7, checked 12-09.** (a) Nauels 2025 and Darnell 2025 do not separate CH4 from CO2 in sea
level, and neither do Nauels 2019 or Sadai 2025. (b) The AGU25/AGU26 and EGU25/EGU26 sweep found no
per-gas pulse result; the nearest is Laridon et al. EGU26-539 (project-level CO2 and CH4 to multi-century
SLR, gases not stated as separated). (c) The SURFER group has not posted a CH4-pulse result, although
SURFER v3.0 takes CH4 emissions. Larson et al. 2020 splits historical OHC by gas with a step-response kernel
(thermal expansion only, no per-tonne metric). The claim "we found no published instance" still holds; it
rests on searches, not a systematic database review.

## E. Still open

- Google Scholar forward citations of Sterner 2014 (blocked by a bot check; OpenAlex 24, OpenCitations 25,
  Semantic Scholar 25).
- Laridon et al. EGU26-539 and EGU26-537: watch for a paper, and check whether it separates CH4 from CO2.
- Not in Papers: Nauels 2019 (PNAS refuses automated download; Marcus would save it), Darnell 2025
  (paywalled; accepted manuscript on NSF PAR), Larson 2020 (arXiv 1910.13651, open).
- Errickson 2021: whether its SLR comes from BRICK or from FUND's sea-level equation.
- The July research plan's §1/§2 descriptions of Sterner ("thermosteric-only") and Zickfeld (pulse prior
  art) are out of date; the plan carries Marcus's notes and is unedited.

## F. Dollars per centimetre: Bolliger et al. 2026 (added 12-10)

Marcus 12-10: the paper will not use this per-centimetre approach. He hopes Lisa Rennels may run pyCIAM for
global damages (not yet arranged). The estimate below is kept only as an order-of-magnitude check.

- **Bolliger, I., Cederberg, G., Dangendorf, S., Depsky, N., Huprikar, A., Kopp, R. E., et al. (2026).**
  Quantifying asymmetries in the societal impact of mass loss from the Antarctic and Greenland Ice Sheets.
  *Earth's Future* 14, e2024EF005914. doi:10.1029/2024EF005914. In Papers under its full title (Marcus
  12-10). (Verified, main text; the supplement was not read. The PDF's text layer holds only the watermark,
  so it cannot be searched.) Code: Zenodo 10.5281/zenodo.17642465, Code Ocean 10.24433/CO.6775733.v3.
  - The Social Cost of Ice Sheet Mass loss (SC-ISM) is the net present cost of adding 1 cm of GMSL in 2020
    and holding it, on top of AR6 median sea level, from pyCIAM (DSCIM-Coastal v1.2) with optimal
    adaptation. The pulse is in sea level; there is no emission, gas or climate model, so §D is unchanged.
  - Global, 2 % discounting, 2019$, median (range) of 80 SLR and socioeconomic scenarios: uniform $58 bn
    per cm (52–73), Antarctica $63 bn (57–80), Greenland $49 bn (44–62). At 1.5 % and 3 %, for the central
    scenario: Antarctica $72 and $48 bn, Greenland $55 and $37 bn (central at 2 %: $63 and $48 bn).
  - Antarctica costs 29 % more per cm than Greenland because Greenland's fingerprint is weak around the
    North Atlantic. The horizon appears to be 2100 (Fig. 6a).
  - Do not quote its "~21 million" people inundated at 20 cm: Fig. 2b shows about 2.1 million.

**What it means for our pulses** (poster panel F shares; CO2 and CH4 2030 pulses, mean of six scenarios;
glaciers and thermal expansion costed as uniform):
- Weighting each component by its SC-ISM moves the cost per cm by −6 to +6 % from uniform, and the CH4/CO2
  ratio by less than 2 % in every model. The choice of sea-level model matters far more.
- The 1 cm held step resembles our mean CH4 response after 2100. It does not resemble CO2, which keeps rising
  past 2100, beyond the paper's horizon.
- Rough global cost through 2100, 2 %, discounted to 2030: CO2 $0.17–0.35 per tCO2e and CH4 $0.59–1.1 per
  tCO2e across the five model arms. Method: the SC-ISM values at 1.5, 2 and 3 % are reproduced within about
  3 % by a flat undiscounted cost over 80 yr, which is $1.46 bn per cm per yr for the uniform case; that is
  multiplied by `pulse_slr_diffs_agu26_aisdaily.csv` year by year (median of six scenarios). The flat stream
  is an inference, so treat these as order of magnitude.
- Like for like, our U.S. FrEDI Coastal Properties (Proactive) is $0.045–0.087 per tCO2 on the same basis
  (`npv_agu26_perdraw_aisdaily.csv`), 19–26 % of that global estimate for CO2. Our U.S. coastal total
  (Reactive, $0.31–0.85) exceeds the global estimate because 87–88 % of it is high-tide-flooding traffic,
  which pyCIAM does not include.
