"""SEJ tests 2a / 2b: exact feasibility of the SEJ quantile-bin targets on a candidate set (linear programme).

IPF reports a residual when it stops; it cannot say whether an exact fit exists. This script answers that: for a
candidate set and a set of scenario x year cells, it minimises the total L1 violation of the bin constraints over
non-negative weights (`joint`), or with every L27 row held at equal total weight (`lt_only`). A minimum of 0 means
an exact fit exists at the bin resolution of the inversion (5 / 25 / 50 / 75 / 95 % quantiles of the record-allowed
SEJ); the minimum is the smallest total misplaced mass otherwise (each misplaced unit counts twice: once short, once
over). Where in the cells an L1 minimum puts the violation is NOT unique, so only the minimum is reported; cell
SUBSETS locate the conflict instead.

Candidate sets: test 2b (python/sej25_pi_resv.py's arms, with its shared bins) and test 2a's densest set
(sej25_lamtc_cands_n125k160.csv, with its own bins as in python/sej25_pi_lamtc.py). Not pre-registered: added
2026-11-29 after the test 2b inversion stalled at a near-identical residual in every arm. Deterministic (HiGHS).
Weights sum to one in `joint` (rows fix it in `lt_only`). Writes outputs/sej25/pi_resv_n125k480/sej25_lp_feasibility.csv. Run with `python -I`.
"""
import argparse
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, identity, vstack

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402
from sej25_pi_lamtc import BIN_MASS, BIN_Q, FIRE_RECORD_END, SCEN_CODE, YEAR_CODE, git_commit  # noqa: E402
from sej25_pi_resv import ARMS, CANDS_GLOB, load  # noqa: E402

CANDS_2A = "outputs/sej25/sej25_lamtc_cands_n125k160.csv"
OUT = "outputs/sej25/pi_resv_n125k480/sej25_lp_feasibility.csv"
CELLS = [(s, y) for s in SCEN_CODE for y in YEAR_CODE]
SUBSETS = {
    "all 9 cells": CELLS,
    "2100 + 2300 (held-out fit)": [c for c in CELLS if c[1] != 2200],
    "all but 2 C / 2100": [c for c in CELLS if c != (2.0, 2100)],
    "5 C cells": [c for c in CELLS if c[0] == 5.0],
    "3.5 + 5 C cells": [c for c in CELLS if c[0] >= 3.5],
    "2 C cells": [c for c in CELLS if c[0] == 2.0],
    "2 C cells + 5 C / 2300": [c for c in CELLS if c[0] == 2.0] + [(5.0, 2300)],
}
VALS = ["net_2100", "net_2200", "net_2300", "fire_year"]


def kept(d):
    """Box candidates kept as in the inversions: no failed run, no firing by FIRE_RECORD_END."""
    w = d.pivot_table(index=["row", "cand"], columns="gsat_2100_C", values=VALS, aggfunc="first")
    fa = d.groupby(["row", "cand"]).failed.any().reindex(w.index)
    fire = w["fire_year"].min(axis=1)
    return w[((~fa) & ~(fire <= FIRE_RECORD_END)).to_numpy() & (w.index.get_level_values("cand") > 0)]


def edges_for(sets, sejv):
    out = {}
    for c in CELLS:
        allv = np.concatenate([b[(f"net_{c[1]}", c[0])].to_numpy() for b in sets])
        sv = sejv[c]
        out[c] = np.quantile(sv[(sv >= allv.min()) & (sv <= allv.max())], BIN_Q)
    return out


def min_violation(b, edges, use, rowfix):
    n = len(b)
    blocks = [csr_matrix((np.ones(n), (np.searchsorted(edges[c], b[(f"net_{c[1]}", c[0])].to_numpy(), side="right"),
                                       np.arange(n))), shape=(6, n)) for c in use]
    m = 6 * len(use)
    a_eq = hstack([vstack(blocks), identity(m), -identity(m)])
    rhs = np.tile(BIN_MASS, len(use))
    if rowfix:
        _, rinv = np.unique(b.index.get_level_values("row"), return_inverse=True)
        r = rinv.max() + 1
        a_eq = vstack([a_eq, hstack([csr_matrix((np.ones(n), (rinv, np.arange(n))), shape=(r, n)), csr_matrix((r, 2 * m))])])
        rhs = np.concatenate([rhs, np.full(r, 1.0 / r)])
    else:
        ## weights sum to one. Without this the LP can shed mass instead of misplacing it (an empty bin of mass p then
        ## costs p, not 2p); exact-fit (zero) answers are unaffected. Caught by [NEG] on the first run, 2026-11-29.
        a_eq = vstack([a_eq, hstack([csr_matrix(np.ones((1, n))), csr_matrix((1, 2 * m))])])
        rhs = np.concatenate([rhs, [1.0]])
    res = linprog(np.concatenate([np.zeros(n), np.ones(2 * m)]), A_eq=a_eq.tocsr(), b_eq=rhs, bounds=(0, None),
                  method="highs")
    if res.status != 0:
        sys.exit(f"LP failed: {res.message}")
    return res.fun


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args()
    if os.path.exists(args.out):
        sys.exit(f"refusing to overwrite {args.out}")
    sej = sm.load()
    sejv = {(s, y): (sej[f"E{SCEN_CODE[s]}_{YEAR_CODE[y]}"] + sej[f"W{SCEN_CODE[s]}_{YEAR_CODE[y]}"]).to_numpy()
            for s, y in CELLS}
    d2b, files, prov2b = load(CANDS_GLOB)
    sets = {a: kept(d2b[d2b.arm == a]) for a in ARMS}
    e2b = edges_for(list(sets.values()), sejv)                       # shared bins, as in sej25_pi_resv.py
    d2a = pd.read_csv(CANDS_2A)
    s2a = kept(d2a)
    e2a = edges_for([s2a], sejv)                                     # own bins, as in sej25_pi_lamtc.py
    # [NEG] negative control: remove every candidate in one bin of one cell; an exact fit is then impossible and the
    # minimum violation must be at least twice that bin's target mass (short there, over elsewhere).
    b0 = sets["both"]; c0 = (5.0, 2300); k0 = 5
    gone = np.searchsorted(e2b[c0], b0[(f"net_{c0[1]}", c0[0])].to_numpy(), side="right") == k0
    vneg = min_violation(b0[~gone], e2b, [c0], False)
    print(f"[NEG] 2b both without its {int(gone.sum())} candidates in {c0} bin {k0}: min violation {vneg:.4f} "
          f"(must be >= {2 * BIN_MASS[k0]:.2f})")
    if vneg < 2 * BIN_MASS[k0] - 1e-9:
        sys.exit("[NEG] FAIL: the LP reports a fit that cannot exist")
    jobs = [("2b " + a, sets[a], e2b, prov2b) for a in ARMS] + \
           [("2a n125k160 (stock)", s2a, e2a, d2a.provenance.iloc[0].split(" | ")[0])]
    out = []
    for name, b, e, cprov in jobs:
        for sub, use in SUBSETS.items():
            if name.startswith("2a") and sub not in ("all 9 cells", "2100 + 2300 (held-out fit)"):
                continue
            for var, rowfix in (("joint", False), ("lt_only", True)):
                v = min_violation(b, e, use, rowfix)
                print(f"{name:22s} {sub:28s} {var:8s} min L1 violation {v:.4f}")
                out.append({"candidates": name, "n_candidates": len(b), "cells": sub, "variant": var,
                            "min_l1_violation": round(v, 6), "exact_fit": v < 1e-7, "candidate_prov": cprov})
    out = pd.DataFrame(out)
    out["provenance"] = (f"python/sej25_lp_feasibility.py @ {git_commit()} | HiGHS LP, min total L1 violation of the SEJ AIS "
                         f"quantile-bin targets {BIN_Q} | 2b: {len(files)} chunk files, shared bins across arms | 2a: "
                         f"{os.path.basename(CANDS_2A)}, own bins | SEJ {sm.SEJ_DOI}, mm SLE rel 2005")
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    out.to_csv(args.out, index=False)
    print("wrote", args.out, out.shape)


if __name__ == "__main__":
    main()
