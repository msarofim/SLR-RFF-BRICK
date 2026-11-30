"""SEJ AIS targets at the ELICITED percentiles only (5 / 50 / 95): exact-feasibility LP on the test 2a / 2b candidates.

Bob Kopp, email 2026-11-30: fit the elicited percentiles, not the Monte Carlo draws. The experts gave 5 / 50 / 95 per
process (instrument p. 9); the 25 / 75 bin edges of tests 2a / 2b (python/sej25_lp_feasibility.py) were not elicited.
DAIS has one Antarctic volume, so its target is the AIS net (E + W, each A + D + R), whose percentiles are derived from
the Monte Carlo samples (their E-W and A-D dependence), as Bob suggests for the correlation structure.

Three target sets per scenario x year cell (bins below q05, q05-q50, q50-q95, above q95):
  T   edges = 5 / 50 / 95 % quantiles of the RECORD-ALLOWED SEJ (values inside the candidates' range), masses
      .05 / .45 / .45 / .05. A coarsening of the 11-29 six-bin targets (same 5 / 50 / 95 edges, 25 / 75 dropped).
  E1  edges = the ELICITED 5 / 50 / 95 (full SEJ), masses .05 / .45 / .45 / .05. No truncation: SEJ mass outside the
      candidates' range is counted as misplaced.
  E2  edges = the ELICITED 5 / 50 / 95 (full SEJ), masses = full-SEJ mass of each bin inside the candidates' range,
      renormalised. The elicited percentiles kept as bin edges, conditioned on the record-allowed part.
Gates (each from arithmetic, not from a model):
  [T<=6bin] coarsening relaxes constraints, so T's minimum <= the 11-29 six-bin minimum in every matching row.
  [E1>=empty] each cell's target mass in candidate-free bins is misplaced twice, so E1 >= 2 x the sum of that mass.
  [NEG] removing one bin's candidates in one cell forces a violation >= 2 x that bin's mass.
Candidates, kept-filter and record-allowed range are those of python/sej25_lp_feasibility.py. Deterministic (HiGHS).
Not pre-registered as a test; expectations written in chat before the first run (session 2026-11-30b).
Writes outputs/sej25/pi_resv_n125k480/sej25_lp_elicited.csv. Run with `python -I`.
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
from sej25_lp_feasibility import CANDS_2A, CELLS, SUBSETS, kept  # noqa: E402
from sej25_pi_lamtc import SCEN_CODE, YEAR_CODE, git_commit  # noqa: E402
from sej25_pi_resv import ARMS, CANDS_GLOB, load  # noqa: E402

Q = np.array([0.05, 0.50, 0.95])                      # the elicited percentiles (instrument p. 9)
MASS_FULL = np.diff(np.concatenate([[0.0], Q, [1.0]]))  # .05 .45 .45 .05
SIX_BIN = "outputs/sej25/pi_resv_n125k480/sej25_lp_feasibility.csv"
OUT = "outputs/sej25/pi_resv_n125k480/sej25_lp_elicited.csv"
NB = len(Q) + 1


def cand_range(sets, c):
    allv = np.concatenate([b[(f"net_{c[1]}", c[0])].to_numpy() for b in sets])
    return allv.min(), allv.max()


def targets(sets, sejv):
    """Per cell and target set: (edges, masses), plus the candidates' range."""
    out = {"T": {}, "E1": {}, "E2": {}}
    rng = {}
    for c in CELLS:
        sv = sejv[c]
        lo, hi = cand_range(sets, c)
        rng[c] = (lo, hi)
        inr = sv[(sv >= lo) & (sv <= hi)]
        out["T"][c] = (np.quantile(inr, Q), MASS_FULL.copy())
        e = np.quantile(sv, Q)
        out["E1"][c] = (e, MASS_FULL.copy())
        k = np.searchsorted(e, inr, side="right")
        out["E2"][c] = (e, np.bincount(k, minlength=NB) / len(inr))
    return out, rng


def binidx(b, c, edges):
    return np.searchsorted(edges, b[(f"net_{c[1]}", c[0])].to_numpy(), side="right")


def min_violation(b, tg, use, rowfix):
    n = len(b)
    blocks = [csr_matrix((np.ones(n), (binidx(b, c, tg[c][0]), np.arange(n))), shape=(NB, n)) for c in use]
    m = NB * len(use)
    a_eq = hstack([vstack(blocks), identity(m), -identity(m)])
    rhs = np.concatenate([tg[c][1] for c in use])
    if rowfix:
        _, rinv = np.unique(b.index.get_level_values("row"), return_inverse=True)
        r = rinv.max() + 1
        a_eq = vstack([a_eq, hstack([csr_matrix((np.ones(n), (rinv, np.arange(n))), shape=(r, n)), csr_matrix((r, 2 * m))])])
        rhs = np.concatenate([rhs, np.full(r, 1.0 / r)])
    else:
        a_eq = vstack([a_eq, hstack([csr_matrix(np.ones((1, n))), csr_matrix((1, 2 * m))])])
        rhs = np.concatenate([rhs, [1.0]])
    res = linprog(np.concatenate([np.zeros(n), np.ones(2 * m)]), A_eq=a_eq.tocsr(), b_eq=rhs, bounds=(0, None),
                  method="highs")
    if res.status != 0:
        sys.exit(f"LP failed: {res.message}")
    return res.fun


def empty_mass(b, tg, use):
    """Target mass in bins that hold no candidate, summed over cells."""
    tot = 0.0
    for c in use:
        occ = np.bincount(binidx(b, c, tg[c][0]), minlength=NB) > 0
        tot += tg[c][1][~occ].sum()
    return tot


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
    tg2b, rng2b = targets(list(sets.values()), sejv)                 # shared across the 2b arms, as in 11-29
    d2a = pd.read_csv(CANDS_2A)
    s2a = kept(d2a)
    tg2a, rng2a = targets([s2a], sejv)

    # target table, for the record
    rows = []
    for c in CELLS:
        sv = sejv[c]
        lo, hi = rng2b[c]
        rows.append({"cell": f"{c[0]} C / {c[1]}", "elicited_q05": np.quantile(sv, .05), "elicited_q50": np.quantile(sv, .5),
                     "elicited_q95": np.quantile(sv, .95), "cand_min_2b": lo, "cand_max_2b": hi,
                     "sej_mass_below_cand_min": (sv < lo).mean(), "sej_mass_above_cand_max": (sv > hi).mean(),
                     "E2_masses": " / ".join(f"{x:.3f}" for x in tg2b["E2"][c][1])})
    print(pd.DataFrame(rows).round(3).to_string(index=False))

    # [NEG] on each target set: arm "both", 5 C / 2300, the highest bin with nonzero target mass
    b0 = sets["both"]; c0 = (5.0, 2300)
    for ts in ("T", "E1", "E2"):
        e, mass = tg2b[ts][c0]
        k0 = int(np.flatnonzero(mass > 0).max())
        gone = binidx(b0, c0, e) == k0
        v = min_violation(b0[~gone], tg2b[ts], [c0], False)
        print(f"[NEG] {ts}: 2b both without its {int(gone.sum())} candidates in {c0} bin {k0}: {v:.4f} "
              f"(must be >= {2 * mass[k0]:.4f})")
        if v < 2 * mass[k0] - 1e-9:
            sys.exit(f"[NEG] FAIL ({ts})")

    jobs = [("2b " + a, sets[a], tg2b, prov2b) for a in ARMS] + \
           [("2a n125k160 (stock)", s2a, tg2a, d2a.provenance.iloc[0].split(" | ")[0])]
    out = []
    for name, b, tg, cprov in jobs:
        for sub, use in SUBSETS.items():
            if name.startswith("2a") and sub not in ("all 9 cells", "2100 + 2300 (held-out fit)"):
                continue
            for ts in ("T", "E1", "E2"):
                em = empty_mass(b, tg[ts], use)
                for var, rowfix in (("joint", False), ("lt_only", True)):
                    v = min_violation(b, tg[ts], use, rowfix)
                    print(f"{name:22s} {sub:28s} {ts:3s} {var:8s} min L1 {v:.4f}  (empty-bin mass {em:.4f})")
                    out.append({"candidates": name, "n_candidates": len(b), "cells": sub, "targets": ts,
                                "variant": var, "min_l1_violation": round(v, 6), "exact_fit": v < 1e-7,
                                "empty_bin_mass": round(em, 6), "candidate_prov": cprov})
    out = pd.DataFrame(out)

    # [E1>=empty]: every target set, every row (it holds for T and E2 too)
    bad = out[out.min_l1_violation < 2 * out.empty_bin_mass - 1e-7]
    if len(bad):
        sys.exit(f"[E1>=empty] FAIL:\n{bad}")
    print("[E1>=empty] pass: min L1 >= 2 x empty-bin mass in every row")
    # [T<=6bin]
    six = pd.read_csv(SIX_BIN)
    m = out[out.targets == "T"].merge(six[["candidates", "cells", "variant", "min_l1_violation"]],
                                     on=["candidates", "cells", "variant"], suffixes=("", "_6bin"))
    if len(m) != (out.targets == "T").sum():
        sys.exit(f"[T<=6bin] row mismatch: {len(m)} matched of {(out.targets == 'T').sum()}")
    bad = m[m.min_l1_violation > m.min_l1_violation_6bin + 1e-6]
    if len(bad):
        sys.exit(f"[T<=6bin] FAIL:\n{bad}")
    print(f"[T<=6bin] pass on {len(m)} rows")

    out["provenance"] = (f"python/sej25_lp_elicited.py @ {git_commit()} | HiGHS LP, min total L1 violation of SEJ AIS net "
                         f"(E+W) targets at the elicited percentiles {list(Q)}: T = record-allowed quantiles, E1 = elicited "
                         f"edges + full masses, E2 = elicited edges + record-allowed masses | 2b: {len(files)} chunk files, "
                         f"shared targets across arms | 2a: {os.path.basename(CANDS_2A)}, own targets | SEJ {sm.SEJ_DOI} "
                         f"(Kopp et al. preprint ESSOAr 10.22541/essoar.15011810/v1), mm SLE rel 2005")
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    out.to_csv(args.out, index=False)
    print("wrote", args.out, out.shape)


if __name__ == "__main__":
    main()
