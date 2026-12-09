# Papers linking short-lived climate forcer (SLCF) mitigation to sea-level rise

Collected 2026-12-09 for the CH4-vs-CO2 sea-level work (GC092 poster; the paper planned in
`research_plan_2026-07-09_ch4co2_slr_paper.md`, whose §2 this extends). Started from Hu et al. 2013.

**How it was searched:** Semantic Scholar forward citations of Hu 2013 (84 citing papers), Sterner 2014
(25) and Zickfeld 2017 (104), filtered by title; web searches; and AR6 WGI Chapter 7 §7.6 (local PDF). This
was not a systematic Scopus or Web of Science search, and Google Scholar's citation lists (usually longer)
were not read.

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
2. **AGU Fall Meeting 2013, abstract A53D-0207.** "Short Lived Climate Pollutants cause a Long Lived Effect
   on Sea-level Rise: Analyzing climate metrics for sea-level rise." ADS bibcode 2013AGUFM.A53D0207S.
   Proposes a sea-level-rise potential in response to Hu et al. 2013. Author list not retrieved.
3. **IPCC AR6 WGI Chapter 7, §7.6.1** (Forster et al. 2021). Local PDF `IPCC_AR6_WGI_Chapter07.pdf`.
   (Verified.) Lists global mean sea level among the physical metric endpoints, citing Sterner 2014. Citing
   Zickfeld 2017, it says short-lived GHGs matter more, relative to CO2, for sea-level rise than for
   temperature.
4. **Balcombe et al. (2018).** Methane emissions: choosing the right climate metric and time horizon.
   *Environ. Sci.: Processes Impacts*. doi:10.1039/c8em00414e. A review that quotes GSP values for CH4. A
   search summary gave 78, 18 and 3.8 at 20, 100 and 500 yr. Sterner's Table 1 gives 78, 18 and 3.9 (GSPth).
   Balcombe itself was not read.
5. **Social-cost-of-methane models run a CH4 pulse through a sea-level model, but report dollars.**
   - EPA (2023) SC-GHG report. Local PDF `epa_scghg_2023_report_final.pdf`. (Verified for DSCIM.) DSCIM takes
     the SLR from a pulse from the Kopp et al. 2016 semi-empirical model driven by FaIR, quantile-mapped to
     FACTS. The report notes that FACTS "cannot be applied to an individual emissions pulse". GIVE uses BRICK.
     The report shows the temperature response to a 1 Mt CH4 pulse (Fig. A.6.8) but no SLR response to it.
   - Errickson et al. (2021). *Nature* 592, 564–570. doi:10.1038/s41586-021-03386-6. SNEASY-based CH4
     cycle coupled to FUND and DICE damages. Not checked: whether its SLR comes from BRICK or from FUND's own
     sea-level equation.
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
  *Environ. Res. Lett.* 20, 044012. doi:10.1088/1748-9326/adb59f. Open access. MAGICC7 attribution to 122
  producers: 0.26–0.55 m by 2300 from their emissions through 2020. Cites Zickfeld 2017 for SLCF persistence.
  Not checked: whether methane is attributed separately. (Abstract.)
- **Nauels, A., et al. (2019).** Attributing long-term sea-level rise to Paris Agreement emission pledges.
  *PNAS*. doi:10.1073/pnas.1907461116. **Nauels, A., et al. (2025).** Multi-century global and regional
  sea-level rise commitments from cumulative greenhouse gas emissions in the coming decades. *Nature Climate
  Change* 15, 1198–1204. doi:10.1038/s41558-025-02452-5. Both are MAGICC-based commitments from near-term
  emissions. Not checked: whether either separates CH4 from CO2 (the July plan's open item R7).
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

- Larson, Portmann, Solomon & Murphy (2020). *GRL* 47. doi:10.1029/2019GL085905. Attributes temperature and
  ocean heat content to decades of emissions; the abstract does not separate gases.
- Temperature-focused SLCF papers whose sea-level content was not checked: Bowerman et al. 2013 (*NCC*),
  Smith & Mizrahi 2013 (*PNAS*, doi:10.1073/pnas.1308470110), Rogelj et al. 2014 (*PNAS*,
  doi:10.1073/pnas.1415631111).

## D. Has anyone else run the pulse experiment?

One peer-reviewed study has: Sterner et al. 2014. It used pulses, a constant present-day background and a
pre-AR6 calibration. It had no separate ice-sheet or glacier components. Its two sea-level models bracket
the question of persistence:
- Thermal expansion alone recedes: 32 % of the CH4 peak remains at 200 yr. The GC092 poster's T10 finds
  CH4-pulse thermal expansion keeps 39–47 % of its peak in 2300, 270 yr after a 2030 pulse. The backgrounds
  and horizons differ.
- The semi-empirical total cannot fall, so a constant CH4 step is built into the model form.

In our emulators the CH4 step is an outcome of the components and depends on the estimator (memory
`ch4_slr_step_to_2500`). At 420 yr against 120 yr after the pulse, the mean is near flat in Ladrillo (0.95)
and BRICK 2.0 (0.91), and so is MAGICC-SLR's median (1.07). The median draw falls in the DAIS models (0.65
and 0.40), because thermal expansion and glaciers give back.

SC-CH4 models also run CH4 pulses through sea-level models but report damages. Zickfeld 2017 is a cessation
experiment.

## E. Still open

- Sterner & Johansson (2017), *ERL* doi:10.1088/1748-9326/aa61dc (climate–carbon feedbacks in emission
  metrics): does it update GSP?
- Google Scholar forward citations of Sterner 2014 (Semantic Scholar lists 25).
- AGU/EGU 2025–26 abstracts, and whether the SURFER v3.0 group (Couplet et al. 2025, *GMD*) has posted a
  pulse result. These are items from the July plan.
- PDFs not yet in Papers: Sadai 2025, Nauels 2019 and Nauels 2025 (open access).
- Sterner's online resources (Fig. OR11, to 1000 yr; Tables OR1–OR4) were not read.
