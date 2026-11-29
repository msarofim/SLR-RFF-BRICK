"""Gate for the IPF in python/sej25_pi_lamtc.py: a synthetic case with a KNOWN answer, plus mutations that must fail.

Synthetic: candidates (x, y) ~ U(0, 1)^2 in N_ROWS rows of K. Three cells carry DIFFERENT information: x, y and
x + y (a first version used three monotone functions of x alone; their bins were identical, so a shuffled cell was
invisible and the mutation could not fail). Target: x ~ Beta(2, 5), y ~ Beta(5, 2), independent. Bin edges are the
target's quantiles per cell (x + y by a large target sample), as the real script uses SEJ quantiles per cell.
A working IPF must (1) meet every bin constraint, (2) recover the target CDFs of x and y at their bin edges, and
(3) with row constraints, hold every row at 1/N_ROWS.
Tolerances: bins and CDFs to 2x the IPF tolerance (the constraints are met to TOL by construction); x + y is
checked against its target-sample quantiles to 3 standard errors of a binomial proportion on N_TARGET draws.
Mutations: (a) the y cell's bins shuffled (wrong object) must fail (2); (b) the row step skipped must fail (3).
Run with `python -I python/test_sej25_ipf.py`; exits non-zero on failure.
"""
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sej25_pi_lamtc import BIN_MASS, BIN_Q, TOL, ipf  # noqa: E402

SEED = 20261129
N_ROWS, K = 2000, 10
N_TARGET = 1_000_000
rng = np.random.default_rng(SEED)
x = rng.uniform(0, 1, N_ROWS * K)
y = rng.uniform(0, 1, N_ROWS * K)
rows = np.repeat(np.arange(N_ROWS), K)
x = np.clip(x + 0.05 * (rows % 3 - 1), 0, 1)        # rows matter: a row-blind fit over-uses some rows
tx, ty = stats.beta(2, 5), stats.beta(5, 2)
ts = tx.rvs(N_TARGET, random_state=rng) + ty.rvs(N_TARGET, random_state=rng)
edges = [tx.ppf(BIN_Q), ty.ppf(BIN_Q), np.quantile(ts, BIN_Q)]
cellv = [x, y, x + y]
bins = [np.searchsorted(e, v, side="right") for e, v in zip(edges, cellv)]


def check(w, label, rowfix):
    bin_dev = max(np.abs(np.bincount(b, weights=w, minlength=len(BIN_MASS)) - BIN_MASS).max() for b in bins)
    cdf_err = max(max(abs(w[x <= q].sum() - p) for q, p in zip(edges[0], BIN_Q)),
                  max(abs(w[y <= q].sum() - p) for q, p in zip(edges[1], BIN_Q)))
    se_tol = 3 * np.sqrt(0.25 / N_TARGET)
    ok = bin_dev < 2 * TOL + se_tol and cdf_err < 2 * TOL
    row_err = np.abs(np.bincount(rows, weights=w) - 1 / N_ROWS).max() * N_ROWS
    ok &= (row_err < 0.05) if rowfix else True
    print(f"{label:34s} true-bin dev {bin_dev:.2e} | CDF err {cdf_err:.2e} (tol {2*TOL:.0e}) | row err (rel) {row_err:.3f}"
          f"{' (checked)' if rowfix else ''} -> {'PASS' if ok else 'FAIL'}")
    return ok


fails = []
w, s, d = ipf(bins, [BIN_MASS] * 3)
fails += [] if check(w, "expected PASS: joint", False) else ["joint"]
w, s, d = ipf(bins, [BIN_MASS] * 3, rows)
fails += [] if check(w, "expected PASS: row-fixed", True) else ["row-fixed"]
w, s, d = ipf([bins[0], rng.permutation(bins[1]), bins[2]], [BIN_MASS] * 3)
mut_a = not check(w, "MUTATION a (y bins shuffled)", False)
w, s, d = ipf(bins, [BIN_MASS] * 3, None)
mut_b = not check(w, "MUTATION b (row step skipped)", True)
print("mutation a caught:", mut_a, "| mutation b caught:", mut_b)
if fails or not (mut_a and mut_b):
    sys.exit(f"IPF gate FAILED: {fails}, mutations caught a={mut_a} b={mut_b}")
print("IPF gate PASSED")
