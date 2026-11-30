"""sej25_gis_gain_decomp.py — what makes the SEJ 2025's Greenland net-gain draws?

Marcus 2026-11-30: "could increased snowfall terms help with the future negative rates?" Before asking whether a
snowfall term in Ladrillo could produce the SEJ's Greenland net gain, measure which process the SEJ's own gain draws
come from. Within each scenario x year cell the SEJ samples accumulation (A), runoff (R) and discharge (D) jointly
(net G = A + R + D to rounding; data/sej2025/README.md), so the gain draws (G < 0) can be split by process.

Per cell: P(G < 0); the shift into gain, mean over gain draws minus mean over all draws, per process (means are
additive, so the three shifts sum to the net shift); the share of all draws whose cumulative R or D lies below the
instrument's present-day rate carried forward from 2005 (GrIS 650 / -500 / -470 Gt/yr, pp. 8, 13, 18); P(D < 0)
overall and among gain draws; median A against the present-day rate (the experts' median snowfall response).

Units mm SLE rel 2005 (1 mm = 362.5 Gt, instrument p. 7). SLE sign: accumulation is negative.
Usage: python -I python/sej25_gis_gain_decomp.py [--out DIR]
"""
import argparse
import os
import subprocess
import sys

import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEJ_CSV = os.path.join(REPO, "data/sej2025/SEJ_2025_Monte_Carlo_Data.csv")
GT_PER_MM = 362.5
BASE_GT_YR = {"A": -650.0, "R": 500.0, "D": 470.0}     # instrument pp. 8, 13, 18, SLE sign
REF_YEAR = 2005
SCEN = {"2": 2.0, "35": 3.5, "5": 5.0}
YEARS = {"21": 2100, "22": 2200, "23": 2300}
SUM_TOL_MM = 20.0                                       # 3 significant figures on values up to ~2,000 mm


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "outputs/sej25"))
    args = ap.parse_args()
    path = os.path.join(args.out, "sej25_gis_gain_decomp.csv")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    d = pd.read_csv(SEJ_CSV, lineterminator="\r")
    recs = []
    for sc, gsat in SCEN.items():
        for yc, yr in YEARS.items():
            G = d[f"G{sc}_{yc}"]
            P = {k: d[f"G{k}{sc}_{yc}"] for k in "ARD"}
            resid = (G - (P["A"] + P["R"] + P["D"])).abs().max()
            assert resid <= SUM_TOL_MM, (sc, yc, resid)
            gain = G < 0
            base = {k: BASE_GT_YR[k] * (yr - REF_YEAR) / GT_PER_MM for k in "ARD"}
            shift = {k: P[k][gain].mean() - P[k].mean() for k in "ARD"}
            tot = sum(shift.values())
            recs.append(dict(
                gsat_2100_C=gsat, year=yr, n=len(G), max_abs_G_minus_ARD_mm=resid,
                G_median=G.median(), P_gain=gain.mean(), n_gain=int(gain.sum()),
                shift_A_mm=shift["A"], shift_R_mm=shift["R"], shift_D_mm=shift["D"],
                share_A=shift["A"] / tot, share_R=shift["R"] / tot, share_D=shift["D"] / tot,
                A_median=P["A"].median(), A_present_rate=base["A"], A_p05=P["A"].quantile(0.05),
                R_median=P["R"].median(), R_present_rate=base["R"],
                D_median=P["D"].median(), D_present_rate=base["D"],
                P_R_below_present=(P["R"] < base["R"]).mean(), P_D_below_present=(P["D"] < base["D"]).mean(),
                P_D_neg=(P["D"] < 0).mean(), P_D_neg_in_gain=(P["D"][gain] < 0).mean(),
                spearman_A_R=P["A"].corr(P["R"], method="spearman"),
                spearman_R_D=P["R"].corr(P["D"], method="spearman")))
    out = pd.DataFrame(recs)
    try:
        commit = subprocess.check_output(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        commit = "unknown"
    out["provenance"] = (f"python/sej25_gis_gain_decomp.py @ {commit} | {os.path.basename(SEJ_CSV)} (Zenodo "
                         f"10.5281/zenodo.23543612 v1, 50,000 rows) | gain = G < 0 | shift = mean(gain) - mean(all) | "
                         f"present rate = instrument GrIS {BASE_GT_YR} Gt/yr from {REF_YEAR}, {GT_PER_MM} Gt/mm | "
                         f"mm SLE rel {REF_YEAR}")
    os.makedirs(args.out, exist_ok=True)
    out.to_csv(path, index=False)
    pd.set_option("display.width", 250)
    print(out[["gsat_2100_C", "year", "G_median", "P_gain", "share_A", "share_R", "share_D", "A_median",
               "A_present_rate", "P_R_below_present", "P_D_below_present", "P_D_neg", "P_D_neg_in_gain"]]
          .round(3).to_string(index=False))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
