"""Is the within-cell dependence of the SEJ Monte Carlo file the 2018-elicited matrix of the preprint's Table S9, in every cell?

SI Text S5 (Kopp et al. 2026 preprint): the dependence was elicited in the 2018 SEJ for 5 C / 2100 only and applied to
every epoch and temperature. Table S9 lists the rank correlations of 8 process variables (WD EA GR ED WA WR GD GA); EAIS
runoff (ER) is not among them. This script computes the Spearman matrix of those 8 (+ ER) in each of the nine scenario x
year cells of the file and reports the largest |file - S9| per cell, and ER's largest |Spearman| with the others.
The S9 values are typed in from the SI (2 decimals), so agreement is judged at the rounding of the table (0.005) plus the
sampling se of a Spearman coefficient at n = 50,000 (about 0.0045), i.e. |diff| <= 0.02 is "the same matrix".
Writes outputs/sej25/sej25_dependence_vs_s9.csv. Run with `python -I`.
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402
from sej25_pi_lamtc import SCEN_CODE, YEAR_CODE, git_commit  # noqa: E402

OUT = "outputs/sej25/sej25_dependence_vs_s9.csv"
VARS = ["WD", "EA", "GR", "ED", "WA", "WR", "GD", "GA"]
S9 = np.array([                      # SI Table S9, rows / cols in VARS order
    [1.00, -0.17, 0.16, 0.60, -0.20, 0.36, 0.16, -0.16],
    [-0.17, 1.00, -0.29, -0.26, 0.34, -0.03, -0.25, 0.20],
    [0.16, -0.29, 1.00, 0.12, -0.30, 0.09, 0.51, -0.27],
    [0.60, -0.26, 0.12, 1.00, -0.12, 0.35, 0.23, -0.09],
    [-0.20, 0.34, -0.30, -0.12, 1.00, -0.22, -0.20, 0.22],
    [0.36, -0.03, 0.09, 0.35, -0.22, 1.00, 0.06, -0.08],
    [0.16, -0.25, 0.51, 0.23, -0.20, 0.06, 1.00, -0.16],
    [-0.16, 0.20, -0.27, -0.09, 0.22, -0.08, -0.16, 1.00]])
TOL = 0.02


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    assert np.allclose(S9, S9.T), "S9 transcription is not symmetric"
    d = sm.load()
    rows = []
    iu = np.triu_indices(len(VARS), 1)
    for s, sc in SCEN_CODE.items():
        for y, yc in YEAR_CODE.items():
            cols = [f"{v}{sc}_{yc}" for v in VARS + ["ER"]]
            rho = d[cols].rank().corr().to_numpy()       # Spearman = Pearson on ranks
            diff = rho[:8, :8] - S9
            k = np.argmax(np.abs(diff[iu]))
            er = rho[8, :8]
            rows.append({"cell": f"{s} C / {y}", "max_abs_diff_vs_S9": np.abs(diff[iu]).max(),
                         "worst_pair": f"{VARS[iu[0][k]]}-{VARS[iu[1][k]]}", "file_value": rho[iu][k], "S9_value": S9[iu][k],
                         "mean_abs_diff": np.abs(diff[iu]).mean(), "ER_max_abs_spearman": np.abs(er).max(),
                         "ER_partner": VARS[int(np.argmax(np.abs(er)))]})
    out = pd.DataFrame(rows)
    out["same_matrix"] = out.max_abs_diff_vs_S9 <= TOL
    out["provenance"] = (f"python/sej25_dependence_vs_s9.py @ {git_commit()} | Spearman of 8 processes (+ER) per cell vs SI "
                         f"Table S9 (Kopp et al. preprint 10.22541/essoar.15011810/v1), tol {TOL} | SEJ {sm.SEJ_DOI}, n=50000")
    print(out.drop(columns="provenance").round(3).to_string(index=False))
    out.to_csv(OUT, index=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
