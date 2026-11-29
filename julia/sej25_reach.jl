## ============================================================================
## sej25_reach.jl — TEST 1: CAN DAIS REACH THE SEJ 2025 ANTARCTIC DISTRIBUTIONS?
##
## The SEJ 2025 (Kopp et al., Zenodo 10.5281/zenodo.23543612; data/sej2025/README.md) gives
## Antarctic contributions at 2100 / 2200 / 2300 under three GSAT paths that reach 2.0 / 3.5 /
## 5.0 C in 2100 and stay flat. Before any inversion, this asks which of those values DAIS can
## produce at all, and with which parameters. No sampler, no likelihood.
##
## ENSEMBLES (the AIS columns differ; every other column is a paired L27 row):
##   L27    the paper's posterior, rows thinned to NTHIN, paleo lambda/T_crit attached as in products
##   prior  AIS parameters drawn from the priors AS CODED in the L27 calibration
##          (outputs/ladrillo_priors_L27.csv: truncated normals; the geometry block as the joint
##          standardised MvNormal of outputs/paleo_geo_prior_ton.csv with hard bounds), lambda/T_crit
##          as joint rows of outputs/paleo_fastdyn_draws.csv
##   wide   as prior, but lambda log-uniform on LAM_WIDE, T_crit uniform on TCRIT_WIDE and kappa
##          (snowfall sensitivity, at FIXED present-day precipitation) uniform on KAPPA_WIDE, independently. A DESIGN for reachability,
##          not a prior: slice it afterwards (inside / outside the paleo range, etc.).
##
## CLIMATE: FaIR mean GMST (HIST_TAG) through HIST_END, then linear through the SEJ anchors, flat
## after 2100. OHC (thermal expansion feeds DAIS through sea level) is a FaIR mean file per scenario
## (OHC_TAG); the L27 ensemble is also run with the OHC swapped (OHC_SENS) to price that choice.
##
## OUTPUT per draw x scenario: AIS net and its channels, cumulative from REF_YEAR, mm SLE in the
## model's own conversion (57 m <-> the draw's 1850 volume) so the channels sum to the net:
##   acc    gross accumulation  = -SLE(sum precipitation * pi * R^2)
##   runoff = +SLE(sum (gross accumulation - beta_total))
##   dis    grounding-line flux = -SLE(sum ice_flux)
##   fast   fast dynamics       = -SLE(sum disintegration_rate)
##   iso    the sea-level (ISO) term, not stored by the component: net - (acc + runoff + dis + fast)
## plus cum_7923_cm (AIS 1979-2023, cm; IMBIE 1.328 +- 0.14) as a crude record screen for the summary.
##
##   julia --project=julia_v2 julia/sej25_reach.jl [--smoke] [--out=outputs/sej25]
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Dates, Random, Distributions, LinearAlgebra
include(joinpath(@__DIR__, "ladrillo_projection.jl"))

const SCRIPT  = "sej25_reach.jl"
const SMOKE   = "--smoke" in ARGS
const OUTDIR  = (i = findfirst(a -> startswith(a, "--out="), ARGS); i === nothing ? joinpath(LADRILLO_REPO, "outputs/sej25") : ARGS[i][7:end])
const SEED    = 20261129                     # RNG for the prior and wide ensembles (recorded in the output)
const NTHIN   = SMOKE ? 20 : 2000
const N_PRIOR = SMOKE ? 20 : 10_000
const N_WIDE  = SMOKE ? 20 : 10_000
const POST_PATH = LADRILLO_POSTERIOR_CSV     # L27
const PRIORS_CSV = joinpath(LADRILLO_REPO, "outputs/ladrillo_priors_L27.csv")
const GEO_FILE   = joinpath(LADRILLO_REPO, "outputs/paleo_geo_prior_ton.csv")
const Y0, Y1 = 1850, 2300
const HIST_TAG, HIST_END = "ssp245", 2020
const SCEN = [2.0, 3.5, 5.0]                                   # GSAT in 2100 (C), flat after
const SEJ_ANCHORS = Dict(2.0 => [(2050, 1.7), (2100, 2.0)],    # FACTS2 pick script reference paths
                         3.5 => [(2050, 2.0), (2100, 3.5)],
                         5.0 => [(2050, 2.5), (2100, 5.0)])
const OHC_TAG  = Dict(2.0 => "ssp126", 3.5 => "ssp245", 5.0 => "ssp585")
const OHC_SENS = [(2.0, "ssp245"), (5.0, "ssp245")]           # L27 only
const REF_YEAR = 2000
const YEARS_OUT = [2100, 2200, 2300]
const LAM_WIDE   = (1e-3, 0.2)      # m SLE / yr, log-uniform (paleo draws span 0.0022-0.029)
const TCRIT_WIDE = (-18.0, -12.0)   # C Antarctic (paleo draws span -16.9 to -14.0)
const KAPPA_WIDE = (0.0, 0.15)      # 1/K (prior N(0.0588, 0.0166) on [0.025, 0.085])
const TN_NAMES = ["ais_ocean_temperature₀", "antarctic_alpha", "antarctic_nu", "anto_alpha", "anto_beta",
                  "antarctic_kappa", "ais_gmst_amp"]
const GEO_NAMES = ["ais_mu", "ais_bedheight0", "ais_slope", "ais_iceflow0", "ais_precip0_LOG", "ais_runoff_Ton", "ais_c"]
const V_SLE = 57.0                  # m SLE of the 1850 volume, as in the component

years = collect(Y0:Y1); yi(y) = findfirst(==(y), years)

## ---------------- climate ----------------
gfile = _yearmap(joinpath(LADRILLO_OBS, "fair_mean_gmst_$(HIST_TAG).csv"), "gmst_C")
graw  = [gfile[y] for y in years]
goff  = mean(graw[yi(1850):yi(1900)])           # the file's own 1850-1900 mean (frame of the SEJ anchors)
function gmst_path(s)
    knots = vcat([(HIST_END, graw[yi(HIST_END)] - goff)], SEJ_ANCHORS[s])
    g = copy(graw)
    for (k, y) in enumerate(years)
        y <= HIST_END && continue
        if y >= knots[end][1]
            g[k] = knots[end][2] + goff
        else
            j = findlast(kn -> kn[1] <= y, knots)
            (ya, a), (yb, b) = knots[j], knots[j + 1]
            g[k] = a + (b - a) * (y - ya) / (yb - ya) + goff
        end
    end
    g
end
ohc_of(tag) = (o = _yearmap(joinpath(LADRILLO_OBS, "fair_mean_ohc_$(tag).csv"), "ohc_1e22J"); [o[y] for y in years])

## ---------------- ensembles ----------------
post = ladrillo_posterior(path=POST_PATH, cols=:all, nthin=NTHIN)
ladrillo_attach_propagated!(post)
const VARIANT = ladrillo_posterior_variant(POST_PATH)
pri = CSV.read(PRIORS_CSV, DataFrame)
prow(nm) = pri[findfirst(==(nm), pri.name), :]
gl = [split(strip(l), ',') for l in readlines(GEO_FILE) if !startswith(l, "#") && !isempty(strip(l))]
grow(tag) = [parse(Float64, x) for x in first(l for l in gl if l[1] == tag)[2:end]]
GMU, GSD, GLO, GHI = grow("mean"), grow("sd"), grow("lo"), grow("hi")
GC = Symmetric(permutedims(reduce(hcat, [[parse(Float64, x) for x in l[2:end]] for l in gl if l[1] == "corr"])))
@assert String.(first(l for l in gl if l[1] == "names")[2:end]) == GEO_NAMES
pfd = CSV.read(LADRILLO_PALEO_DRAWS, DataFrame)

function draw_ais!(rng, row; wide::Bool)
    for nm in TN_NAMES
        p = prow(nm)
        row[nm] = rand(rng, truncated(Normal(p.mu, p.sigma), p.lo, p.hi))
    end
    while true                                    # geometry: joint MvNormal, hard bounds on the vector
        x = GMU .+ GSD .* rand(rng, MvNormal(zeros(length(GEO_NAMES)), Matrix(GC)))
        if all(GLO .<= x .<= GHI)
            for (k, nm) in enumerate(GEO_NAMES)
                nm == "ais_precip0_LOG" || (row[nm] = x[k])
            end
            row["_logP0"] = x[findfirst(==("ais_precip0_LOG"), GEO_NAMES)]
            break
        end
    end
    # u = log P0 + kappa * TBAR_ANT is log precipitation at the historical mean Antarctic temperature (the
    # kernel derives log P0 = u - kappa * TBAR_ANT). It is fixed HERE, from the prior draw of (log P0, kappa).
    row["ais_precip_u"] = row["_logP0"] + row["antarctic_kappa"] * LADRILLO_TBAR_ANT
    if wide
        # KAPPA_AT_FIXED_LEVEL: widen kappa as a SENSITIVITY at fixed present-day precipitation (u held).
        # Re-deriving u from the new kappa (the first version, quarantined 20261129_sej25_wide_kappa_level) also
        # moved the precipitation LEVEL by up to exp(0.085 * 18) ~ 4.6x, because T_ant is absolute (~ -18 C).
        row["antarctic_kappa"] = rand(rng, Uniform(KAPPA_WIDE...))
        row["antarctic_lambda"] = exp(rand(rng, Uniform(log.(LAM_WIDE)...)))
        row["antarctic_temp_threshold"] = rand(rng, Uniform(TCRIT_WIDE...))
    else
        j = rand(rng, 1:nrow(pfd))
        row["antarctic_lambda"] = pfd.antarctic_lambda[j]
        row["antarctic_temp_threshold"] = pfd.antarctic_temp_threshold[j]
    end
    row
end
function make_ensemble(rng, n; wide)
    base = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
    [draw_ais!(rng, copy(base[mod1(i, length(base))]); wide=wide) for i in 1:n]
end
rng = Xoshiro(SEED)
ens = Dict{String,Any}()
ens["L27"]   = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
ens["prior"] = make_ensemble(rng, N_PRIOR; wide=false)
ens["wide"]  = make_ensemble(rng, N_WIDE;  wide=true)
@printf("%s | seed %d | L27 %d, prior %d, wide %d draws | variant %s%s\n", SCRIPT, SEED, length(ens["L27"]),
        N_PRIOR, N_WIDE, VARIANT, SMOKE ? "  ** SMOKE **" : "")

## ---------------- runs ----------------
f64(v) = [ismissing(e) ? NaN : Float64(e) for e in v]
function channels(bf)
    m = bf.m; A = :antarctic_icesheet
    V = f64(m[A, :ais_volume]); V0 = V[1]
    sle(x) = 1000.0 * V_SLE * x / V0                       # m^3 ice -> mm SLE
    P = f64(m[A, :precipitation]); R = f64(m[A, :ais_radius])
    gross = vcat(NaN, P[2:end] .* π .* R[1:end-1] .^ 2)
    bt = f64(m[A, :β_total]); fl = f64(m[A, :ice_flux]); fd = f64(m[A, :disintegration_rate])
    net = 1000.0 .* f64(m[A, :ais_sea_level])
    i0 = yi(REF_YEAR)
    out = Dict{String,Float64}()
    for y in YEARS_OUT
        ii = (i0 + 1):yi(y)
        acc = -sle(sum(gross[ii])); ro = sle(sum(gross[ii] .- bt[ii])); dis = -sle(sum(fl[ii])); fst = -sle(sum(fd[ii]))
        n_ = net[yi(y)] - net[i0]
        out["net_$y"] = n_; out["acc_$y"] = acc; out["runoff_$y"] = ro; out["dis_$y"] = dis; out["fast_$y"] = fst
        out["iso_$y"] = n_ - (acc + ro + dis + fst)
    end
    out["cum_7923_cm"] = (net[yi(2023)] - net[yi(1978)]) / 10.0
    out
end

const OUTCOLS = vcat(["net_$y" for y in YEARS_OUT], ["acc_$y" for y in YEARS_OUT], ["runoff_$y" for y in YEARS_OUT],
                     ["dis_$y" for y in YEARS_OUT], ["fast_$y" for y in YEARS_OUT], ["iso_$y" for y in YEARS_OUT], ["cum_7923_cm"])
const PARCOLS = ["antarctic_lambda", "antarctic_temp_threshold", "antarctic_kappa", "ais_gmst_amp", "ais_precip_u",
                 "ais_iceflow0", "antarctic_alpha", "anto_alpha", "anto_beta", "ais_runoff_Ton", "ais_c"]
rows = DataFrame()
arms = vcat([(e, s, OHC_TAG[s]) for e in ("L27", "prior", "wide") for s in SCEN],
            [("L27", s, t) for (s, t) in OHC_SENS])
t0 = time()
for (e, s, otag) in arms
    bf = ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=gmst_path(s), ohc=ohc_of(otag), gis_variant=VARIANT)
    nfail = 0
    for (k, r) in enumerate(ens[e])
        rec = Dict{String,Any}("ensemble" => e, "gsat_2100_C" => s, "ohc_tag" => otag, "draw" => k)
        ok = try
            ladrillo_run_draw!(bf, r); merge!(rec, channels(bf)); true
        catch err
            err isa InterruptException && rethrow()
            false
        end
        ok || (nfail += 1; for c in OUTCOLS; rec[c] = NaN; end)
        rec["failed"] = !ok
        for c in PARCOLS; rec[c] = Float64(r[c]); end
        rec["logP0"] = Float64(r["ais_precip_u"]) - Float64(r["antarctic_kappa"]) * LADRILLO_TBAR_ANT
        push!(rows, rec; cols=:union)
    end
    sub = rows[(rows.ensemble .== e) .& (rows.gsat_2100_C .== s) .& (rows.ohc_tag .== otag) .& .!rows.failed, :]
    @printf("[%5.0fs] %-5s %.1f C ohc %-7s | failed %d | net 2100 p05/p50/p95 %7.1f %7.1f %7.1f | 2300 %7.1f %7.1f %7.1f mm\n",
            time() - t0, e, s, otag, nfail, quantile(sub.net_2100, [.05, .5, .95])..., quantile(sub.net_2300, [.05, .5, .95])...)
    flush(stdout)
end

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
rows.provenance .= "$SCRIPT @ $commit | seed $SEED (Xoshiro; prior and wide ensembles, drawn in that order after L27) | " *
    "L27 = $(basename(POST_PATH)) thinned to $NTHIN, paleo lambda/T_crit attached ($LADRILLO_V11_PROV), gamma paleo median | " *
    "prior = $(basename(PRIORS_CSV)) truncated normals + $(basename(GEO_FILE)) joint MvNormal, lambda/T_crit joint rows of " *
    "$(basename(LADRILLO_PALEO_DRAWS)) | wide = prior with lambda logU$(LAM_WIDE), T_crit U$(TCRIT_WIDE), kappa U$(KAPPA_WIDE) at fixed u = log P0 + kappa TBAR_ANT (present-day precipitation) | " *
    "GMST $HIST_TAG FaIR mean to $HIST_END then linear through SEJ anchors $(sort(collect(SEJ_ANCHORS))) (1850-1900 frame), flat after 2100 | " *
    "OHC per scenario $(sort(collect(OHC_TAG))), sensitivity $(OHC_SENS) on L27 | stock DAIS, LWS $(LWS_MODE) | " *
    "mm SLE rel $REF_YEAR in the model's 57 m / V1850 conversion; cum_7923_cm in cm | julia $(VERSION)"
mkpath(OUTDIR)
path = joinpath(OUTDIR, SMOKE ? "sej25_reach_draws_smoke.csv" : "sej25_reach_draws.csv")
isfile(path) && error("refusing to overwrite $path")
CSV.write(path, rows)
@printf("wrote %s (%d rows) in %.0fs\n", path, nrow(rows), time() - t0)
