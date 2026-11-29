"""TEST 2b: probabilistic inversion of the SEJ 2025 Antarctic marginals onto DAIS with a finite reservoir and/or a
lagged onset (four arms on shared draws: control / resv / lag / both).

Candidates: julia/sej25_resv.jl (chunk files). The IPF, the bins and the SEJ truncation are those of test 2a
(python/sej25_pi_lamtc.py, imported; its synthetic gate is python/test_sej25_ipf.py). New here:
  * the SEJ is truncated and binned ONCE per cell, from the range of all arms' kept candidates together, so every arm
    is scored against the same bins;
  * a DENSITY check: each arm is also fitted on its candidates with k <= K_HALF (half the draws of the same run);
  * [ARMS] integrity check: a candidate whose fast dynamics never fires in the control arm must give the same net AIS
    in all four arms (R0 cannot act before onset, and a lagged trigger never exceeds the running maximum of T_ant).
Pre-registered success line (outputs/sej25/README.md, test 2b): in `lt_only_heldout2200`, an arm succeeds if its
worst bin error over the three 2200 cells is at most the larger of the CONTROL arm's held-out 2200 errors at 2 and
3.5 C, at the same density. Writes outputs/sej25/pi_resv_<design>/sej25_pi_{fit,params,weights}.csv. No RNG.
Run with `python -I`.
"""
import argparse
import glob
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402
from sej25_pi_lamtc import (BIN_MASS, BIN_Q, FIRE_RECORD_END, PALEO_LAM_MAX, PARAM_Q, SCEN_CODE,  # noqa: E402
                            TOL, YEAR_CODE, git_commit, ipf, wq)

CANDS_GLOB = "outputs/sej25/sej25_resv_cands_n125k480_c*of*.csv"
OUT_DIR = "outputs/sej25/pi_resv_n125k480"
ARMS = ["control", "resv", "lag", "both"]
K_HALF = 240                       # half-density check: candidates k <= K_HALF of the same run
ARMS_ATOL = 1e-9                   # mm; [ARMS] is an identity (same arithmetic), not a tolerance
BIN_LABELS = ["<q05", "q05-25", "q25-50", "q50-75", "q75-95", ">q95"]


def load(pattern):
    files = sorted(glob.glob(pattern))
    if not files:
        sys.exit(f"no files match {pattern}")
    n = {int(re.search(r"_c\d+of(\d+)\.csv$", f).group(1)) for f in files}
    if len(n) != 1 or len(files) != n.pop():
        sys.exit(f"incomplete chunk set: {files}")
    d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    commits = {p.split(" | ")[0] for p in d.provenance.unique()}
    if len(commits) != 1:
        sys.exit(f"chunks come from different driver commits: {commits}")
    return d, files, commits.pop()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cands", default=CANDS_GLOB)
    ap.add_argument("--out", default=OUT_DIR)
    args = ap.parse_args()
    d, files, cand_prov = load(args.cands)
    nfail = int(d.failed.sum())
    w = d.pivot_table(index=["arm", "row", "cand"], columns="gsat_2100_C",
                      values=["net_2100", "net_2200", "net_2300", "fire_year", "lambda", "t_crit", "g_crit", "R0", "tau"],
                      aggfunc="first")
    failed_any = d.groupby(["arm", "row", "cand"]).failed.any()

    # [ARMS] integrity: never-firing control candidates are identical in every arm
    ctl = w.loc["control"]
    never = ctl[("fire_year", 2.0)].isna() & ctl[("fire_year", 3.5)].isna() & ctl[("fire_year", 5.0)].isna()
    never = never[never & (ctl.index.get_level_values("cand") > 0)].index
    worst = 0.0
    for a in ARMS[1:]:
        for y in (2100, 2200, 2300):
            for s in (2.0, 3.5, 5.0):
                diff = (w.loc[a].loc[never, (f"net_{y}", s)] - ctl.loc[never, (f"net_{y}", s)]).abs().max()
                worst = max(worst, diff)
    print(f"[ARMS] {len(never)} never-firing candidates: max |arm - control| = {worst:.3e} mm "
          f"-> {'PASS' if worst <= ARMS_ATOL else 'FAIL'}")
    if worst > ARMS_ATOL:
        sys.exit("[ARMS] FAIL: arms are not on shared draws, or a term acts before onset")

    sej = sm.load()
    cells = [(s, y) for s in SCEN_CODE for y in YEAR_CODE]
    sejv = {(s, y): (sej[f"E{SCEN_CODE[s]}_{YEAR_CODE[y]}"] + sej[f"W{SCEN_CODE[s]}_{YEAR_CODE[y]}"]).to_numpy() for s, y in cells}

    boxes, ndrop = {}, {}
    for a in ARMS:
        wa = w.loc[a]
        fire = wa["fire_year"].min(axis=1)
        isbox = wa.index.get_level_values("cand") > 0
        keep = (~failed_any.loc[a]) & ~(fire <= FIRE_RECORD_END) & isbox
        boxes[a] = wa[keep.to_numpy()]
        ndrop[a] = int(((fire <= FIRE_RECORD_END) & isbox).sum())
    # one truncation and one set of bin edges per cell, from all arms' kept candidates together
    edges, trunc = {}, {}
    for c in cells:
        allv = np.concatenate([boxes[a][(f"net_{c[1]}", c[0])].to_numpy() for a in ARMS])
        lo, hi = allv.min(), allv.max()
        sv = sejv[c]
        trunc[c] = ((sv < lo).mean(), (sv > hi).mean())
        edges[c] = np.quantile(sv[(sv >= lo) & (sv <= hi)], BIN_Q)

    prov = (f"python/sej25_pi_resv.py @ {git_commit()} | candidates {len(files)} chunk files from {cand_prov} | "
            + "; ".join(f"{a}: {len(boxes[a])} kept, {ndrop[a]} dropped for firing by {FIRE_RECORD_END}" for a in ARMS)
            + f" | {nfail} failed runs | IPF on SEJ AIS quantile bins {BIN_Q}, masses {list(np.round(BIN_MASS, 2))}, tol "
            f"{TOL:g}, uniform start over each arm's box candidates | SEJ truncated per cell to the range of all arms' "
            f"kept candidates (shared bins) | density full and k <= {K_HALF} | SEJ {sm.SEJ_DOI}, mm SLE rel 2005")

    variants = {"lt_only": (cells, True), "joint": (cells, False),
                "lt_only_heldout2200": ([c for c in cells if c[1] != 2200], True),
                "joint_heldout2200": ([c for c in cells if c[1] != 2200], False)}
    fit, params, wout = [], [], []
    for a in ARMS:
        for dens, kmax in (("full", None), ("half", K_HALF)):
            b = boxes[a]
            if kmax is not None:
                b = b[b.index.get_level_values("cand") <= kmax]
            rows = b.index.get_level_values("row").to_numpy()
            val = {c: b[(f"net_{c[1]}", c[0])].to_numpy() for c in cells}
            binidx = {c: np.searchsorted(edges[c], val[c], side="right") for c in cells}
            par = {p: b[(p, 2.0)].to_numpy() for p in ("lambda", "t_crit", "g_crit", "R0", "tau")}
            frac = (b[("net_2200", 5.0)] - b[("net_2100", 5.0)]) / (b[("net_2300", 5.0)] - b[("net_2100", 5.0)])
            refs = {"box_uniform": (np.full(len(b), 1.0 / len(b)), None, None)}
            for name, (fitcells, rowfix) in variants.items():
                wt, sweeps, dev = ipf([binidx[c] for c in fitcells], [BIN_MASS for _ in fitcells], rows if rowfix else None)
                refs[name] = (wt, sweeps, dev)
                ok = dev < TOL
                print(f"{a:8s} {dens:4s} {name:20s} sweeps {sweeps:5d}  max dev {dev:.2e}  "
                      f"{'CONVERGED' if ok else 'NOT CONVERGED'}  ESS {1 / np.sum(wt ** 2):8.1f} of {len(wt)}")
                for c in cells:
                    ach = np.bincount(binidx[c], weights=wt, minlength=len(BIN_MASS))
                    r = {"arm": a, "density": dens, "variant": name, "gsat_2100_C": c[0], "year": c[1],
                         "fitted": c in fitcells, "converged": ok, "sweeps": sweeps, "ess": 1 / np.sum(wt ** 2),
                         "sej_trunc_below": trunc[c][0], "sej_trunc_above": trunc[c][1],
                         "max_bin_dev": np.abs(ach - BIN_MASS).max()}
                    for lab, m in zip(BIN_LABELS, ach):
                        r[f"mass_{lab}"] = m
                    for q, e in zip(BIN_Q, edges[c]):
                        r[f"sej_trunc_q{int(q*100):02d}"] = e
                    for q, e in zip(BIN_Q, wq(val[c], wt, BIN_Q)):
                        r[f"fit_q{int(q*100):02d}"] = e
                    fit.append(r)
                if dens == "full":
                    wout.append(pd.DataFrame({"arm": a, "variant": name, "row": rows,
                                              "cand": b.index.get_level_values("cand").to_numpy(), "w": wt}))
            for name, (wt, _, _) in refs.items():
                r = {"arm": a, "density": dens, "variant": name, "n": len(wt), "ess": 1 / np.sum(wt ** 2),
                     "p_lambda_above_paleo_max": float(wt[par["lambda"] > PALEO_LAM_MAX].sum()),
                     "p_gcrit_below_2C": float(wt[par["g_crit"] < 2.0].sum())}
                ok5 = np.isfinite(frac.to_numpy())
                for q, e in zip(PARAM_Q, wq(frac.to_numpy()[ok5], wt[ok5], PARAM_Q)):
                    r[f"frac2200_5C_q{int(q*100):02d}"] = e
                for p, x in par.items():
                    for q, e in zip(PARAM_Q, wq(x, wt, PARAM_Q)):
                        r[f"{p}_q{int(q*100):02d}"] = e
                params.append(r)

    fit = pd.DataFrame(fit); params = pd.DataFrame(params); wout = pd.concat(wout, ignore_index=True)
    # the pre-registered verdict
    print("\nVERDICT (lt_only_heldout2200; worst 2200 bin error vs the success line = max of control's 2 and 3.5 C)")
    ho = fit[(fit.variant == "lt_only_heldout2200") & (fit.year == 2200)]
    for dens in ("full", "half"):
        c = ho[(ho.arm == "control") & (ho.density == dens)]
        line = c[c.gsat_2100_C.isin([2.0, 3.5])].max_bin_dev.max()
        for a in ARMS:
            x = ho[(ho.arm == a) & (ho.density == dens)].set_index("gsat_2100_C")
            worst = x.max_bin_dev.max()
            print(f"  {dens:4s} {a:8s} 2200 err 2/3.5/5 C = {x.max_bin_dev[2.0]:.3f} / {x.max_bin_dev[3.5]:.3f} / "
                  f"{x.max_bin_dev[5.0]:.3f}  worst {worst:.3f}  line {line:.3f}  -> {'PASS' if worst <= line else 'FAIL'}"
                  f"   5 C bins {np.round(x.loc[5.0, [f'mass_{l}' for l in BIN_LABELS]].to_numpy(float), 3)}")
    for df in (fit, params, wout):
        df["provenance"] = prov
    os.makedirs(args.out, exist_ok=True)
    for name, df in [("sej25_pi_fit.csv", fit), ("sej25_pi_params.csv", params), ("sej25_pi_weights.csv", wout)]:
        path = os.path.join(args.out, name)
        if os.path.exists(path):
            sys.exit(f"refusing to overwrite {path}")
        df.to_csv(path, index=False, float_format="%.6g")
        print("wrote", path, df.shape)


if __name__ == "__main__":
    main()
