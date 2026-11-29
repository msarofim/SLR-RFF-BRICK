## ============================================================================
## sej25_lamtc.jl — TEST 2a CANDIDATES: L27 rows x (lambda, T_crit) pairs on the SEJ's three GSAT paths
##
## Test 2a asks what distribution of the fast-dynamics pair (lambda, T_crit) the SEJ 2025 implies, given
## everything else L27's observational calibration fixed. lambda and T_crit are the parameters the
## observations do not constrain (L27 holds them at paleo values; products attach paleo draws). This
## script makes the candidate set; python/sej25_pi_lamtc.py does the probabilistic inversion.
##
## CANDIDATES: each of NTHIN L27 rows (thinned as in products) is paired with K pairs drawn from a box,
## lambda log-uniform on LAM_BOX and T_crit uniform on TCRIT_BOX (independently), plus cand 0 = the
## row's own paleo pair (attached as in products), kept as a reference and NOT used by the inversion.
## The box is the flat reference measure of the inversion. Every candidate is run on the three SEJ paths
## (sej25_common.jl). Records net AIS and the fast-dynamics channel at 2100/2200/2300 (mm SLE rel 2005)
## and the first firing year (the inversion drops candidates that fire by FIRE_RECORD_END, as products do).
##
##   julia --project=julia_v2 julia/sej25_lamtc.jl [--smoke] [--nthin=2000] [--k=10] [--out=outputs/sej25]
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Dates, Random, Distributions
include(joinpath(@__DIR__, "ladrillo_projection.jl"))
include(joinpath(@__DIR__, "sej25_common.jl"))

const SCRIPT  = "sej25_lamtc.jl"
const SMOKE   = "--smoke" in ARGS
const OUTDIR  = (i = findfirst(a -> startswith(a, "--out="), ARGS); i === nothing ? joinpath(LADRILLO_REPO, "outputs/sej25") : ARGS[i][7:end])
const SEED    = 20261130                     # RNG for the box candidates (recorded in the output)
_argint(k, d) = (i = findfirst(a -> startswith(a, "--$k="), ARGS); i === nothing ? d : parse(Int, split(ARGS[i], "=")[2]))
const NTHIN   = SMOKE ? 10 : _argint("nthin", 2000)
const K       = SMOKE ? 3 : _argint("k", 10)  # box candidates per L27 row
## Output name carries the design when it is not the default (2000 rows x 10), so a power run never overwrites it.
const DESIGN_SFX = (NTHIN, K) == (2000, 10) ? "" : "_n$(NTHIN)k$(K)"
const POST_PATH = LADRILLO_POSTERIOR_CSV     # L27
const LAM_BOX   = (1e-3, 0.2)                # m SLE / yr, log-uniform (paleo draws span 0.0022-0.029)
const TCRIT_BOX = (-18.0, -12.0)             # C Antarctic, uniform (paleo draws span -16.9 to -14.0)

post = ladrillo_posterior(path=POST_PATH, cols=:all, nthin=NTHIN)
ladrillo_attach_propagated!(post)
const VARIANT = ladrillo_posterior_variant(POST_PATH)
base = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
rng = Xoshiro(SEED)
cands = Tuple{Int,Int,Float64,Float64}[]
for i in eachindex(base)
    push!(cands, (i, 0, Float64(base[i]["antarctic_lambda"]), Float64(base[i]["antarctic_temp_threshold"])))
    for k in 1:K
        push!(cands, (i, k, exp(rand(rng, Uniform(log.(LAM_BOX)...))), rand(rng, Uniform(TCRIT_BOX...))))
    end
end
@printf("%s | seed %d | %d L27 rows x (%d box + 1 paleo) = %d candidates x %d scenarios%s\n", SCRIPT, SEED,
        length(base), K, length(cands), length(SCEN), SMOKE ? "  ** SMOKE **" : "")

const OUTCOLS = vcat(["net_$y" for y in YEARS_OUT], ["fast_$y" for y in YEARS_OUT], ["cum_7923_cm", "fire_year"])
rows = DataFrame()
t0 = time()
for s in SCEN
    bf = ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=gmst_path(s), ohc=ohc_of(OHC_TAG[s]), gis_variant=VARIANT)
    nfail = 0
    for (i, k, lam, tc) in cands
        r = copy(base[i]); r["antarctic_lambda"] = lam; r["antarctic_temp_threshold"] = tc
        amp = Float64(r["ais_gmst_amp"])
        rec = Dict{String,Any}("row" => i, "cand" => k, "gsat_2100_C" => s, "lambda" => lam, "t_crit" => tc,
                               "amp" => amp, "g_crit" => (tc - LADRILLO_AIS_TANT0) / amp)
        ok = try
            ladrillo_run_draw!(bf, r)
            ch = channels(bf); for c in OUTCOLS; rec[c] = ch[c]; end; true
        catch err
            err isa InterruptException && rethrow()
            false
        end
        ok || (nfail += 1; for c in OUTCOLS; rec[c] = NaN; end)
        rec["failed"] = !ok
        push!(rows, rec; cols=:union)
    end
    sub = rows[(rows.gsat_2100_C .== s) .& .!rows.failed, :]
    @printf("[%5.0fs] %.1f C | failed %d | net 2100 p05/p50/p95 %7.1f %7.1f %7.1f | 2300 %7.1f %7.1f %7.1f mm\n",
            time() - t0, s, nfail, quantile(sub.net_2100, [.05, .5, .95])..., quantile(sub.net_2300, [.05, .5, .95])...)
    flush(stdout)
end

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
rows.provenance .= "$SCRIPT @ $commit | seed $SEED (Xoshiro) | $(basename(POST_PATH)) thinned to $NTHIN rows, other " *
    "parameters as the row, gamma paleo median | cand 0 = paleo pair ($LADRILLO_V11_PROV); cand 1-$K lambda logU$(LAM_BOX), " *
    "T_crit U$(TCRIT_BOX) | g_crit = (T_crit - TANT0)/amp, TANT0 $(round(LADRILLO_AIS_TANT0, digits=4)) | " *
    "GMST $HIST_TAG FaIR mean to $HIST_END then SEJ anchors $(sort(collect(SEJ_ANCHORS))) (1850-1900), flat after 2100 | " *
    "OHC $(sort(collect(OHC_TAG))) | stock DAIS, LWS $(LWS_MODE) | mm SLE rel $REF_YEAR (model 57 m / V1850) | julia $(VERSION)"
mkpath(OUTDIR)
path = joinpath(OUTDIR, SMOKE ? "sej25_lamtc_cands_smoke.csv" : "sej25_lamtc_cands$(DESIGN_SFX).csv")
isfile(path) && error("refusing to overwrite $path")
CSV.write(path, rows)
@printf("wrote %s (%d rows) in %.0fs\n", path, nrow(rows), time() - t0)
