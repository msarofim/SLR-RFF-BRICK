"""Do the SEJ Monte Carlo tails beyond the elicited 5 / 95 % come from the classical model's intrinsic range?

The classical model (Excalibur) spreads each expert's lowest and highest 5 % uniformly to the intrinsic range
[L*, U*] = [lo - k (hi - lo), hi + k (hi - lo)], lo / hi the smallest 5 % and largest 95 % answer over the panel's
experts, overshoot k = 0.10 (the Excalibur default; the workbook does not state k). If the Monte Carlo marginals come
from that DM, every column's min / max must lie inside [L*, U*] (to the file's 3 significant figures), and columns whose
L* < 0 are the only ones that can hold negative gross fluxes. Also reports each column's 5 / 50 / 95 % against the
panel's range of answers.

Inputs: data/sej2025/SEJ_2025_Monte_Carlo_Data.csv and data/sej2025/expert_panels/2025_SEJ_Icesheets_Calibration_Panels.xlsx
(Zenodo 10.5281/zenodo.23543612). Only the expert-labelled rows are used, minus rows carrying the no-answer code
-999.6 (exprt023 on every Greenland item; the first run read it as an answer and is quarantined). Their tab names are swapped against their
contents (tab "GrIS" holds the WAIS / EAIS answers, tab "AIS" the Greenland ones; each tab's scoring block matches its
name), so items are read by their names, not by tab. Writes outputs/sej25/sej25_overshoot_check.csv. Run with `python -I`.
"""
import os
import re
import sys

import numpy as np
import openpyxl
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402
from sej25_pi_lamtc import git_commit  # noqa: E402

XLSX = "data/sej2025/expert_panels/2025_SEJ_Icesheets_Calibration_Panels.xlsx"
OUT = "outputs/sej25/sej25_overshoot_check.csv"
K = 0.10
MISSING = -999.6
ITEM = re.compile(r"^(Gr|WA|EA)([ARD])-(2|3\.5|5)-(2100|2200|2300)_*$")
SHEET = {"Gr": "G", "WA": "W", "EA": "E"}
SCEN = {"2": "2", "3.5": "35", "5": "5"}
YEAR = {"2100": "21", "2200": "22", "2300": "23"}


def answers():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rec = []
    for ws in wb.worksheets:
        for r in ws.iter_rows(values_only=True):
            if isinstance(r[1], str) and r[1].startswith("exprt") and isinstance(r[3], str):
                m = ITEM.match(r[3])
                if m:
                    s, p, sc, y = m.groups()
                    rec.append({"tab": ws.title, "expert": r[1], "col": f"{SHEET[s]}{p}{SCEN[sc]}_{YEAR[y]}",
                                "q05": float(r[4]), "q50": float(r[5]), "q95": float(r[6])})
    a = pd.DataFrame(rec)
    ## MISSING is Excalibur's no-answer code (exprt023 has it on all 27 Greenland items: an AIS-only expert). The first
    ## run read it as an answer (quarantined: outputs/quarantine/20261130_sej25_overshoot_missing_code/).
    miss = (a[["q05", "q50", "q95"]] == MISSING).any(axis=1)
    print(f"dropped {int(miss.sum())} rows carrying the missing code {MISSING}: "
          f"{a[miss].groupby('expert').col.count().to_dict()}")
    a = a[~miss]
    bad = a[~((a.q05 <= a.q50) & (a.q50 <= a.q95))]
    if len(bad):
        sys.exit(f"non-monotone answers:\n{bad}")
    return a


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    a = answers()
    dup = a.groupby(["col", "expert"]).size()
    if (dup > 1).any():
        sys.exit(f"an expert answers an item twice: {dup[dup > 1]}")
    tabs = a.groupby("col").tab.unique()
    print("tab holding each sheet's answers:", {c[0]: list(t) for c, t in tabs.items() if c.endswith("2_21") and c[1] == "D"})
    mc = sm.load()
    rows = []
    for col, g in a.groupby("col"):
        lo, hi = g.q05.min(), g.q95.max()
        ls, us = lo - K * (hi - lo), hi + K * (hi - lo)
        v = mc[col].to_numpy()
        rows.append({"column": col, "n_experts": len(g), "min_expert_q05": lo, "max_expert_q95": hi,
                     "L_star": ls, "U_star": us, "mc_min": v.min(), "mc_max": v.max(),
                     "mc_q05": np.quantile(v, .05), "mc_q50": np.quantile(v, .5), "mc_q95": np.quantile(v, .95),
                     "frac_below_min_expert_q05": (v < lo).mean(), "frac_above_max_expert_q95": (v > hi).mean(),
                     "frac_negative": (v < 0).mean()})
    out = pd.DataFrame(rows)
    # 3-significant-figure rounding of the file: allow half a unit in the 3rd figure
    tol = lambda x: 0.5 * 10 ** (np.floor(np.log10(np.maximum(np.abs(x), 1e-9))) - 2)  # noqa: E731
    out["inside_intrinsic_range"] = (out.mc_min >= out.L_star - tol(out.L_star)) & (out.mc_max <= out.U_star + tol(out.U_star))
    out["min_over_range_frac"] = (out.mc_min - out.L_star) / (out.U_star - out.L_star)
    out["max_under_range_frac"] = (out.U_star - out.mc_max) / (out.U_star - out.L_star)
    out["provenance"] = (f"python/sej25_overshoot_check.py @ {git_commit()} | intrinsic range overshoot k={K} (assumed "
                         f"Excalibur default) over the expert-labelled rows of {os.path.basename(XLSX)} | SEJ {sm.SEJ_DOI}, "
                         f"mm SLE rel 2005 (zero in 2005), gross cumulative fluxes")
    out.to_csv(OUT, index=False)
    print(out[["column", "n_experts", "L_star", "mc_min", "mc_max", "U_star", "frac_negative", "inside_intrinsic_range",
               "min_over_range_frac", "max_under_range_frac"]].round(3).to_string(index=False))
    print(f"inside [L*, U*]: {int(out.inside_intrinsic_range.sum())} of {len(out)}")
    neg = out[out.frac_negative > 0]
    print(f"columns with negative samples: {len(neg)}; all have L* < 0: {bool((neg.L_star < 0).all())}; "
          f"D columns with L* < 0: {list(out[(out.column.str[1] == 'D') & (out.L_star < 0)].column)}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
