"""sej25_ais_gain_decomp.py — what makes the SEJ 2025's Antarctic net-gain draws?

Marcus 2026-11-30: "Can you explain what is driving the SEJ tails showing Antarctic net gain? Is that more snowfall
related than Greenland?" The Antarctic counterpart of `sej25_gis_gain_decomp.py`.

Within each scenario x year cell the SEJ samples East (E) and West (W) Antarctica's accumulation (A), runoff (R) and
discharge (D) jointly (sheet net = A + R + D to rounding; data/sej2025/README.md), so the gain draws can be split by
sheet and process. Gain is defined on the Antarctic total (AIS = E + W < 0), and also per sheet.

Per cell and scope (AIS, E, W): P(gain); the shift into gain, mean over gain draws minus mean over all draws, for each
process (summed over the sheets in the scope; means are additive, so the shifts sum to the net shift); for AIS gain
draws, the same shift split by sheet x process; the median gain-draw A and D against the instrument's present-day
rates carried forward from 2005 (WAIS 970 / -1070, EAIS 1075 / -1105 Gt/yr, pp. 8, 13; no runoff rate is given);
the share of all draws with cumulative A above, or D below, those rates; P(D < 0).

Units mm SLE rel 2005 (1 mm = 362.5 Gt, instrument p. 7). SLE sign: accumulation is negative.
Usage: python -I python/sej25_ais_gain_decomp.py [--out DIR]
"""
import argparse
import os
import subprocess
import sys

import numpy as np
import pandas as pd

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEJ_CSV = os.path.join(REPO, "data/sej2025/SEJ_2025_Monte_Carlo_Data.csv")
GT_PER_MM = 362.5
BASE_GT_YR = {("W", "A"): -970.0, ("W", "D"): 1070.0,      # instrument pp. 8, 13, SLE sign
              ("E", "A"): -1075.0, ("E", "D"): 1105.0}
REF_YEAR = 2005
SCEN = {"2": 2.0, "35": 3.5, "5": 5.0}
YEARS = {"21": 2100, "22": 2200, "23": 2300}
SCOPES = {"AIS": ("E", "W"), "E": ("E",), "W": ("W",)}


def sigfig_half_step(x):
    """Half the 3-significant-figure rounding step of each value (the file carries 3 significant figures)."""
    return 10.0 ** (np.floor(np.log10(x.abs().clip(lower=1.0))) - 2) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(REPO, "outputs/sej25"))
    args = ap.parse_args()
    path = os.path.join(args.out, "sej25_ais_gain_decomp.csv")
    if os.path.exists(path):
        sys.exit(f"refusing to overwrite {path}")
    d = pd.read_csv(SEJ_CSV, lineterminator="\r")
    recs = []
    for sc, gsat in SCEN.items():
        for yc, yr in YEARS.items():
            nyr = yr - REF_YEAR
            col = lambda s, p="": d[f"{s}{p}{sc}_{yc}"]
            for s in "EW":
                parts = [col(s), col(s, "A"), col(s, "R"), col(s, "D")]
                resid = (parts[0] - (parts[1] + parts[2] + parts[3])).abs()
                bound = sum(sigfig_half_step(x) for x in parts)
                assert (resid <= bound + 1e-9).all(), (s, sc, yc, resid.max())   # net = A + R + D to rounding
            for scope, sheets in SCOPES.items():
                net = sum(col(s) for s in sheets)
                proc = {p: sum(col(s, p) for s in sheets) for p in "ARD"}
                gain = net < 0
                shift = {p: proc[p][gain].mean() - proc[p].mean() for p in "ARD"}
                tot = sum(shift.values())
                base = {p: sum(BASE_GT_YR[(s, p)] for s in sheets) * nyr / GT_PER_MM for p in "AD"}
                rec = dict(gsat_2100_C=gsat, year=yr, scope=scope, n=len(net), net_median=net.median(),
                           P_gain=gain.mean(), n_gain=int(gain.sum()),
                           shift_A_mm=shift["A"], shift_R_mm=shift["R"], shift_D_mm=shift["D"],
                           share_A=shift["A"] / tot, share_R=shift["R"] / tot, share_D=shift["D"] / tot,
                           A_present_rate=base["A"], A_median=proc["A"].median(), A_median_gain=proc["A"][gain].median(),
                           A_p05=proc["A"].quantile(0.05),
                           D_present_rate=base["D"], D_median=proc["D"].median(), D_median_gain=proc["D"][gain].median(),
                           R_median=proc["R"].median(), R_median_gain=proc["R"][gain].median(),
                           P_A_above_present=(proc["A"] < base["A"]).mean(),       # more snow than today's rate
                           P_D_below_present=(proc["D"] < base["D"]).mean(),
                           P_A_above_present_in_gain=(proc["A"][gain] < base["A"]).mean(),
                           P_D_below_present_in_gain=(proc["D"][gain] < base["D"]).mean(),
                           P_D_neg=(proc["D"] < 0).mean(),
                           spearman_A_D=proc["A"].corr(proc["D"], method="spearman"))
                if scope == "AIS":
                    for s in "EW":
                        for p in "ARD":
                            rec[f"shift_{s}{p}_mm"] = col(s, p)[gain].mean() - col(s, p).mean()
                    rec["spearman_E_W"] = col("E").corr(col("W"), method="spearman")
                recs.append(rec)
    out = pd.DataFrame(recs)
    try:
        commit = subprocess.check_output(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        commit = "unknown"
    out["provenance"] = (f"python/sej25_ais_gain_decomp.py @ {commit} | {os.path.basename(SEJ_CSV)} (Zenodo "
                         f"10.5281/zenodo.23543612 v1, 50,000 rows) | gain = scope net < 0 | shift = mean(gain) - "
                         f"mean(all) | present rate = instrument {BASE_GT_YR} Gt/yr from {REF_YEAR}, {GT_PER_MM} Gt/mm "
                         f"(no runoff rate given) | mm SLE rel {REF_YEAR}")
    os.makedirs(args.out, exist_ok=True)
    out.to_csv(path, index=False)
    pd.set_option("display.width", 250)
    print(out[["gsat_2100_C", "year", "scope", "net_median", "P_gain", "share_A", "share_R", "share_D",
               "A_present_rate", "A_median", "A_median_gain", "D_present_rate", "D_median", "D_median_gain",
               "P_A_above_present_in_gain", "P_D_below_present_in_gain", "P_D_neg"]].round(2).to_string(index=False))
    a = out[out.scope == "AIS"]
    print(a[["gsat_2100_C", "year"] + [f"shift_{s}{p}_mm" for s in "EW" for p in "ARD"] + ["spearman_E_W"]]
          .round(1).to_string(index=False))
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
