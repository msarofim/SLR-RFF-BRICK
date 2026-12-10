"""Why does the FACTS2 coupled file's Antarctic-total (E + W) cross-year correlation fall below our rebuild at 5 C
(2100-2300: 0.571 vs 0.679; sej25_coupled_file_check.py) when its EAIS and WAIS temporal correlations match Table S12?

Two hypotheses, separated by one swap:
  H1  the cross-sheet cross-year entries (E_y1-W_y2) differ: the rebuild fills them by maximum-determinant completion,
      while the upstream coupling (02_TEMPORAL_COUPLING_..._MAXDET.py @ 7fe3e73, `refine`) reorders intact 2200 / 2300
      panels with weight 0.10 on cross-component cross-year pairs against PAIR_PRIORITY on same-component ones;
  H2  the intact SEJ panels carry non-Gaussian same-year dependence that the rebuild's Gaussian copula drops.
Test: run the rebuild's Gaussian copula (same N_SIM, seed, marginal mapping) on the coupled file's MEASURED 12 x 12
Gaussianized-rank matrix. Reproduces the coupled file's value -> H1 (matrix); reproduces the rebuild -> H2 (copula).
Tolerance 3 (1 - rho^2) sqrt(1/n + 1/N_SIM), as the check script. The completion is rerun at the measured emulandice
2050 E-W correlation and at 0 (the stored rebuild row).
Seed SIM_SEED applied immediately before each copula draw; stamped in the output. Writes OUT. Run from the repo root
with `python -I`.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sej25_coupled_file_check import (COUPLED, COUPLED_COMMIT, COUPLED_REPO, K_SIGMA, SCEN, ZENODO,  # noqa: E402
                                      series)
from sej25_pi_lamtc import git_commit  # noqa: E402
from sej25_temporal_corr import (COMP, DP21, GRIS, N_SIM, PAIRS, POS, SIM_SEED, TC, YEARS, YEARS4, load_corr,  # noqa: E402
                                 maxdet_complete, regularize, temporal, wcorr, zrank)

OUT = "outputs/sej25/sej25_coupled_ais_decomp.csv"
UPSTREAM = "bobkopp/ice-sheet-sej-2025@7fe3e73 scripts/interpolation/temporal_dependence/02_TEMPORAL_COUPLING_EMULANDICE2050_12VAR_MAXDET.py"


def completed(s, rho50, zn):
    blocks = {"E": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_eais_{DP21[s]}_temporal_correlation.csv")),
              "W": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_wais_{DP21[s]}_temporal_correlation.csv")),
              "G": regularize(load_corr(f"{TC}/FittedISMIP GrIS Temporal Correlation/GrIS_FittedISMIP_{GRIS[s]}_Pearson.csv"))}
    fixed = np.full((12, 12), np.nan)
    np.fill_diagonal(fixed, 1.0)
    for c in COMP:
        for i, a in enumerate(YEARS4):
            for j, b in enumerate(YEARS4):
                fixed[POS[(c, a)], POS[(c, b)]] = blocks[c][i, j]
    fixed[POS[("E", 2050)], POS[("W", 2050)]] = fixed[POS[("W", 2050)], POS[("E", 2050)]] = rho50
    for y in YEARS:
        c3 = np.corrcoef(np.column_stack([zrank(series(zn, c, s, y)) for c in COMP]), rowvar=False)
        for a in range(3):
            for b in range(a + 1, 3):
                fixed[POS[(COMP[a], y)], POS[(COMP[b], y)]] = fixed[POS[(COMP[b], y)], POS[(COMP[a], y)]] = c3[a, b]
    return maxdet_complete(fixed)[0]


def copula_ais(r, s, zn):
    rng = np.random.default_rng(SIM_SEED)                        # seed applied immediately before the draw
    u = norm.cdf(rng.standard_normal((N_SIM, 12)) @ np.linalg.cholesky(r).T)
    sim = {c: {y: np.quantile(series(zn, c, s, y), u[:, POS[(c, y)]], method="inverted_cdf") for y in YEARS}
           for c in ("E", "W")}
    return temporal({y: sim["E"][y] + sim["W"][y] for y in YEARS})


def main():
    cp = pd.read_csv(COUPLED)
    zn = pd.read_csv(ZENODO, lineterminator="\r")
    n = len(cp)
    rows = []
    for s in SCEN:
        z = np.column_stack([zrank(series(cp, c, s, y)) for y in YEARS4 for c in COMP])   # POS order: year-major
        c_real = np.corrcoef(z, rowvar=False)
        emu = c_real[POS[("E", 2050)], POS[("W", 2050)]]
        direct = temporal({y: series(cp, "E", s, y) + series(cp, "W", s, y) for y in YEARS})
        mats = {"rebuild completion, rho_ew_2050 0": completed(s, 0.0, zn),
                f"rebuild completion, rho_ew_2050 measured {emu:.3f}": completed(s, emu, zn),
                "coupled file, measured matrix": c_real}
        for name, r in mats.items():
            got = copula_ais(r, s, zn)
            for p in PAIRS:
                tol = K_SIGMA * (1 - direct[p] ** 2) * np.sqrt(1.0 / n + 1.0 / N_SIM)
                rows.append({"part": "AIS total via Gaussian copula", "gsat_2100_C": s, "matrix": name,
                             "pair": f"{p[0]}-{p[1]}", "value": got[p], "coupled_direct": direct[p],
                             "diff": got[p] - direct[p], "tol": tol, "within_tol": bool(abs(got[p] - direct[p]) <= tol)})
        r0 = mats[f"rebuild completion, rho_ew_2050 measured {emu:.3f}"]
        for ya in YEARS4:                                          # every E-W entry, same year and cross-year
            for yb in YEARS4:
                i, j = POS[("E", ya)], POS[("W", yb)]
                kind = "same year" if ya == yb else "cross-year"
                rows.append({"part": f"E-W entry ({kind})", "gsat_2100_C": s, "matrix": f"E{ya}-W{yb}",
                             "pair": f"{ya}-{yb}", "value": c_real[i, j], "coupled_direct": np.nan,
                             "diff": c_real[i, j] - r0[i, j], "tol": K_SIGMA * (1 - r0[i, j] ** 2) / np.sqrt(n),
                             "within_tol": bool(abs(c_real[i, j] - r0[i, j]) <= K_SIGMA * (1 - r0[i, j] ** 2) / np.sqrt(n)),
                             "completion": r0[i, j]})
    out = pd.DataFrame(rows)
    out["provenance"] = (f"python/sej25_coupled_ais_decomp.py @ {git_commit()} | coupled: {COUPLED_REPO}@{COUPLED_COMMIT} | "
                         f"Zenodo 23543612 marginals | Gaussian copula n={N_SIM} seed {SIM_SEED} (numpy default_rng, before "
                         f"each draw) | completion as python/sej25_temporal_corr.py | upstream method: {UPSTREAM} | "
                         "Gaussianized-rank correlation; AIS = E + W, mm SLE rel 2005")
    out.to_csv(OUT, index=False)
    print("wrote", OUT, out.shape)


if __name__ == "__main__":
    main()
