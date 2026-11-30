## ============================================================================
## sej25_gis_reach.jl — TEST G1: CAN LADRILLO'S GREENLAND MODULE REACH THE SEJ 2025 GREENLAND DISTRIBUTIONS?
##
## The Greenland analogue of test 1 (sej25_reach.jl). The SEJ 2025 (Kopp et al., Zenodo 10.5281/zenodo.23543612;
## data/sej2025/README.md) gives Greenland's net contribution at 2100 / 2200 / 2300 under three GSAT paths that reach
## 2.0 / 3.5 / 5.0 C in 2100 and stay flat. This asks which of those values the Greenland module (greenland_3basin,
## L27's :basins2 variant) can produce at all, and with which parameters. No sampler, no likelihood.
##
## ENSEMBLES (the Greenland columns differ; every other column is a paired L27 row):
##   L27      the paper's posterior, rows thinned to NTHIN
##   prior    Greenland parameters drawn from the priors AS CODED in the L27 calibration (outputs/ladrillo_priors_L27.csv:
##            truncated normals; gis_slow_w flat), with the --gis-ordered wedge (alpha_s <= alpha_f AND beta_s <= beta_f)
##            imposed by rejection, exactly as the calibrator's log-prior does
##   tapwide  L27 rows (cycled) with the volume tap (the above-threshold reservoir) drawn from a DESIGN box: onset uniform
##            on TAP_ONSET (K global, rel 1850-1900), V uniform on TAP_V (m SLE), tau log-uniform on TAP_TAU (yr), in the
##            shipped FORM (2-stage cascade, whole-sheet home, ramp width as shipped). A design for reachability, not a prior.
## TAP ARMS: L27 and prior run twice, tap OFF (V = 0, the build default) and tap SHIPPED (GIS_TAP_CELL: onset 4.69 K,
## V 5.64 m, tau 800 yr). The tap is likelihood-inert (it cannot fire before 2025), so the same rows serve both arms.
## TAP_ONSET starts above the 2025 warming, so no design draw fires inside the record (checked through cum_7923_cm).
##
## CLIMATE: FaIR mean GMST (HIST_TAG) through HIST_END, then linear through the SEJ anchors, flat after 2100
## (sej25_common.jl). The regional Greenland driver is built per draw from that draw's gis_amp and the amp law, as in
## products; the tap reads the GLOBAL series. OHC per scenario as in test 1 (it does not enter Greenland).
##
## OUTPUT per draw x scenario x arm, cumulative from REF_YEAR (2005, the SEJ's zero), mm SLE:
##   net    greenland_sea_level (= gis_fast + gis_slow)
##   fast   the surface-mass-balance channel (gis_fast)
##   slow   the dynamic channel, tap included (gis_slow)
##   tap    the tap's delivered loss (gis_tap_applied, inside slow)
## plus cum_7923_cm (Greenland Dec 1978 -> Dec 2023, cm; the summary screens it against IMBIE 2026), tap_fire_year
## (first year the tap delivers any loss; NaN if never) and min_dnet_post2005_mm (the smallest annual change after 2005;
## negative = the sheet gains mass in some year).
##
##   julia --project=julia_v2 julia/sej25_gis_reach.jl [--smoke] [--ens=L27,prior,tapwide] [--tap=off,shipped,design]
##                                                     [--out=outputs/sej25]
## All ensembles are drawn before any filter, so a filtered run uses the same draws as an unfiltered one.
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Dates, Random, Distributions, Logging
include(joinpath(@__DIR__, "ladrillo_projection.jl"))
include(joinpath(@__DIR__, "sej25_common.jl"))     # scenario paths, REF_YEAR (2005)

const SCRIPT  = "sej25_gis_reach.jl"
const SMOKE   = "--smoke" in ARGS
argval(k, d) = (i = findfirst(a -> startswith(a, "--$k="), ARGS); i === nothing ? d : ARGS[i][length(k)+4:end])
const OUTDIR  = argval("out", joinpath(LADRILLO_REPO, "outputs/sej25"))
const ENS_SEL = split(argval("ens", "L27,prior,tapwide"), ",")
const TAP_SEL = split(argval("tap", "off,shipped,design"), ",")
const SEED    = 20261130                     # RNG for the prior and tapwide ensembles (recorded in the output)
const NTHIN   = SMOKE ? 20 : 2000
const N_PRIOR = SMOKE ? 20 : 10_000
const N_TAP   = SMOKE ? 20 : 10_000
const POST_PATH  = LADRILLO_POSTERIOR_CSV     # L27
const PRIORS_CSV = joinpath(LADRILLO_REPO, "outputs/ladrillo_priors_L27.csv")
const GIS_PRIOR_NAMES = ["gis_c1", "gis_c0", "gis_f", "gis_alpha_f", "gis_beta_f", "gis_slow_ell", "gis_slow_w",
                         "gis_amp", "gis_s_high"]
const FLAT_SIGMA = 1000.0                    # the priors CSV writes sigma = 1000 for a bounds-only (flat) prior
const MAX_REJECT = 100_000
const TAP_ONSET  = (1.5, 5.0)                # K global; 2025 warming on the SEJ paths is ~1.3 K
const TAP_V      = (0.25, LADRILLO_GIS_V0_M) # m SLE, up to the whole sheet (7.42 m)
const TAP_TAU    = (100.0, 5000.0)           # yr, log-uniform (shipped 800; Greve's commitment implies ~2700-3060 at whole-sheet V)
const TAP_FORM   = (stages = GIS_TAP_CELL.stages, wholesheet = GIS_TAP_CELL.wholesheet, ramp_w = GIS_TAP_CELL.ramp_w_K)
const G = :greenland_icesheet
## update_gis3_tap! logs an Info line whenever a scenario never reaches the onset (expected here, 10k times): keep Warn+.
quiet(f) = with_logger(f, ConsoleLogger(stderr, Logging.Warn))

## ---------------- ensembles ----------------
post = ladrillo_posterior(path=POST_PATH, cols=:all, nthin=NTHIN)
ladrillo_attach_propagated!(post)
const VARIANT = ladrillo_posterior_variant(POST_PATH)
VARIANT in (:basins, :basins2) || error("$SCRIPT: the tap needs a basin variant, posterior is :$VARIANT")
pri = CSV.read(PRIORS_CSV, DataFrame)
prow(nm) = (i = findfirst(==(nm), pri.name); i === nothing && error("no prior row $nm"); pri[i, :])
prior_dist(p) = p.sigma >= FLAT_SIGMA ? Uniform(p.lo, p.hi) : truncated(Normal(p.mu, p.sigma), p.lo, p.hi)
const PDIST = Dict(nm => prior_dist(prow(nm)) for nm in GIS_PRIOR_NAMES)

"""Greenland block from the coded priors, wedge by rejection; native slow pair derived as ladrillo_native_greenland! does."""
function draw_gis!(rng, row)
    for k in 1:MAX_REJECT
        x = Dict(nm => rand(rng, PDIST[nm]) for nm in GIS_PRIOR_NAMES)
        r_s = exp(x["gis_slow_ell"]); w_s = x["gis_slow_w"]
        a_s, b_s = w_s * r_s / LADRILLO_GIS_TBAR, (1 - w_s) * r_s
        (a_s <= x["gis_alpha_f"] && b_s <= x["gis_beta_f"]) || continue
        merge!(row, x); row["gis_alpha_s"] = a_s; row["gis_beta_s"] = b_s; row["_reject"] = k - 1
        return row
    end
    error("draw_gis!: wedge rejected $MAX_REJECT draws")
end
function draw_tap!(rng, row)
    row["tap_onset"] = rand(rng, Uniform(TAP_ONSET...))
    row["tap_v"]     = rand(rng, Uniform(TAP_V...))
    row["tap_tau"]   = exp(rand(rng, Uniform(log.(TAP_TAU)...)))
    row
end
base = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
rng = Xoshiro(SEED)
ens = Dict{String,Any}()
ens["L27"]     = [copy(b) for b in base]
ens["prior"]   = [draw_gis!(rng, copy(base[mod1(i, length(base))])) for i in 1:N_PRIOR]
ens["tapwide"] = [draw_tap!(rng, copy(base[mod1(i, length(base))])) for i in 1:N_TAP]
const N_REJ = sum(r["_reject"] for r in ens["prior"])
@printf("%s | seed %d | L27 %d, prior %d (wedge rejections %d), tapwide %d draws | variant %s | ens %s | tap %s%s\n",
        SCRIPT, SEED, length(ens["L27"]), N_PRIOR, N_REJ, N_TAP, VARIANT, join(ENS_SEL, ","), join(TAP_SEL, ","),
        SMOKE ? "  ** SMOKE **" : "")
@printf("GMST frame: FaIR file 1850-1900 mean (added back to the SEJ anchors) = %.4f K\n", goff)

## ---------------- runs ----------------
f64v(v) = [ismissing(e) ? NaN : Float64(e) for e in v]
function gis_channels(bf)
    m = bf.m
    net = 1000.0 .* f64v(m[G, :greenland_sea_level]); fast = 1000.0 .* f64v(m[G, :gis_fast])
    slow = 1000.0 .* f64v(m[G, :gis_slow]);            tap = 1000.0 .* f64v(m[G, :gis_tap_applied])
    i0 = yi(REF_YEAR)
    out = Dict{String,Float64}()
    for y in YEARS_OUT
        out["net_$y"]  = net[yi(y)] - net[i0];   out["fast_$y"] = fast[yi(y)] - fast[i0]
        out["slow_$y"] = slow[yi(y)] - slow[i0]; out["tap_$y"]  = tap[yi(y)] - tap[i0]
        out["iso_$y"]  = out["net_$y"] - out["fast_$y"] - out["slow_$y"]          # identity check, should be ~0
    end
    out["cum_7923_cm"] = (net[yi(2023)] - net[yi(1978)]) / 10.0
    out["min_dnet_post2005_mm"] = minimum(diff(net[i0:end]))
    j = findfirst(>(0.0), tap)
    out["tap_fire_year"] = j === nothing ? NaN : Float64(years[j])
    out
end
const OUTCOLS = vcat([["net_$y", "fast_$y", "slow_$y", "tap_$y", "iso_$y"] for y in YEARS_OUT]...,
                     ["cum_7923_cm", "min_dnet_post2005_mm", "tap_fire_year"])
const PARCOLS = ["gis_c1", "gis_c0", "gis_f", "gis_alpha_f", "gis_beta_f", "gis_alpha_s", "gis_beta_s", "gis_amp", "gis_s_high"]
arms = [(e, t, s) for (e, ts) in (("L27", ("off", "shipped")), ("prior", ("off", "shipped")), ("tapwide", ("design",)))
        for t in ts for s in SCEN if e in ENS_SEL && t in TAP_SEL]
isempty(arms) && error("$SCRIPT: --ens=$(join(ENS_SEL, ",")) --tap=$(join(TAP_SEL, ",")) selects no arm")
rows = DataFrame()
t0 = time()
for (e, t, s) in arms
    bf = ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=gmst_path(s), ohc=ohc_of(OHC_TAG[s]), gis_variant=VARIANT)
    t == "shipped" && quiet(() -> ladrillo_set_tap!(bf))
    nfail = 0
    for (k, r) in enumerate(ens[e])
        if t == "design"
            quiet(() -> ladrillo_set_tap!(bf; v=r["tap_v"], onset=r["tap_onset"], tau=r["tap_tau"],
                              ramp_w=TAP_FORM.ramp_w, stages=TAP_FORM.stages, wholesheet=TAP_FORM.wholesheet))
        end
        rec = Dict{String,Any}("ensemble" => e, "tap_arm" => t, "gsat_2100_C" => s, "draw" => k)
        ok = try
            ladrillo_run_draw!(bf, r); merge!(rec, gis_channels(bf)); true
        catch err
            err isa InterruptException && rethrow()
            false
        end
        ok || (nfail += 1; for c in OUTCOLS; rec[c] = NaN; end)
        rec["failed"] = !ok
        for c in PARCOLS; rec[c] = Float64(r[c]); end
        tp = t == "design" ? (r["tap_onset"], r["tap_v"], r["tap_tau"]) :
             t == "shipped" ? (GIS_TAP_CELL.onset_K, GIS_TAP_CELL.V_m, GIS_TAP_CELL.tau_yr) : (NaN, 0.0, NaN)
        rec["tap_onset"], rec["tap_v"], rec["tap_tau"] = tp
        push!(rows, rec; cols=:union)
    end
    sub = rows[(rows.ensemble .== e) .& (rows.tap_arm .== t) .& (rows.gsat_2100_C .== s) .& .!rows.failed, :]
    @printf("[%5.0fs] %-7s %-7s %.1f C | failed %d | net 2100 p05/p50/p95 %6.1f %6.1f %6.1f | 2300 %7.1f %7.1f %7.1f mm | max |iso| %.1e\n",
            time() - t0, e, t, s, nfail, quantile(sub.net_2100, [.05, .5, .95])..., quantile(sub.net_2300, [.05, .5, .95])...,
            maximum(abs.(vcat(sub.iso_2100, sub.iso_2200, sub.iso_2300))))
    flush(stdout)
end

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
rows.provenance .= "$SCRIPT @ $commit | seed $SEED (Xoshiro; prior then tapwide, drawn in that order after L27, before any filter) | " *
    "L27 = $(basename(POST_PATH)) thinned to $NTHIN, variant $VARIANT | prior = $(basename(PRIORS_CSV)) rows $(GIS_PRIOR_NAMES) " *
    "(truncated normal; sigma >= $FLAT_SIGMA = flat), --gis-ordered wedge by rejection ($N_REJ rejections), alpha_s = w exp(ell)/$(round(LADRILLO_GIS_TBAR, digits=4)), " *
    "beta_s = (1-w) exp(ell) | tap shipped = $(GIS_TAP_CELL) | tapwide = L27 rows with tap onset U$(TAP_ONSET) K global, V U$(round.(TAP_V, digits=3)) m, " *
    "tau logU$(TAP_TAU) yr, form $(TAP_FORM) | GMST $HIST_TAG FaIR mean to $HIST_END then linear through SEJ anchors " *
    "$(sort(collect(SEJ_ANCHORS))) (1850-1900 frame, file offset $(round(goff, digits=4)) K), flat after 2100 | OHC per scenario " *
    "$(sort(collect(OHC_TAG))) | LWS $(LWS_MODE) | mm SLE rel $REF_YEAR; cum_7923_cm = Dec 1978 -> Dec 2023 in cm | julia $(VERSION)"
mkpath(OUTDIR)
tag = (ENS_SEL == ["L27", "prior", "tapwide"] && TAP_SEL == ["off", "shipped", "design"]) ? "" :
      "_" * join(ENS_SEL, "-") * "_" * join(TAP_SEL, "-")
path = joinpath(OUTDIR, SMOKE ? "sej25_gis_reach_draws$(tag)_smoke.csv" : "sej25_gis_reach_draws$(tag).csv")
isfile(path) && error("refusing to overwrite $path")
CSV.write(path, rows)
@printf("wrote %s (%d rows) in %.0fs\n", path, nrow(rows), time() - t0)
