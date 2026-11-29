"""TEST 2a: probabilistic inversion of the SEJ 2025 Antarctic marginals onto DAIS's fast-dynamics pair.

Candidates: julia/sej25_lamtc.jl (L27 rows x box (lambda, T_crit) pairs, three SEJ GSAT paths).
Targets: the SEJ AIS (= EAIS + WAIS) marginal in each scenario x year cell, mm SLE rel 2005.
Method: iterative proportional fitting (IPF; Kraan & Cooke's probabilistic inversion, as in Du, Kurowicka &
Cooke 2006) on quantile bins: in each cell the weighted candidates must put mass BIN_MASS between the SEJ's
BIN_Q quantiles. Start weights are uniform over the box candidates (flat in log lambda and T_crit), so the
result is the minimum-information change from that flat measure that matches the SEJ.

The SEJ is TRUNCATED per cell at the lowest value the record-conditioned candidates reach (Marcus 11-29:
match the parts of the SEJ the observed record allows); the truncated mass is reported. Candidates whose
fast dynamics fires by FIRE_RECORD_END are dropped, as Ladrillo's products drop them.

Variants:
  lt_only        rows keep weight 1/N_rows (row constraints in the IPF): only lambda / T_crit move;
                 L27's observational fit is untouched
  joint          rows may be reweighted too (the SEJ also updates the other parameters, within L27's support)
  *_heldout2200  as above, fitted on 2100 and 2300 only; 2200 is the prediction check
Writes outputs/sej25/sej25_pi_{fit,params,weights}.csv. No RNG. Run with `python -I`.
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
CANDS = "outputs/sej25/sej25_lamtc_cands.csv"
OUT_DIR = "outputs/sej25"
SCEN_CODE = {2.0: "2", 3.5: "35", 5.0: "5"}
YEAR_CODE = {2100: "21", 2200: "22", 2300: "23"}
BIN_Q = [0.05, 0.25, 0.50, 0.75, 0.95]                  # SEJ quantiles that bound the bins
BIN_MASS = np.diff([0.0] + BIN_Q + [1.0])               # 0.05 0.20 0.25 0.25 0.20 0.05
TOL = 0.02 * BIN_MASS.min()                              # max |achieved - target| per bin: 2 % of the smallest bin
MAX_SWEEPS = 5000
FIRE_RECORD_END = 2025
PALEO_LAM_MAX = 0.028869                                 # max of outputs/paleo_fastdyn_draws.csv
PARAM_Q = [0.05, 0.25, 0.50, 0.75, 0.95]


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


def wq(x, w, qs):
    """Weighted quantiles (inverse of the weighted ECDF)."""
    o = np.argsort(x)
    x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = np.cumsum(w) / w.sum()
    return np.array([x[min(np.searchsorted(c, q), len(x) - 1)] for q in qs])


def ipf(bins, targets, rows=None, max_sweeps=MAX_SWEEPS, tol=TOL):
    """bins: list of int arrays (bin index per candidate, one per cell); targets: list of arrays (mass per bin).
    rows: optional int array of row ids (each row's total weight fixed to 1/N_rows). Returns w, sweeps, maxdev."""
    n = len(bins[0])
    w = np.full(n, 1.0 / n)
    rid = None
    if rows is not None:
        rid, rinv = np.unique(rows, return_inverse=True)
        rtarget = 1.0 / len(rid)
    dev = np.inf
    for sweep in range(1, max_sweeps + 1):
        for b, t in zip(bins, targets):
            tot = np.bincount(b, weights=w, minlength=len(t))
            f = np.divide(t, tot, out=np.zeros_like(t), where=tot > 0)
            w = w * f[b]
        if rid is not None:
            tot = np.bincount(rinv, weights=w)
            w = w * (rtarget / tot)[rinv]
        w = w / w.sum()
        dev = max(np.abs(np.bincount(b, weights=w, minlength=len(t)) - t).max() for b, t in zip(bins, targets))
        if rid is not None:
            dev = max(dev, np.abs(np.bincount(rinv, weights=w) - rtarget).max())
        if dev < tol:
            return w, sweep, dev
    return w, max_sweeps, dev


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cands", default=CANDS)
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()
    d = pd.read_csv(args.cands)
    cand_prov = d.provenance.iloc[0].split(" | ")[0]
    nfail = int(d.failed.sum())
    w = d.pivot_table(index=["row", "cand"], columns="gsat_2100_C",
                      values=["net_2100", "net_2200", "net_2300", "fire_year", "lambda", "t_crit", "g_crit", "amp"],
                      aggfunc="first")
    failed_any = d.groupby(["row", "cand"]).failed.any()
    fire = w["fire_year"].min(axis=1)
    keep = (~failed_any) & ~(fire <= FIRE_RECORD_END)
    box = w[keep & (w.index.get_level_values("cand") > 0)]
    paleo = w[keep & (w.index.get_level_values("cand") == 0)]
    n_drop_fire = int(((fire <= FIRE_RECORD_END) & (w.index.get_level_values("cand") > 0)).sum())
    rows = box.index.get_level_values("row").to_numpy()
    lam = box[("lambda", 2.0)].to_numpy(); tcr = box[("t_crit", 2.0)].to_numpy(); gcr = box[("g_crit", 2.0)].to_numpy()

    sej = sm.load()
    cells = [(s, y) for s in SCEN_CODE for y in YEAR_CODE]
    sejv = {(s, y): (sej[f"E{SCEN_CODE[s]}_{YEAR_CODE[y]}"] + sej[f"W{SCEN_CODE[s]}_{YEAR_CODE[y]}"]).to_numpy() for s, y in cells}
    val = {(s, y): box[(f"net_{y}", s)].to_numpy() for s, y in cells}

    # per cell: truncate the SEJ to the candidates' range, build bins from the truncated SEJ's quantiles
    edges, trunc = {}, {}
    for c in cells:
        lo, hi = val[c].min(), val[c].max()
        sv = sejv[c]
        trunc[c] = ((sv < lo).mean(), (sv > hi).mean())
        st = sv[(sv >= lo) & (sv <= hi)]
        edges[c] = np.quantile(st, BIN_Q)
    binidx = {c: np.searchsorted(edges[c], val[c], side="right") for c in cells}

    prov = (f"python/sej25_pi_lamtc.py @ {git_commit()} | candidates {os.path.basename(args.cands)} from {cand_prov} "
            f"({len(box)} box candidates kept of {int((w.index.get_level_values('cand') > 0).sum())}; {n_drop_fire} dropped "
            f"for firing by {FIRE_RECORD_END}; {nfail} failed runs) | IPF on SEJ AIS quantile bins {BIN_Q}, masses "
            f"{list(np.round(BIN_MASS, 2))}, tol {TOL:g}, max {MAX_SWEEPS} sweeps, uniform start over the box | SEJ "
            f"truncated per cell to the candidates' range | SEJ {sm.SEJ_DOI}, mm SLE rel 2005")

    variants = {"lt_only": (cells, True), "joint": (cells, False),
                "lt_only_heldout2200": ([c for c in cells if c[1] != 2200], True),
                "joint_heldout2200": ([c for c in cells if c[1] != 2200], False)}
    fit, params, weights = [], [], pd.DataFrame({"row": rows, "cand": box.index.get_level_values("cand").to_numpy(),
                                                 "lambda": lam, "t_crit": tcr, "g_crit": gcr})
    refs = {"box_uniform": np.full(len(box), 1.0 / len(box))}
    for name, (fitcells, rowfix) in variants.items():
        wt, sweeps, dev = ipf([binidx[c] for c in fitcells], [BIN_MASS for _ in fitcells], rows if rowfix else None)
        refs[name] = wt
        weights[name] = wt
        print(f"{name:22s} sweeps {sweeps:5d}  max dev {dev:.2e}  {'CONVERGED' if dev < TOL else 'NOT CONVERGED'}  "
              f"ESS {1 / np.sum(wt ** 2):8.1f} of {len(wt)}  row ESS {1 / np.sum(np.bincount(np.unique(rows, return_inverse=True)[1], weights=wt) ** 2):7.1f}")
        for c in cells:
            ach = np.bincount(binidx[c], weights=wt, minlength=len(BIN_MASS))
            r = {"variant": name, "gsat_2100_C": c[0], "year": c[1], "fitted": c in fitcells, "converged": dev < TOL,
                 "sweeps": sweeps, "ess": 1 / np.sum(wt ** 2), "sej_trunc_below": trunc[c][0], "sej_trunc_above": trunc[c][1],
                 "max_bin_dev": np.abs(ach - BIN_MASS).max()}
            for q, e in zip(BIN_Q, edges[c]):
                r[f"sej_trunc_q{int(q*100):02d}"] = e
            for q, e in zip(BIN_Q, wq(val[c], wt, BIN_Q)):
                r[f"fit_q{int(q*100):02d}"] = e
            for q, e in zip(BIN_Q, np.quantile(sejv[c], BIN_Q)):
                r[f"sej_q{int(q*100):02d}"] = e
            fit.append(r)
    # reference rows: L27 as shipped (paleo pair, equal weights) in the same table
    for c in cells:
        pv = paleo[(f"net_{c[1]}", c[0])].to_numpy()
        r = {"variant": "L27_paleo_as_shipped", "gsat_2100_C": c[0], "year": c[1], "fitted": False,
             "sej_trunc_below": trunc[c][0], "sej_trunc_above": trunc[c][1]}
        for q, e in zip(BIN_Q, np.quantile(pv, BIN_Q)):
            r[f"fit_q{int(q*100):02d}"] = e
        for q, e in zip(BIN_Q, np.quantile(sejv[c], BIN_Q)):
            r[f"sej_q{int(q*100):02d}"] = e
        fit.append(r)
    for name, wt in refs.items():
        r = {"variant": name, "n": len(wt), "ess": 1 / np.sum(wt ** 2),
             "p_lambda_above_paleo_max": float(wt[lam > PALEO_LAM_MAX].sum()),
             "p_gcrit_below_2C": float(wt[gcr < 2.0].sum()), "p_gcrit_below_3p5C": float(wt[gcr < 3.5].sum())}
        for p, x in [("lambda", lam), ("t_crit", tcr), ("g_crit", gcr)]:
            for q, e in zip(PARAM_Q, wq(x, wt, PARAM_Q)):
                r[f"{p}_q{int(q*100):02d}"] = e
        params.append(r)
    pl, pt, pg = (paleo[(k, 2.0)].to_numpy() for k in ("lambda", "t_crit", "g_crit"))
    r = {"variant": "L27_paleo_as_shipped", "n": len(pl), "p_lambda_above_paleo_max": float((pl > PALEO_LAM_MAX).mean()),
         "p_gcrit_below_2C": float((pg < 2.0).mean()), "p_gcrit_below_3p5C": float((pg < 3.5).mean())}
    for p, x in [("lambda", pl), ("t_crit", pt), ("g_crit", pg)]:
        for q, e in zip(PARAM_Q, np.quantile(x, PARAM_Q)):
            r[f"{p}_q{int(q*100):02d}"] = e
    params.append(r)

    fit = pd.DataFrame(fit); params = pd.DataFrame(params)
    for df in (fit, params, weights):
        df["provenance"] = prov
    os.makedirs(args.out, exist_ok=True)
    for name, df in [("sej25_pi_fit.csv", fit), ("sej25_pi_params.csv", params), ("sej25_pi_weights.csv", weights)]:
        path = os.path.join(args.out, name)
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        df.to_csv(path, index=False, float_format="%.6g")
        print("wrote", path, df.shape)
    pd.set_option("display.width", 250)
    print(params.drop(columns="provenance").round(4).to_string(index=False))
    show = ["variant", "gsat_2100_C", "year", "fitted", "max_bin_dev", "sej_trunc_below", "fit_q05", "fit_q50", "fit_q95",
            "sej_trunc_q05", "sej_trunc_q50", "sej_trunc_q95", "sej_q50"]
    print(fit[show].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
