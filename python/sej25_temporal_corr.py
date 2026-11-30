"""How tightly does DAIS tie a draw's 2100, 2200 and 2300 Antarctic contributions together, against the SEJ / FACTS2
temporal coupling (preprint SI Text S8, Table S12)?

Metric everywhere: Gaussianized-rank correlation, as in the SEJ coupling (ice-sheet-sej-2025
scripts/interpolation/temporal_dependence/02_TEMPORAL_COUPLING_EMULANDICE2050_12VAR_MAXDET.py, `zscore_rank`): average
rank / (n + 1) -> normal score -> Pearson. Weighted ensembles use the weighted analogue (mid-point cumulative weight).

A. FACTS2 target for the Antarctic TOTAL. Table S12 gives EAIS and WAIS separately; DAIS has one Antarctic volume. The
   coupling script imposes EAIS and WAIS blocks (DeConto et al. 2021) and a GrIS block (FittedISMIP), the SEJ file's
   same-year E/W/G dependence at 2100 / 2200 / 2300, and an emulandice E-W value at 2050, and fills every other entry by
   maximum-determinant completion; its DP21 total-AIS matrix is diagnostic only. This script rebuilds that 12 x 12 target
   from the Zenodo correlation CSVs (scenario map rcp26/45/85 and ssp126/245/585 Pearson, eigen floor 1e-4, as in
   scripts/shared/core_config.py), completes it the same way, draws a Gaussian copula from it, maps each E and W margin
   through the SEJ file's marginal, and sums. The emulandice 2050 E-W value is not available here, so it is run at
   RHO_EW_2050 in {0, 0.5, 0.9}. Approximation: FACTS2 rank-matches intact SEJ year panels; this uses a Gaussian copula
   with the same Gaussianized-rank same-year dependence.
B. DAIS (AIS net, mm SLE rel 2005; rank correlation is offset-free):
   - L27 posterior on the SEJ paths (test 1 draws, canonical OHC per scenario), unscreened and record-screened
     (|cum 1979-2023 - 1.328| <= 3 x 0.14 cm, IMBIE 2026, as python/sej25_reach_summary.py);
   - test 2b candidates (L27 rows x (lambda, T_crit)), kept-filter as python/sej25_lp_feasibility.py, box-uniform;
   - IPF (python/sej25_pi_lamtc.ipf) on the six-bin targets of test 2b (all 9 cells; lt_only / joint), recomputed;
   - IPF on the ELICITED 5 / 50 / 95 of the record-allowed SEJ (target T of python/sej25_lp_elicited.py; Bob Kopp 11-30).
Gates: [S12] reconstructed EAIS / WAIS / GrIS blocks equal Table S12's target column (typed in) within 0.0015 (3-decimal
rounding + eigen floor); [SIM] the simulated copula's per-sheet temporal correlations equal R within 0.005 (sampling se
~0.002 at n = 200,000); [IPF-REPRO] recomputed six-bin ESS equal the stored test 2b ESS (sej25_pi_params.csv) within
0.1 %; [CONV] every elicited-percentile IPF converged (max dev < TOL; the six-bin rerun is reproduction only).
Seed SIM_SEED, applied immediately before the copula draw for each (warming, RHO_EW_2050); stamped in the output.
Writes outputs/sej25/sej25_temporal_corr.csv. Run with `python -I`.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm, rankdata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sej25_marginals as sm  # noqa: E402
from sej25_lp_elicited import Q as Q_ELICITED  # noqa: E402
from sej25_lp_feasibility import kept  # noqa: E402
from sej25_pi_lamtc import BIN_MASS, BIN_Q, MAX_SWEEPS, SCEN_CODE, TOL, YEAR_CODE, git_commit, ipf  # noqa: E402
from sej25_pi_resv import CANDS_GLOB, load  # noqa: E402

OUT = "outputs/sej25/sej25_temporal_corr.csv"
REACH = "outputs/sej25/sej25_reach_draws.csv"
PARAMS_2B = "outputs/sej25/pi_resv_n125k480/sej25_pi_params.csv"
TC = "data/sej2025/temporal_correlation"
DP21 = {2.0: "rcp26", 3.5: "rcp45", 5.0: "rcp85"}
GRIS = {2.0: "ssp126", 3.5: "ssp245", 5.0: "ssp585"}
OHC_TAG = {2.0: "ssp126", 3.5: "ssp245", 5.0: "ssp585"}
EIGEN_FLOOR = 1e-4
RHO_EW_2050 = [0.0, 0.5, 0.9]
N_SIM = 200_000
SIM_SEED = 20261130
IMBIE_CUM_7923, RECORD_K = (1.328, 0.14), 3.0
YEARS4 = [2050, 2100, 2200, 2300]
YEARS = [2100, 2200, 2300]
PAIRS = [(2100, 2200), (2100, 2300), (2200, 2300)]
COMP = ["E", "W", "G"]
POS = {(c, y): 3 * i + j for i, y in enumerate(YEARS4) for j, c in enumerate(COMP)}
ARMS_USED = ["control", "both"]
## SI Table S12 "Target correlation" for the three future pairs (2100-2200, 2100-2300, 2200-2300)
S12 = {("E", 2.0): (0.888, 0.879, 0.962), ("W", 2.0): (0.877, 0.812, 0.977), ("G", 2.0): (0.891, 0.841, 0.995),
       ("E", 3.5): (0.908, 0.761, 0.907), ("W", 3.5): (0.836, 0.777, 0.982), ("G", 3.5): (0.922, 0.889, 0.997),
       ("E", 5.0): (0.875, 0.757, 0.974), ("W", 5.0): (0.659, 0.471, 0.883), ("G", 5.0): (0.976, 0.967, 0.999)}


def zrank(x, w=None):
    """Gaussianized rank: average rank / (n + 1) (unweighted) or mid-point cumulative weight (weighted), standardised."""
    x = np.asarray(x, float)
    if w is None:
        u = rankdata(x, method="average") / (len(x) + 1.0)
    else:
        w = np.asarray(w, float) / np.sum(w)
        o = np.argsort(x, kind="mergesort")
        xs, ws = x[o], w[o]
        cum = np.cumsum(ws) - ws
        _, first, inv = np.unique(xs, return_index=True, return_inverse=True)
        grp_w = np.bincount(inv, weights=ws)
        us = cum[first][inv] + 0.5 * grp_w[inv]          # ties share the mid-point of their group
        u = np.empty_like(us)
        u[o] = us
        u = np.clip(u, 1e-12, 1 - 1e-12)
    z = norm.ppf(u)
    m = np.average(z, weights=w)
    s = np.sqrt(np.average((z - m) ** 2, weights=w))
    return (z - m) / s


def wcorr(a, b, w=None):
    if w is None:
        return float(np.corrcoef(a, b)[0, 1])
    w = np.asarray(w, float) / np.sum(w)
    ma, mb = np.average(a, weights=w), np.average(b, weights=w)
    return float(np.sum(w * (a - ma) * (b - mb)) / np.sqrt(np.sum(w * (a - ma) ** 2) * np.sum(w * (b - mb) ** 2)))


def temporal(vals, w=None):
    """vals: {year: array}. Gaussianized-rank correlation for each pair of years."""
    z = {y: zrank(v, w) for y, v in vals.items()}
    return {p: wcorr(z[p[0]], z[p[1]], w) for p in PAIRS}


def load_corr(path):
    df = pd.read_csv(path, index_col=0)
    df.columns = [str(c).strip() for c in df.columns]
    df.index = [str(int(float(i))) for i in df.index]
    return df.loc[[str(y) for y in YEARS4], [str(y) for y in YEARS4]].to_numpy(float)


def regularize(r):
    r = 0.5 * (r + r.T)
    vals, vecs = np.linalg.eigh(r)
    out = vecs @ np.diag(np.maximum(vals, EIGEN_FLOOR)) @ vecs.T
    d = np.sqrt(np.diag(out))
    out = out / np.outer(d, d)
    out = 0.5 * (out + out.T)
    np.fill_diagonal(out, 1.0)
    return out


def maxdet_complete(fixed):
    """Maximum-logdet completion of the NaN entries (as the coupling script: feasibility by SLSQP, then L-BFGS-B)."""
    unk = [(i, j) for i in range(12) for j in range(i + 1, 12) if not np.isfinite(fixed[i, j])]

    def mat(x):
        r = fixed.copy()
        for v, (i, j) in zip(x, unk):
            r[i, j] = r[j, i] = v
        return r

    best, beig = None, -np.inf
    for start in (np.zeros(len(unk)),):
        res = minimize(lambda x: -np.linalg.eigvalsh(mat(x)).min(), start, method="SLSQP",
                       bounds=[(-0.999, 0.999)] * len(unk), options={"ftol": 1e-10, "maxiter": 5000})
        e = np.linalg.eigvalsh(mat(res.x)).min()
        if e > beig:
            best, beig = res.x.copy(), e
    if beig <= 1e-8:
        sys.exit(f"no positive-definite completion (min eig {beig:.2e})")

    def obj(x):
        r = mat(x)
        sign, logdet = np.linalg.slogdet(r)
        if sign <= 0 or np.linalg.eigvalsh(r)[0] <= 1e-8:
            return 1e12, np.zeros_like(x)
        p = np.linalg.inv(r)
        return -float(logdet), np.array([-2.0 * p[i, j] for i, j in unk])

    res = minimize(obj, best, jac=True, method="L-BFGS-B", bounds=[(-0.999, 0.999)] * len(unk),
                   options={"ftol": 1e-12, "gtol": 1e-9, "maxiter": 6000, "maxls": 100})
    r = mat(res.x)
    if np.linalg.eigvalsh(r)[0] <= 1e-8:
        sys.exit("completion not positive definite")
    return r, bool(res.success)


def part_a(mc):
    rows, s12_dev, sim_dev = [], [], []
    for s in SCEN_CODE:
        blocks = {"E": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_eais_{DP21[s]}_temporal_correlation.csv")),
                  "W": regularize(load_corr(f"{TC}/DeConto 2021 EAIS and WAIS Temporal Correlation/dp21_wais_{DP21[s]}_temporal_correlation.csv")),
                  "G": regularize(load_corr(f"{TC}/FittedISMIP GrIS Temporal Correlation/GrIS_FittedISMIP_{GRIS[s]}_Pearson.csv"))}
        for c in COMP:                                            # [S12]
            got = [blocks[c][YEARS4.index(a), YEARS4.index(b)] for a, b in PAIRS]
            s12_dev.append(max(abs(g - t) for g, t in zip(got, S12[(c, s)])))
        col = {(c, y): mc[f"{c}{SCEN_CODE[s]}_{YEAR_CODE[y]}"].to_numpy() for c in COMP for y in YEARS}
        for rho50 in RHO_EW_2050:
            fixed = np.full((12, 12), np.nan)
            np.fill_diagonal(fixed, 1.0)
            for c in COMP:
                for i, a in enumerate(YEARS4):
                    for j, b in enumerate(YEARS4):
                        fixed[POS[(c, a)], POS[(c, b)]] = blocks[c][i, j]
            fixed[POS[("E", 2050)], POS[("W", 2050)]] = fixed[POS[("W", 2050)], POS[("E", 2050)]] = rho50
            for y in YEARS:
                z3 = np.column_stack([zrank(col[(c, y)]) for c in COMP])
                c3 = np.corrcoef(z3, rowvar=False)
                for a in range(3):
                    for b in range(a + 1, 3):
                        fixed[POS[(COMP[a], y)], POS[(COMP[b], y)]] = fixed[POS[(COMP[b], y)], POS[(COMP[a], y)]] = c3[a, b]
            r, ok = maxdet_complete(fixed)
            rng = np.random.default_rng(SIM_SEED)                  # seed applied immediately before the draw
            z = rng.standard_normal((N_SIM, 12)) @ np.linalg.cholesky(r).T
            u = norm.cdf(z)
            sim = {}
            for c in ("E", "W"):
                tz = temporal({y: z[:, POS[(c, y)]] for y in YEARS})          # [SIM] on the latent scores
                for p in PAIRS:
                    sim_dev.append(abs(tz[p] - r[POS[(c, p[0])], POS[(c, p[1])]]))
                    rows.append({"source": "FACTS2 target (rebuilt)", "quantity": f"{c}AIS", "gsat_2100_C": s,
                                 "rho_ew_2050": rho50, "pair": f"{p[0]}-{p[1]}", "corr": r[POS[(c, p[0])], POS[(c, p[1])]],
                                 "n": N_SIM, "ess": np.nan, "maxdet_success": ok})
                sim[c] = {y: np.quantile(col[(c, y)], u[:, POS[(c, y)]], method="inverted_cdf") for y in YEARS}
            tot = temporal({y: sim["E"][y] + sim["W"][y] for y in YEARS})
            for p in PAIRS:
                rows.append({"source": "FACTS2 target (rebuilt)", "quantity": "AIS total", "gsat_2100_C": s,
                             "rho_ew_2050": rho50, "pair": f"{p[0]}-{p[1]}", "corr": tot[p], "n": N_SIM, "ess": np.nan,
                             "maxdet_success": ok})
    return rows, s12_dev, sim_dev


def dais_rows(source, vals_by_s, w=None, extra=None):
    out = []
    for s, vals in vals_by_s.items():
        t = temporal(vals, w)
        ess = len(next(iter(vals.values()))) if w is None else 1.0 / np.sum((np.asarray(w) / np.sum(w)) ** 2)
        for p in PAIRS:
            out.append({"source": source, "quantity": "AIS total (DAIS)", "gsat_2100_C": s, "pair": f"{p[0]}-{p[1]}",
                        "corr": t[p], "n": len(next(iter(vals.values()))), "ess": ess, **(extra or {})})
    return out


def main():
    if os.path.exists(OUT):
        sys.exit(f"refusing to overwrite {OUT}")
    mc = sm.load()
    rows, s12_dev, sim_dev = part_a(mc)
    print(f"[S12] max |rebuilt - Table S12 target| {max(s12_dev):.4f} over {len(s12_dev)} blocks (gate 0.0015)")
    if max(s12_dev) > 0.0015:
        sys.exit("[S12] FAIL")
    print(f"[SIM] max |simulated - R| over {len(sim_dev)} EAIS/WAIS pairs {max(sim_dev):.4f} (gate 0.005)")
    if max(sim_dev) > 0.005:
        sys.exit("[SIM] FAIL")

    # B1. L27 on the SEJ paths (test 1)
    d = pd.read_csv(REACH, usecols=["ensemble", "draw", "gsat_2100_C", "ohc_tag", "failed", "net_2100", "net_2200",
                                    "net_2300", "cum_7923_cm"])
    l27 = d[(d.ensemble == "L27") & ~d.failed & (d.ohc_tag == d.gsat_2100_C.map(OHC_TAG))]
    for screen in ("none", "record"):
        by_s = {}
        for s, g in l27.groupby("gsat_2100_C"):
            if screen == "record":
                g = g[(g.cum_7923_cm - IMBIE_CUM_7923[0]).abs() <= RECORD_K * IMBIE_CUM_7923[1]]
            by_s[s] = {y: g[f"net_{y}"].to_numpy() for y in YEARS}
        rows += dais_rows(f"L27 posterior, screen {screen}", by_s)

    # B2-B4. test 2b candidates: box-uniform, IPF six-bin (recomputed), IPF on the elicited 5/50/95
    d2b, files, prov2b = load(CANDS_GLOB)
    sets = {a: kept(d2b[d2b.arm == a]) for a in ["control", "resv", "lag", "both"]}
    cells = [(s, y) for s in SCEN_CODE for y in YEARS]
    allv = {c: np.concatenate([b[(f"net_{c[1]}", c[0])].to_numpy() for b in sets.values()]) for c in cells}
    sejv = {c: (mc[f"E{SCEN_CODE[c[0]]}_{YEAR_CODE[c[1]]}"] + mc[f"W{SCEN_CODE[c[0]]}_{YEAR_CODE[c[1]]}"]).to_numpy()
            for c in cells}
    inr = {c: sejv[c][(sejv[c] >= allv[c].min()) & (sejv[c] <= allv[c].max())] for c in cells}
    targets = {"six-bin (test 2b)": (np.array(BIN_Q), BIN_MASS),
               "elicited 5/50/95": (Q_ELICITED, np.diff(np.concatenate([[0.0], Q_ELICITED, [1.0]])))}
    stored = pd.read_csv(PARAMS_2B)
    repro, conv = [], []
    for a in ARMS_USED:
        b = sets[a]
        rows_id = b.index.get_level_values("row").to_numpy()
        vals = {s: {y: b[(f"net_{y}", s)].to_numpy() for y in YEARS} for s in SCEN_CODE}
        rows += dais_rows(f"2b {a}, box-uniform", vals, None, {"arm": a})
        for tname, (q, mass) in targets.items():
            binidx = [np.searchsorted(np.quantile(inr[c], q), b[(f"net_{c[1]}", c[0])].to_numpy(), side="right") for c in cells]
            for var, rowfix in (("lt_only", True), ("joint", False)):
                w, sweeps, dev = ipf(binidx, [mass for _ in cells], rows_id if rowfix else None)
                conv.append((a, tname, var, dev, sweeps))
                ess = 1.0 / np.sum(w ** 2)
                if tname.startswith("six"):
                    ref = stored[(stored.arm == a) & (stored.density == "full") & (stored.variant == var)].ess.iloc[0]
                    repro.append((a, var, ess, ref))
                rows += dais_rows(f"2b {a}, IPF {tname}, {var}", vals, w, {"arm": a, "ipf_sweeps": sweeps, "ipf_max_dev": dev})
    for a, var, ess, ref in repro:
        print(f"[IPF-REPRO] {a} {var}: ESS {ess:.2f} vs stored {ref:.2f}")
    if any(abs(e - r) / r > 1e-3 for _, _, e, r in repro):
        sys.exit("[IPF-REPRO] FAIL")
    ## [CONV] applies to the elicited-percentile fits only. The six-bin rerun reproduces test 2b ([IPF-REPRO]); its stock-arm
    ## fits cannot converge because the six-bin targets are infeasible for them (python/sej25_lp_feasibility.py, 11-29:
    ## min L1 0.10). The first run gated all fits and stopped on those (2026-11-30, no output written); re-scoped here.
    for a, t, v, dev, sw in conv:
        print(f"[CONV] {a} {t} {v}: max dev {dev:.2e} in {sw} sweeps (tol {TOL:g})"
              + ("" if t.startswith("elicited") else "  (reproduction of test 2b; not gated)"))
    if any(dev >= TOL for a, t, v, dev, _ in conv if t.startswith("elicited")):
        sys.exit("[CONV] FAIL on an elicited-percentile fit")

    out = pd.DataFrame(rows)
    out["provenance"] = (f"python/sej25_temporal_corr.py @ {git_commit()} | Gaussianized-rank correlation (rank/(n+1), "
                         f"weighted mid-point for IPF) | FACTS2 target rebuilt from Zenodo 23543612 DP21 {DP21} / FittedISMIP "
                         f"{GRIS} Pearson, eigen floor {EIGEN_FLOOR}, maxdet completion, Gaussian copula n={N_SIM} seed "
                         f"{SIM_SEED} (numpy default_rng, before each draw), emulandice 2050 E-W unknown -> {RHO_EW_2050} | "
                         f"DAIS: {os.path.basename(REACH)} (L27, OHC {OHC_TAG}) and test 2b candidates ({len(files)} chunks, "
                         f"{prov2b}); IPF tol {TOL:g}, max {MAX_SWEEPS} sweeps | AIS net mm SLE rel 2005")
    out.to_csv(OUT, index=False)
    print("wrote", OUT, out.shape)


if __name__ == "__main__":
    main()
