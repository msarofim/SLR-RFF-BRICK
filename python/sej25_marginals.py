"""SEJ 2025 ice-sheet Monte Carlo samples: marginal quantiles and dependence structure.

Reads the Zenodo file (data/sej2025/, see its README) and writes
  outputs/sej25/sej25_marginals.csv   quantiles per sheet x process x scenario x year (mm SLE)
  outputs/sej25/sej25_dependence.csv  Spearman correlations: across years, across scenarios, E-W-G, A-D

The marginals table is the target set for the DAIS reachability test and for any later
probabilistic inversion. No RNG is used. Run with `python -I`.
"""
import argparse
import hashlib
import os
import subprocess
import sys

import numpy as np
import pandas as pd

# ---- named constants (every label derives from these) ----
SEJ_FILE = "data/sej2025/SEJ_2025_Monte_Carlo_Data.csv"
SEJ_MD5 = "e2ae69dfe6abd1b0c4c7797473842029"
SEJ_DOI = "10.5281/zenodo.23543612"
SCENARIOS = {"2": 2.0, "35": 3.5, "5": 5.0}          # GSAT in 2100, held to 2300 (deg C)
YEARS = {"21": 2100, "22": 2200, "23": 2300}        # codes per the elicitation instrument (e.g. GrA-2-22 = 2200, p. 10)
SHEETS = {"E": "EAIS", "W": "WAIS", "G": "GrIS"}
PROCESSES = {"A": "accumulation", "D": "discharge", "R": "runoff", "": "net"}
QUANTILES = [0.01, 0.05, 0.10, 0.17, 0.25, 0.50, 0.75, 0.83, 0.90, 0.95, 0.99]
UNITS = "mm SLE relative to the AR6 1995-2014 baseline, zero in 2005 (elicitation instrument p. 7)"
OUT_DIR = "outputs/sej25"


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load():
    got = md5(SEJ_FILE)
    if got != SEJ_MD5:
        sys.exit(f"md5 mismatch for {SEJ_FILE}: {got} != {SEJ_MD5}")
    d = pd.read_csv(SEJ_FILE, lineterminator="\r")
    assert d.shape == (50000, 117), d.shape
    assert d.isna().sum().sum() == 0
    return d


def series(d, sheet, proc, scen, yr):
    """sheet in E/W/G/AIS/SLR; proc in A/D/R/'' (net)."""
    if sheet == "AIS":
        return series(d, "E", proc, scen, yr) + series(d, "W", proc, scen, yr)
    if sheet == "SLR":
        assert proc == ""
        return d[f"SLR{scen}_{yr}"]
    return d[f"{sheet}{proc}{scen}_{yr}"]


def gates(d):
    """Identity gates: parts sum to totals within the file's 3-significant-figure rounding."""
    for s in SCENARIOS:
        for y in YEARS:
            for sh in SHEETS:
                tot = series(d, sh, "", s, y)
                parts = sum(series(d, sh, p, s, y) for p in "ADR")
                # tolerance: 3 s.f. rounding of up to four numbers of magnitude |x|
                mag = np.maximum.reduce([tot.abs()] + [series(d, sh, p, s, y).abs() for p in "ADR"])
                tol = 4 * 0.5 * 10 ** (np.floor(np.log10(np.maximum(mag, 1))) - 2)
                bad = ((tot - parts).abs() > tol).sum()
                assert bad == 0, f"{sh}{s}_{y}: {bad} rows break net = A + D + R beyond rounding"
            slr = series(d, "SLR", "", s, y)
            tot = sum(series(d, sh, "", s, y) for sh in SHEETS)
            mag = np.maximum.reduce([slr.abs()] + [series(d, sh, "", s, y).abs() for sh in SHEETS])
            tol = 4 * 0.5 * 10 ** (np.floor(np.log10(np.maximum(mag, 1))) - 2)
            assert (((slr - tot).abs()) > tol).sum() == 0, f"SLR{s}_{y} != E + W + G beyond rounding"
            # sign gate (a sum cannot see a label swap): accumulation adds mass (SLE < 0),
            # discharge removes it (SLE > 0), in the bulk of every column
            for sh in SHEETS:
                a, dd = series(d, sh, "A", s, y), series(d, sh, "D", s, y)
                assert (a < 0).mean() > 0.5, f"{sh}A{s}_{y}: accumulation not mostly negative"
                assert (dd > 0).mean() > 0.5, f"{sh}D{s}_{y}: discharge not mostly positive"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()
    d = load()
    gates(d)
    prov = (f"python/sej25_marginals.py @ {git_commit()} | source {SEJ_DOI} md5 {SEJ_MD5} | "
            f"50000 independent samples per column | units {UNITS} | A/D/R are gross cumulative fluxes from 2005 (instrument pp. 8, 13, 18)")

    rows = []
    for sh in ["E", "W", "AIS", "G", "SLR"]:
        for p, pname in PROCESSES.items():
            if sh == "SLR" and p:
                continue
            for s, gsat in SCENARIOS.items():
                for y, yr in YEARS.items():
                    v = series(d, sh, p, s, y).to_numpy()
                    r = {"sheet": SHEETS.get(sh, sh), "process": pname, "gsat_2100_C": gsat, "year": yr,
                         "n": v.size, "mean_mm": v.mean(), "sd_mm": v.std(ddof=1), "p_below_0": (v < 0).mean()}
                    for q in QUANTILES:
                        r[f"q{int(round(q * 100)):02d}_mm"] = np.quantile(v, q)
                    rows.append(r)
    marg = pd.DataFrame(rows)
    marg["provenance"] = prov

    dep = []
    cols = [(s, y) for s in SCENARIOS for y in YEARS]
    for i, (s1, y1) in enumerate(cols):          # AIS net across scenario x year
        for s2, y2 in cols[i + 1:]:
            rho = series(d, "AIS", "", s1, y1).corr(series(d, "AIS", "", s2, y2), method="spearman")
            dep.append({"kind": "AIS net across scenario/year", "a": f"{SCENARIOS[s1]}C_{YEARS[y1]}",
                        "b": f"{SCENARIOS[s2]}C_{YEARS[y2]}", "spearman": rho})
    for s in SCENARIOS:
        for y in YEARS:
            tag = f"{SCENARIOS[s]}C_{YEARS[y]}"
            e, w, g = (series(d, k, "", s, y) for k in "EWG")
            dep += [{"kind": "between sheets", "a": f"EAIS {tag}", "b": f"WAIS {tag}", "spearman": e.corr(w, method="spearman")},
                    {"kind": "between sheets", "a": f"EAIS {tag}", "b": f"GrIS {tag}", "spearman": e.corr(g, method="spearman")},
                    {"kind": "between sheets", "a": f"WAIS {tag}", "b": f"GrIS {tag}", "spearman": w.corr(g, method="spearman")}]
            up = ((w > w.quantile(0.95)) & (e > e.quantile(0.95))).mean() / 0.05
            dep.append({"kind": "upper-tail dependence P(W>p95|E>p95)", "a": f"EAIS {tag}", "b": f"WAIS {tag}", "spearman": up})
            for sh in SHEETS:
                dep.append({"kind": "accumulation vs discharge", "a": f"{SHEETS[sh]} A {tag}", "b": f"{SHEETS[sh]} D {tag}",
                            "spearman": series(d, sh, "A", s, y).corr(series(d, sh, "D", s, y), method="spearman")})
    dep = pd.DataFrame(dep)
    dep["provenance"] = prov

    os.makedirs(args.out, exist_ok=True)
    for name, df in [("sej25_marginals.csv", marg), ("sej25_dependence.csv", dep)]:
        path = os.path.join(args.out, name)
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        df.to_csv(path, index=False, float_format="%.6g")
        print("wrote", path, df.shape)

    ais = marg[(marg.sheet == "AIS") & (marg.process == "net")]
    print(ais[["gsat_2100_C", "year", "q05_mm", "q50_mm", "q95_mm", "p_below_0"]].to_string(index=False))
    x = dep[dep.kind == "AIS net across scenario/year"].spearman.abs().max()
    print(f"max |Spearman| across scenario/year cells: {x:.4f}")


if __name__ == "__main__":
    main()
