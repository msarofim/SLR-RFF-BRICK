"""TEST 1 summary: how much of the SEJ 2025 Antarctic distribution can DAIS reach?

Reads outputs/sej25/sej25_reach_draws.csv (julia/sej25_reach.jl) and the SEJ samples
(data/sej2025/, read through python/sej25_marginals.py). Writes
  outputs/sej25/sej25_reach_summary.csv  per ensemble x screen x scenario x year: ensemble and SEJ quantiles of
                                         net AIS, and the SEJ probability lying beyond every draw / beyond p01-p99
  outputs/sej25/sej25_reach_tails.csv    parameter quantiles of the draws that reach the SEJ tails
  outputs/sej25/sej25_reach_process.csv  channel medians (accumulation, discharge, runoff) vs the SEJ's
No RNG. Run with `python -I`.
"""
import argparse
import os
import subprocess
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402

# ---- named constants ----
DRAWS = "outputs/sej25/sej25_reach_draws.csv"
OUT_DIR = "outputs/sej25"
OHC_MAIN = {2.0: "ssp126", 3.5: "ssp245", 5.0: "ssp585"}     # the main arms (the others are the OHC sensitivity)
SCEN_CODE = {2.0: "2", 3.5: "35", 5.0: "5"}
YEAR_CODE = {2100: "21", 2200: "22", 2300: "23"}
IMBIE_CUM_7923 = (1.328, 0.14)       # cm, IMBIE 2026 AIS 1979-2023 cumulative and its sigma (scope_ais_onset_sweep.jl)
RECORD_K = 3.0                       # record screen: |cum - IMBIE| <= RECORD_K * IMBIE sigma (obs-derived, crude)
PALEO_LAM = (0.0022163, 0.028869)    # range of outputs/paleo_fastdyn_draws.csv (min, max)
PALEO_TCRIT = (-16.931, -13.97)
KAPPA_PRIOR = (0.025, 0.085)         # prior bounds as coded (outputs/ladrillo_priors_L27.csv)
TAIL_PARAMS = ["antarctic_kappa", "logP0", "antarctic_lambda", "antarctic_temp_threshold", "ais_gmst_amp",
               "ais_iceflow0", "cum_7923_cm"]


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def screens(d):
    rec = (d.cum_7923_cm - IMBIE_CUM_7923[0]).abs() <= RECORD_K * IMBIE_CUM_7923[1]
    paleo = d.antarctic_lambda.between(*PALEO_LAM) & d.antarctic_temp_threshold.between(*PALEO_TCRIT)
    kap = d.antarctic_kappa.between(*KAPPA_PRIOR)
    return {"none": pd.Series(True, index=d.index), "record": rec,
            "record+paleo_fd": rec & paleo, "record+paleo_fd+kappa_prior": rec & paleo & kap,
            "record+beyond_paleo_fd": rec & ~paleo}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", default=DRAWS)
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()
    d = pd.read_csv(args.draws)
    draws_prov = d.provenance.iloc[0].split(" | ")[0]
    nfail = int(d.failed.sum())
    d = d[~d.failed]
    main_arm = d.apply(lambda r: OHC_MAIN[r.gsat_2100_C] == r.ohc_tag, axis=1)
    d = d[main_arm].copy()
    sej = sm.load()
    prov = (f"python/sej25_reach_summary.py @ {git_commit()} | draws {os.path.basename(args.draws)} from {draws_prov} "
            f"({nfail} failed runs dropped) | record screen |cum 1979-2023 - {IMBIE_CUM_7923[0]}| <= {RECORD_K} x "
            f"{IMBIE_CUM_7923[1]} cm (IMBIE 2026) | paleo fd range lambda {PALEO_LAM} T_crit {PALEO_TCRIT} | "
            f"kappa prior {KAPPA_PRIOR} | SEJ {sm.SEJ_DOI}, AIS = E + W, mm SLE rel 2005 on both sides (SEJ instrument p. 7)")

    rows, tails = [], []
    for ens in ["L27", "prior", "wide"]:
        de = d[d.ensemble == ens]
        for sname, mask in screens(de).items():
            if ens != "wide" and sname not in ("none", "record"):
                continue
            ds = de[mask.reindex(de.index, fill_value=False)]
            for s in OHC_MAIN:
                dss = ds[ds.gsat_2100_C == s]
                for y in YEAR_CODE:
                    v = dss[f"net_{y}"].to_numpy()
                    sv = (sej[f"E{SCEN_CODE[s]}_{YEAR_CODE[y]}"] + sej[f"W{SCEN_CODE[s]}_{YEAR_CODE[y]}"]).to_numpy()
                    r = {"ensemble": ens, "screen": sname, "gsat_2100_C": s, "year": y, "n": v.size,
                         "share_of_ensemble": v.size / max((de.gsat_2100_C == s).sum(), 1)}
                    if v.size:
                        for q in [0.01, 0.05, 0.5, 0.95, 0.99]:
                            r[f"ens_q{int(q*100):02d}"] = np.quantile(v, q)
                        r["ens_min"], r["ens_max"] = v.min(), v.max()
                        r["sej_below_ens_min"] = (sv < v.min()).mean()
                        r["sej_above_ens_max"] = (sv > v.max()).mean()
                        r["sej_below_ens_q01"] = (sv < np.quantile(v, 0.01)).mean()
                        r["sej_above_ens_q99"] = (sv > np.quantile(v, 0.99)).mean()
                    for q in [0.05, 0.5, 0.95]:
                        r[f"sej_q{int(q*100):02d}"] = np.quantile(sv, q)
                    r["sej_p_below_0"] = (sv < 0).mean()
                    r["ens_p_below_0"] = (v < 0).mean() if v.size else np.nan
                    rows.append(r)
                    # which parameters reach the SEJ tails (wide design, record-screened)
                    if ens == "wide" and sname == "record" and v.size:
                        lo, hi = np.quantile(sv, 0.05), np.quantile(sv, 0.95)
                        for tail, sel in [("below_sej_q05", dss[f"net_{y}"] < lo), ("above_sej_q95", dss[f"net_{y}"] > hi),
                                          ("between", dss[f"net_{y}"].between(lo, hi))]:
                            t = {"gsat_2100_C": s, "year": y, "tail": tail, "n": int(sel.sum())}
                            for p in TAIL_PARAMS:
                                x = dss.loc[sel, p]
                                for q in [0.05, 0.5, 0.95]:
                                    t[f"{p}_q{int(q*100):02d}"] = x.quantile(q) if len(x) else np.nan
                            tails.append(t)
    summ = pd.DataFrame(rows); summ["provenance"] = prov
    tl = pd.DataFrame(tails); tl["provenance"] = prov

    # process channels vs SEJ (medians); DAIS discharge = grounding-line flux + fast dynamics + sea-level term
    proc = []
    for ens in ["L27", "prior", "wide"]:
        de = d[d.ensemble == ens]
        de = de[screens(de)["record"]]
        for s in OHC_MAIN:
            dss = de[de.gsat_2100_C == s]
            for y in YEAR_CODE:
                sc, yc = SCEN_CODE[s], YEAR_CODE[y]
                proc.append({"ensemble": ens, "screen": "record", "gsat_2100_C": s, "year": y, "n": len(dss),
                             "acc_med": dss[f"acc_{y}"].median(),
                             "dis_med": (dss[f"dis_{y}"] + dss[f"fast_{y}"] + dss[f"iso_{y}"]).median(),
                             "runoff_med": dss[f"runoff_{y}"].median(),
                             "sej_acc_med": (sej[f"EA{sc}_{yc}"] + sej[f"WA{sc}_{yc}"]).median(),
                             "sej_dis_med": (sej[f"ED{sc}_{yc}"] + sej[f"WD{sc}_{yc}"]).median(),
                             "sej_runoff_med": (sej[f"ER{sc}_{yc}"] + sej[f"WR{sc}_{yc}"]).median()})
    pr = pd.DataFrame(proc); pr["provenance"] = prov

    os.makedirs(args.out, exist_ok=True)
    for name, df in [("sej25_reach_summary.csv", summ), ("sej25_reach_tails.csv", tl), ("sej25_reach_process.csv", pr)]:
        path = os.path.join(args.out, name)
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        df.to_csv(path, index=False, float_format="%.6g")
        print("wrote", path, df.shape)

    pd.set_option("display.width", 250)
    cols = ["ensemble", "screen", "gsat_2100_C", "year", "n", "ens_q05", "ens_q50", "ens_q95", "ens_min", "ens_max",
            "sej_q05", "sej_q50", "sej_q95", "sej_below_ens_min", "sej_above_ens_max", "ens_p_below_0", "sej_p_below_0"]
    print(summ[cols].round(3).to_string(index=False))
    print(pr.round(0).to_string(index=False, columns=[c for c in pr.columns if c != "provenance"]))


if __name__ == "__main__":
    main()
