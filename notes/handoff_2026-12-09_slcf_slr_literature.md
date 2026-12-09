# Handoff 2026-12-09: SLCF-to-sea-level literature, and the GC092 print copy

Session started from FaIRtoFrEDI (branch `heat-ed-morbidity`) as a side session of
`local_90b19e5b-50b2-499f-9f00-b18af87f0d02`. Two stretches of work. The poster stretch is closed; the
literature stretch has open items.

## 1. What we worked on

**A. AGU26 GC092 poster "Slow Seas, Fast Gas" (closed).** Print copies through 12-03. Full state:
`FaIRtoFrEDI/notes/handoff_2026-12-01_agu26_gc092_print.md`; CHANGELOG (FaIRtoFrEDI) 2026-12-02 (k), 2026-12-03 (b), (c).
- iPoster copy: RGB `magicc_comparison/poster_agu26/layout/gc092_layout_44in.pdf` at 320a677 (no bottom strip).
- CCI copy: CMYK `layout/gc092_layout_44in_cmyk.pdf` at c3005d4, made by `make_print_cmyk_agu26.py` (6ba7db8).
- Not known here: whether Marcus uploaded and ordered (CCI Standard deadline was 17:00 PST Fri 4 Dec). The
  poster session is Wed 9 Dec, 14:15–17:45 PST.

**B. Papers linking SLCF mitigation to sea-level rise (12-09, open).** Marcus started from Hu et al. 2013
(nclimate1869) and asked for related papers. He also asked whether any other paper had run the pulse
experiment. The list is in `notes/lit_slcf_slr_2026-12-09.md` (this repo), which extends §2 of
`notes/research_plan_2026-07-09_ch4co2_slr_paper.md`.

## 2. Decisions and findings

- **Antarctica violet in the CCI copy** (Marcus 12-03: "Go with option 2, the deep purple"). #6250d6 prints as
  CMYK 78/98/0/0 through `INK_OVERRIDES_PCT` and gate [OVERRIDE]. ΔE76 from the source is 33.5 (the profile's
  slate blue was 44.3), and 38 from the printed Ladrillo blue (was 9.4).
- **Per-gas pulse prior art is Sterner, Johansson & Azar 2014** (GSP; *Climatic Change* 127:335). Read in full.
  - The main case and every table use thermal expansion only, which recedes. CH4 peaks at 18 yr, halves by
    year 83, and is 32 % of the peak at 200 yr.
  - Section 4.4 runs Vermeer & Rahmstorf (2009) semi-empirical total SLR. That model cannot fall, so its CH4
    step is constant by construction. Fig. 4 only, no table.
  - Marcus's 12-09 reading ("thermosteric only, so didn't get the same constant SLR we get") covers the main
    case only. Our step is an outcome of the emulators and depends on the estimator (memory
    `ch4_slr_step_to_2500`): the mean is near flat, the median falls in the DAIS models, and MAGICC's median
    is flat. Separating the two papers on that is suggested in the note's §D; Marcus has not ruled on it.
- **Zickfeld, Solomon & Gilford 2017 is not a pulse study.** UVic, thermal expansion only, RCP8.5 to
  2050/2100/2150 and then zero emissions (read from the PDF).
- **The July research plan has two errors, left unedited** (it carries Marcus's notes): §1 lists Zickfeld as
  pulse prior art, and §1/§2 call Sterner "thermosteric-only".
- SC-CH4 models run CH4 pulses through sea-level models but report dollars: EPA 2023 DSCIM (Kopp 2016
  semi-empirical, quantile-mapped to FACTS), GIVE (BRICK), and Errickson 2021 (whose SLR source is unchecked).

## 3. Files

| What | Where | Commit |
|---|---|---|
| Literature list | `SLR-RFF-BRICK/notes/lit_slcf_slr_2026-12-09.md` | 0c34670, a3096d0 (`ladrillo-dev`, pushed) |
| CHANGELOG entry | `SLR-RFF-BRICK/CHANGELOG.md`, 2026-12-09 | same |
| PDFs (not in git) | `~/Documents/2026/ClaudeDocs/Papers/`: `Hu.2013.nclimate1869.pdf`, `Sterner.2014.s10584-014-1258-1.pdf` (both moved from Downloads), `Zickfeld.2017.pnas.1612066114.pdf` (open copy, VLIZ) | — |
| Memory | `slcf_slr_prior_art.md`, pointer in `INDEX_cmp_pulse_dur.md` | — |
| GC092 converter and CMYK copy | `FaIRtoFrEDI/magicc_comparison/poster_agu26/` | a146766, 6ba7db8, c3005d4, fa4c331 (`heat-ed-morbidity`, pushed) |

## 4. Open questions and next steps

1. **Awaiting Marcus's yes:** download two open-access PDFs from IIASA's repository into Papers. They are
   Sadai et al. 2025, `Sadai_2025_Environ._Res._Lett._20_044012.pdf` (1.6 MB), and Nauels et al. 2025,
   `s41558-025-02452-5.pdf` (1.6 MB). Nauels 2019 (PNAS) refuses automated download; Marcus would save it.
2. Then check whether Sadai 2025 and Nauels 2019/2025 separate CH4 from CO2. This is research-plan risk R7.
3. Sterner & Johansson 2017 (*ERL*, doi:10.1088/1748-9326/aa61dc): does it update GSP?
4. Sterner 2014 online resources (Fig. OR11 to 1000 yr; Tables OR1–OR4) were not read.
5. Google Scholar forward citations of Sterner 2014 (Semantic Scholar lists only 25), AGU/EGU 2025–26
   abstracts, and whether the SURFER v3.0 group has a pulse result.
6. Whether to correct the research plan's Sterner and Zickfeld descriptions (Marcus's document).

## 5. Non-obvious state

- The search was Semantic Scholar forward citations of Hu 2013, Sterner 2014 and Zickfeld 2017, plus the
  web and AR6 Ch7. It was not a systematic database search. Each entry in the note is marked by what was
  read (the paper, or only its abstract).
- The PNAS and MIT DSpace copies of Zickfeld refuse automated fetches; VLIZ served it.
- `SLR-RFF-BRICK` has other sessions' uncommitted files (`data/RFF-SP-emissions/csv/INPUTS.manifest.json`
  modified; untracked `data/observations/fair_cube_gmst_vvHL_pulse_*` CSVs). They are not this session's work
  and were not committed.
- The Sterner text extraction sits in this session's scratchpad (`sterner2014.txt`) and may be cleared.
  Re-extract from the Papers PDF with `pdftotext -layout`.
