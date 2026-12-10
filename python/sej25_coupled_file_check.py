"""Check the FACTS2 SEJ module's coupled sample file against the Zenodo Monte Carlo file and against our rebuild of the
FACTS2 temporal-coupling target (python/sej25_temporal_corr.py, CHANGELOG 2026-11-30e).

Input: SEJ25_emulandice2050_recoupled_by_warming.csv from github.com/liz-davis/SEJ2025-icesheets at COUPLED_COMMIT
(Git LFS; downloaded 2026-12-09 with Marcus's OK; sha256 checked against the LFS pointer). Within one warming scenario a
row is meant to be a trajectory: E / W / G at 2050 (emulandice, cm) and 2100 / 2200 / 2300 (SEJ, mm).

Metric: Gaussianized-rank correlation (average rank / (n + 1) -> normal score -> Pearson), the coupling script's
`zscore_rank`, imported from sej25_temporal_corr.py so both sides use one estimator.

Expectations stated before the first run:
- [PANEL] if FACTS2 rank-matches intact SEJ year panels, each scenario x year block (E, W, G, their processes, SLR) is the
  Zenodo block's rows reordered: equal as multisets of row tuples.
- [S12] per-sheet 2100-2200 / 2100-2300 / 2200-2300 correlations equal Table S12's target within sampling,
  3 (1 - rho^2) / sqrt(n) + 0.0015 (the target's 3-decimal rounding and eigen floor, as the rebuild's [S12] gate).
- [AIS] the Antarctic-total (E + W) correlations equal the rebuild within 3 (1 - rho^2) sqrt(1/n + 1/N_SIM); the rebuild
  row used is the RHO_EW_2050 value nearest the measured emulandice 2050 E-W correlation, and the spread over all three
  values is reported.
- [EMU] the emulandice 2050 E-W correlation is measured here for the first time (the rebuild ran 0 / 0.5 / 0.9).
- [XSCEN] the README says rows are not matched across warming scenarios: reported, no expectation on its size.
Hard gates (exit): [HASH] both input files match their recorded hashes; [ROWS] 50,000 rows, ids 0..49,999 unique.
The other checks are measurements; each row of the output says whether it is within its tolerance.
--mutate shuffles W at 2300 in the 5 C scenario (seed MUTATE_SEED, recorded) and writes to MUTATE_OUT: [PANEL] (5, 2300)
and the W / AIS 2100-2300 and 2200-2300 rows at 5 C must then fall outside tolerance.
Writes OUT (or MUTATE_OUT). Run from the repo root with `python -I`.
"""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sej25_pi_lamtc import git_commit  # noqa: E402
from sej25_temporal_corr import (DP21, GRIS, N_SIM, PAIRS, RHO_EW_2050, S12, TC, YEARS, YEARS4, load_corr,  # noqa: E402
                                 regularize, wcorr, zrank)

COUPLED = "data/sej2025/facts2_module/SEJ25_emulandice2050_recoupled_by_warming.csv"
COUPLED_SHA256 = "abff3e44ce04389abb6cfe0fa643803fbf4ed6500fb2e1f27549ac4451bed351"
COUPLED_REPO, COUPLED_COMMIT = "liz-davis/SEJ2025-icesheets", "831b388"
ZENODO = "data/sej2025/SEJ_2025_Monte_Carlo_Data.csv"
ZENODO_MD5 = "e2ae69dfe6abd1b0c4c7797473842029"
REBUILD = "outputs/sej25/sej25_temporal_corr.csv"
OUT = "outputs/sej25/sej25_coupled_file_check.csv"
MUTATE_OUT = "outputs/sej25/mutation_sej25_coupled_file_check.csv"
MUTATE_SEED, MUTATE_CELL = 20261209, ("W", 5.0, 2300)
N_ROWS = 50_000
K_SIGMA = 3.0
S12_ROUNDING = 0.0015
SCEN = {2.0: "2", 3.5: "35", 5.0: "5"}
YCODE = {2100: "21", 2200: "22", 2300: "23"}
COMP = ["E", "W", "G"]
UNITS = "SEJ columns mm SLE rel 2005; EMU2050 columns cm (x10 to mm for the AIS sum); correlations unit-free"


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def series(df, c, s, y):
    """Component c in scenario s at year y, in mm (2050 from the emulandice anchor, cm -> mm)."""
    if y == 2050:
        return df[f"EMU2050_{c}{SCEN[s]}_cm"].to_numpy(float) * 10.0
    return df[f"{c}{SCEN[s]}_{YCODE[y]}"].to_numpy(float)


def panel_cols(df, s, y):
    tag = f"{SCEN[s]}_{YCODE[y]}"
    return sorted(c for c in df.columns if c.endswith(tag) and c[: -len(tag)] in
                  {"E", "W", "G", "SLR"} | {a + p for a in COMP for p in "ADR"})


def sorted_rows(a):
    return a[np.lexsort(a.T[::-1])]


def main(mutate):
    if digest(COUPLED, "sha256") != COUPLED_SHA256 or digest(ZENODO, "md5") != ZENODO_MD5:     # [HASH]
        sys.exit("[HASH] an input file does not match its recorded hash")
    cp = pd.read_csv(COUPLED)
    zn = pd.read_csv(ZENODO, lineterminator="\r")
    ids = cp["coupled_trajectory_id"].to_numpy()
    if len(cp) != N_ROWS or len(zn) != N_ROWS or not np.array_equal(np.sort(ids), np.arange(N_ROWS)):   # [ROWS]
        sys.exit("[ROWS] row count or trajectory ids unexpected")
    if mutate:
        c, s, y = MUTATE_CELL
        rng = np.random.default_rng(MUTATE_SEED)                  # seed applied immediately before the shuffle
        col = f"{c}{SCEN[s]}_{YCODE[y]}"
        cp[col] = rng.permutation(cp[col].to_numpy())
    n = len(cp)
    rows = []

    def add(check, quantity, s, pair, got, ref, ref_src, tol):
        rows.append({"check": check, "quantity": quantity, "gsat_2100_C": s, "pair": pair, "coupled": got,
                     "reference": ref, "reference_source": ref_src, "diff": got - ref if np.isfinite(ref) else np.nan,
                     "tol": tol, "within_tol": bool(abs(got - ref) <= tol) if np.isfinite(ref) else np.nan, "n": n})

    # [PANEL] each scenario x year block equals the Zenodo block's rows, reordered
    for s in SCEN:
        for y in YEARS:
            cols = panel_cols(zn, s, y)
            if cols != panel_cols(cp, s, y):
                sys.exit(f"[PANEL] column sets differ at {s} C / {y}")
            a, b = sorted_rows(zn[cols].to_numpy(float)), sorted_rows(cp[cols].to_numpy(float))
            dev = float(np.max(np.abs(a - b)))
            add("PANEL", f"{len(cols)} columns", s, str(y), dev, 0.0, "Zenodo 23543612 block, rows reordered", 0.0)
            marg = max(float(np.max(np.abs(np.sort(zn[c].to_numpy(float)) - np.sort(cp[c].to_numpy(float)))))
                       for c in cols)
            add("MARGINAL", "max over block columns", s, str(y), marg, 0.0, "Zenodo 23543612 sorted column", 0.0)
            for c in COMP:                                        # one sheet's net + processes moved as a unit?
                sc = [f"{c}{p}{SCEN[s]}_{YCODE[y]}" for p in ("", "A", "D", "R")]
                dev = float(np.max(np.abs(sorted_rows(zn[sc].to_numpy(float)) - sorted_rows(cp[sc].to_numpy(float)))))
                add("PANEL_SHEET", f"{c} net + A/D/R", s, str(y), dev, 0.0, "Zenodo 23543612 sheet block, reordered", 0.0)
            for name, df in (("coupled", cp), ("Zenodo", zn)):    # is SLR still the row sum?
                tag = f"{SCEN[s]}_{YCODE[y]}"
                dev = float(np.max(np.abs(df[f"SLR{tag}"] - df[f"E{tag}"] - df[f"W{tag}"] - df[f"G{tag}"])))
                med = float(np.median(np.abs(df[f"SLR{tag}"] - df[f"E{tag}"] - df[f"W{tag}"] - df[f"G{tag}"])))
                add("ROWSUM", f"{name}: max |SLR - (E+W+G)| (median {med:.3g})", s, str(y), dev, np.nan,
                    "3-significant-figure rounding of four columns", np.nan)

    # [WITHIN] same-year E-W, E-G, W-G dependence: coupled vs Zenodo
    for s in SCEN:
        for y in YEARS:
            for a, b in (("E", "W"), ("E", "G"), ("W", "G")):
                got = wcorr(zrank(series(cp, a, s, y)), zrank(series(cp, b, s, y)))
                ref = wcorr(zrank(series(zn, a, s, y)), zrank(series(zn, b, s, y)))
                add("WITHIN", f"{a}-{b}", s, str(y), got, ref, "Zenodo 23543612, same columns",
                    K_SIGMA * (1 - ref ** 2) * np.sqrt(2.0 / n))

    # [S12] and the 2050 entries: per-sheet temporal correlations vs the regularized target blocks
    for s in SCEN:
        blocks = {"E": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_eais_{DP21[s]}_temporal_correlation.csv")),
                  "W": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_wais_{DP21[s]}_temporal_correlation.csv")),
                  "G": regularize(load_corr(f"{TC}/FittedISMIP GrIS Temporal Correlation/GrIS_FittedISMIP_{GRIS[s]}_Pearson.csv"))}
        for c in COMP:
            z = {y: zrank(series(cp, c, s, y)) for y in YEARS4}
            for i, ya in enumerate(YEARS4):
                for yb in YEARS4[i + 1:]:
                    got = wcorr(z[ya], z[yb])
                    if (ya, yb) in PAIRS:
                        ref, src = S12[(c, s)][PAIRS.index((ya, yb))], "SI Table S12 target"
                        tol = K_SIGMA * (1 - ref ** 2) / np.sqrt(n) + S12_ROUNDING
                    else:
                        ref = blocks[c][YEARS4.index(ya), YEARS4.index(yb)]
                        src = "DP21 / FittedISMIP block, regularized (as the coupling script)"
                        tol = K_SIGMA * (1 - ref ** 2) / np.sqrt(n)
                    add("S12" if (ya, yb) in PAIRS else "BLOCK2050", f"{c}AIS" if c != "G" else "GrIS", s,
                        f"{ya}-{yb}", got, ref, src, tol)

    # [EMU] emulandice 2050 E-W, and [AIS] the Antarctic total vs the rebuild
    rb = pd.read_csv(REBUILD)
    rb = rb[(rb["source"] == "FACTS2 target (rebuilt)") & (rb["quantity"] == "AIS total")]
    for s in SCEN:
        emu = wcorr(zrank(series(cp, "E", s, 2050)), zrank(series(cp, "W", s, 2050)))
        add("EMU", "E-W at 2050", s, "2050", emu, np.nan, "not available before (rebuild ran 0 / 0.5 / 0.9)", np.nan)
        rho_near = min(RHO_EW_2050, key=lambda r: abs(r - emu))
        ais = {y: zrank(series(cp, "E", s, y) + series(cp, "W", s, y)) for y in YEARS}
        for ya, yb in PAIRS:
            got = wcorr(ais[ya], ais[yb])
            sel = rb[(rb["gsat_2100_C"] == s) & (rb["pair"] == f"{ya}-{yb}")]
            ref = float(sel.loc[sel["rho_ew_2050"] == rho_near, "corr"].iloc[0])
            span = f"{sel['corr'].min():.3f}-{sel['corr'].max():.3f}"
            add("AIS", "AIS total (E + W)", s, f"{ya}-{yb}", got, ref,
                f"rebuild (sej25_temporal_corr.csv) at rho_ew_2050 {rho_near}; range over 0/0.5/0.9 {span}",
                K_SIGMA * (1 - ref ** 2) * np.sqrt(1.0 / n + 1.0 / N_SIM))

    # [XSCEN] same row, different warming scenarios
    for c in COMP:
        for y in YEARS:
            for s1, s2 in ((2.0, 3.5), (2.0, 5.0), (3.5, 5.0)):
                got = wcorr(zrank(series(cp, c, s1, y)), zrank(series(cp, c, s2, y)))
                add("XSCEN", f"{c} {s1} vs {s2} C", np.nan, str(y), got, np.nan, "none (README: rows not matched)", np.nan)

    out = pd.DataFrame(rows)
    out["provenance"] = (f"python/sej25_coupled_file_check.py @ {git_commit()} | coupled: {COUPLED_REPO}@{COUPLED_COMMIT} "
                         f"{os.path.basename(COUPLED)} sha256 {COUPLED_SHA256[:12]} | Zenodo 23543612 md5 {ZENODO_MD5[:12]} | "
                         f"rebuild {REBUILD} | Gaussianized-rank correlation; tol {K_SIGMA} sigma sampling"
                         + (f" | MUTATION: {MUTATE_CELL} shuffled, seed {MUTATE_SEED}" if mutate else "")
                         + f" | {UNITS}")
    path = MUTATE_OUT if mutate else OUT
    out.to_csv(path, index=False)
    print("wrote", path, out.shape)
    meas = out[out["within_tol"].notna()]
    print(meas.groupby("check")["within_tol"].agg(["sum", "count"]).to_string())


if __name__ == "__main__":
    main("--mutate" in sys.argv[1:])
