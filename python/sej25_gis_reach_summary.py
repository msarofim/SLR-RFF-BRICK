"""TEST G1 summary: how much of the SEJ 2025 Greenland distribution can Ladrillo's Greenland module reach?

Reads outputs/sej25/sej25_gis_reach_draws_*.csv (julia/sej25_gis_reach.jl, one file per ensemble/tap subset) and the SEJ
samples (data/sej2025/, through python/sej25_marginals.py). Writes
  sej25_gis_reach_summary.csv  per ensemble x tap arm x screen x scenario x year: ensemble and SEJ quantiles of net GrIS,
                               the SEJ probability beyond every draw / beyond the draws' p01-p99, P(net < 0) on both sides
  sej25_gis_reach_sep.csv      warming dependence: median at 5 C / median at 2 C, ensemble (also per draw) and SEJ
  sej25_gis_reach_joint.csv    per draw, its SEJ percentile in every cell; share of draws inside the SEJ's 25-75 % (and
                               5-95 %) range in all three scenarios at once, per year
  sej25_gis_reach_tails.csv    tapwide, record-screened: tap and Greenland parameters of the draws below the SEJ p05,
                               inside its p25-p75, and above its p95, per cell
No RNG. Run with `python -I` from the repo root.
"""
import argparse
import glob
import os
import subprocess
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402

# ---- named constants ----
DRAWS_GLOB = "outputs/sej25/sej25_gis_reach_draws_*.csv"
OUT_DIR = "outputs/sej25"
SCEN_CODE = {2.0: "2", 3.5: "35", 5.0: "5"}
YEAR_CODE = {2100: "21", 2200: "22", 2300: "23"}
IMBIE_GIS_CUM_7923 = (1.816, 0.13)   # cm, IMBIE 2026 Greenland Dec 1978 -> Dec 2023 and its cumulative sigma at 2023
IMBIE_FILE = "data/observations/raw/imbie2026/imbie3_greenland_mm_partitioned.csv"
RECORD_K = 3.0                       # record screen: |cum - IMBIE| <= RECORD_K * sigma (obs-derived, crude; as test 1)
QS = [0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99]
SEJ_QS = [0.05, 0.25, 0.5, 0.75, 0.95]
IQR = (0.25, 0.75)
WIDE = (0.05, 0.95)
SEP_HI, SEP_LO = 5.0, 2.0            # warming-dependence ratio: median at SEP_HI / median at SEP_LO
TAIL_PARAMS = ["tap_onset", "tap_v", "tap_tau", "tap_psi_cm_yr", "gis_amp", "gis_c1", "gis_c0", "cum_7923_cm"]


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def imbie_check():
    """Recompute the screen's centre from the IMBIE file, so the constant cannot drift from its source."""
    d = pd.read_csv(IMBIE_FILE, comment="#")
    dt = pd.to_datetime(d.Date)
    dec = d[dt.dt.month == 12].set_index(dt[dt.dt.month == 12].dt.year)
    c = dec["Cumulative mass balance anomaly (mm)"]
    s = dec["Cumulative mass balance anomaly uncertainty (mm)"]
    cum = -(c[2023] - c[1978]) / 10.0
    assert abs(cum - IMBIE_GIS_CUM_7923[0]) < 5e-4, (cum, IMBIE_GIS_CUM_7923)
    assert abs(s[2023] / 10.0 - IMBIE_GIS_CUM_7923[1]) < 5e-3, (s[2023], IMBIE_GIS_CUM_7923)


def screens(d):
    rec = (d.cum_7923_cm - IMBIE_GIS_CUM_7923[0]).abs() <= RECORD_K * IMBIE_GIS_CUM_7923[1]
    return {"none": pd.Series(True, index=d.index), "record": rec}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", default=DRAWS_GLOB)
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()
    imbie_check()
    files = sorted(f for f in glob.glob(args.draws) if not f.endswith("_smoke.csv"))
    if not files:
        sys.exit(f"no draws match {args.draws}")
    d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    provs = sorted(set(p.split(" | ")[0] for p in d.provenance))
    seeds = sorted(set(p.split(" | ")[1] for p in d.provenance))
    assert len(provs) == 1 and len(seeds) == 1, (provs, seeds)     # one driver commit, one seed across the subsets
    nfail = int(d.failed.sum())
    d = d[~d.failed].copy()
    d["tap_psi_cm_yr"] = 100.0 * d.tap_v / d.tap_tau
    sej = sm.load()
    sejv = {(s, y): sej[f"G{SCEN_CODE[s]}_{YEAR_CODE[y]}"].to_numpy() for s in SCEN_CODE for y in YEAR_CODE}
    sejsorted = {k: np.sort(v) for k, v in sejv.items()}
    prov = (f"python/sej25_gis_reach_summary.py @ {git_commit()} | draws {[os.path.basename(f) for f in files]} from "
            f"{provs[0]}, {seeds[0]} ({nfail} failed runs dropped) | record screen |cum Dec1978-Dec2023 - "
            f"{IMBIE_GIS_CUM_7923[0]}| <= {RECORD_K} x {IMBIE_GIS_CUM_7923[1]} cm (IMBIE 2026 Greenland, {IMBIE_FILE}) | "
            f"SEJ {sm.SEJ_DOI}, GrIS net = column G<scen>_<yr>, mm SLE rel 2005 on both sides (SEJ instrument p. 7)")
    groups = [(e, t) for e, t in d[["ensemble", "tap_arm"]].drop_duplicates().itertuples(index=False)]

    rows, sep, joint, tails = [], [], [], []
    for e, t in groups:
        de = d[(d.ensemble == e) & (d.tap_arm == t)]
        for sname, mask in screens(de).items():
            ds = de[mask]
            # draws that pass the screen in EVERY scenario (the hindcast is scenario-independent; checked here)
            keep = ds.groupby("draw").gsat_2100_C.nunique()
            keep = set(keep[keep == len(SCEN_CODE)].index)
            for s in SCEN_CODE:
                dss = ds[ds.gsat_2100_C == s]
                for y in YEAR_CODE:
                    v = dss[f"net_{y}"].to_numpy(); sv = sejv[(s, y)]
                    r = {"ensemble": e, "tap_arm": t, "screen": sname, "gsat_2100_C": s, "year": y, "n": v.size,
                         "share_of_ensemble": v.size / max(((de.gsat_2100_C == s)).sum(), 1)}
                    if v.size:
                        for q in QS:
                            r[f"ens_q{int(round(q*100)):02d}"] = np.quantile(v, q)
                        r["ens_min"], r["ens_max"] = v.min(), v.max()
                        r["sej_below_ens_min"] = (sv < v.min()).mean()
                        r["sej_above_ens_max"] = (sv > v.max()).mean()
                        r["sej_below_ens_q01"] = (sv < np.quantile(v, 0.01)).mean()
                        r["sej_above_ens_q99"] = (sv > np.quantile(v, 0.99)).mean()
                        r["ens_p_below_0"] = (v < 0).mean()
                        r["ens_tap_med"] = dss[f"tap_{y}"].median()
                    for q in SEJ_QS:
                        r[f"sej_q{int(round(q*100)):02d}"] = np.quantile(sv, q)
                    r["sej_p_below_0"] = (sv < 0).mean()
                    rows.append(r)
            # warming dependence
            for y in YEAR_CODE:
                hi = ds[ds.gsat_2100_C == SEP_HI].set_index("draw")[f"net_{y}"]
                lo = ds[ds.gsat_2100_C == SEP_LO].set_index("draw")[f"net_{y}"]
                both = hi.index.intersection(lo.index)
                sep.append({"ensemble": e, "tap_arm": t, "screen": sname, "year": y, "n": len(both),
                            "ens_ratio_of_medians": hi[both].median() / lo[both].median() if len(both) else np.nan,
                            "ens_median_of_ratios": (hi[both] / lo[both]).median() if len(both) else np.nan,
                            "ens_ratio_q05": (hi[both] / lo[both]).quantile(0.05) if len(both) else np.nan,
                            "ens_ratio_q95": (hi[both] / lo[both]).quantile(0.95) if len(both) else np.nan,
                            "sej_ratio_of_medians": np.median(sejv[(SEP_HI, y)]) / np.median(sejv[(SEP_LO, y)])})
            # joint position: each draw's SEJ percentile in every cell
            dj = ds[ds.draw.isin(keep)]
            pct = {}
            for s in SCEN_CODE:
                for y in YEAR_CODE:
                    x = dj[dj.gsat_2100_C == s].set_index("draw")[f"net_{y}"]
                    pct[(s, y)] = pd.Series(np.searchsorted(sejsorted[(s, y)], x.to_numpy()) / sejsorted[(s, y)].size,
                                            index=x.index)
            for y in YEAR_CODE:
                P = pd.concat([pct[(s, y)] for s in SCEN_CODE], axis=1)
                P.columns = [f"pct_{SCEN_CODE[s]}" for s in SCEN_CODE]
                in_iqr = P.apply(lambda c: c.between(*IQR)).all(axis=1)
                in_wide = P.apply(lambda c: c.between(*WIDE)).all(axis=1)
                j = {"ensemble": e, "tap_arm": t, "screen": sname, "year": y, "n_draws": len(P),
                     "share_all3_in_sej_iqr": in_iqr.mean() if len(P) else np.nan,
                     "share_all3_in_sej_p05_p95": in_wide.mean() if len(P) else np.nan,
                     "n_all3_in_sej_iqr": int(in_iqr.sum())}
                for c in P.columns:
                    j[f"{c}_median"] = P[c].median()
                j["spearman_pct_2_vs_5"] = P["pct_2"].corr(P["pct_5"], method="spearman") if len(P) > 2 else np.nan
                if e == "tapwide" and sname == "record" and in_iqr.any():
                    sel = dj[(dj.gsat_2100_C == SEP_LO) & dj.draw.isin(P.index[in_iqr])]
                    for p in ["tap_onset", "tap_v", "tap_tau", "tap_psi_cm_yr", "gis_amp"]:
                        for q in [0.05, 0.5, 0.95]:
                            j[f"iqr_draws_{p}_q{int(q*100):02d}"] = sel[p].quantile(q)
                joint.append(j)
            # tails (tapwide, record)
            if e == "tapwide" and sname == "record":
                for s in SCEN_CODE:
                    dss = ds[ds.gsat_2100_C == s]
                    for y in YEAR_CODE:
                        sv = sejv[(s, y)]
                        q05, q25, q50, q75, q95 = np.quantile(sv, SEJ_QS)
                        x = dss[f"net_{y}"]
                        for tail, m in [("below_sej_q05", x < q05), ("in_sej_iqr", x.between(q25, q75)),
                                        ("above_sej_median", x > q50), ("above_sej_q95", x > q95)]:
                            tt = {"gsat_2100_C": s, "year": y, "tail": tail, "n": int(m.sum()),
                                  "share": float(m.mean())}
                            for p in TAIL_PARAMS:
                                z = dss.loc[m, p]
                                for q in [0.0, 0.05, 0.5, 0.95, 1.0]:
                                    tt[f"{p}_q{int(q*100):02d}"] = z.quantile(q) if len(z) else np.nan
                            tails.append(tt)

    out = {"sej25_gis_reach_summary.csv": pd.DataFrame(rows), "sej25_gis_reach_sep.csv": pd.DataFrame(sep),
           "sej25_gis_reach_joint.csv": pd.DataFrame(joint), "sej25_gis_reach_tails.csv": pd.DataFrame(tails)}
    os.makedirs(args.out, exist_ok=True)
    for name, df in out.items():
        df["provenance"] = prov
        path = os.path.join(args.out, name)
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        df.to_csv(path, index=False, float_format="%.6g")
        print("wrote", path, df.shape)

    pd.set_option("display.width", 250)
    s = out["sej25_gis_reach_summary.csv"]
    cols = ["ensemble", "tap_arm", "screen", "gsat_2100_C", "year", "n", "ens_q05", "ens_q50", "ens_q95", "ens_max",
            "sej_q05", "sej_q50", "sej_q95", "sej_below_ens_min", "sej_above_ens_max", "ens_p_below_0", "sej_p_below_0"]
    print(s[cols].round(3).to_string(index=False))
    print(out["sej25_gis_reach_sep.csv"].drop(columns="provenance").round(3).to_string(index=False))
    jc = [c for c in out["sej25_gis_reach_joint.csv"].columns if not c.startswith("iqr_draws") and c != "provenance"]
    print(out["sej25_gis_reach_joint.csv"][jc].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
