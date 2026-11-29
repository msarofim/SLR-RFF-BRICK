## ============================================================================
## sej25_resv.jl — TEST 2b CANDIDATES: can a finite reservoir and/or a lagged onset give DAIS the
##                 SEJ's 5 C timing? (L27 rows x (lambda, T_crit, R0, tau) on the SEJ's three GSAT paths)
##
## Test 2a (sej25_lamtc.jl) found that (lambda, T_crit) fitted on 2100 + 2300 predicts the SEJ's 2200
## distribution at 2 and 3.5 C but not at 5 C. At 5 C every DAIS draw reaches 50-51.5 % of its 2100-2300
## rise by 2200 (constant rate after onset); the SEJ's 5th / 25th percentiles reach ~36 % and its 75th /
## 95th ~58 %, and the missing weight is mostly between the 5th and 25th percentiles (0.044 vs 0.20).
## Two structural terms (julia/antarctic_icesheet_resv_component.jl) can change that timing:
##   R0   finite reservoir: rate lambda (1 - F/R0), so fast loss slows as R0 empties (concave paths);
##   tau  lagged onset: the trigger is a first-order lag of T_ant, so onset can come after 2100 on the
##        flat-after-2100 paths (convex paths).
##
## DESIGN (factorial on SHARED draws, so every arm difference is the term and nothing else):
##   each of NTHIN L27 rows gets K box candidates (lambda logU LAM_BOX, T_crit U TCRIT_BOX, R0 logU
##   R0_BOX, tau logU TAU_BOX, independent) plus cand 0 = the row's paleo pair (control arm only, a
##   reference the inversion does not use). Every box candidate runs in four ARMS:
##     control (R0 = Inf, tau = 0: stock DAIS, gate [IDENT]), resv (R0, 0), lag (Inf, tau), both (R0, tau)
##   on the three SEJ paths. All candidates are drawn up front from one seeded stream; --chunk=i/n runs
##   the i-th contiguous block of rows, so the result does not depend on the chunking.
## Inversion: python/sej25_pi_resv.py. Gates for the component: julia/sej25_resv_gate.jl.
##
##   julia --project=julia_v2 julia/sej25_resv.jl [--smoke] [--nthin=125] [--k=480] [--chunk=1/1] [--out=outputs/sej25]
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Dates, Random, Distributions
include(joinpath(@__DIR__, "ladrillo_projection.jl"))
include(joinpath(@__DIR__, "sej25_common.jl"))
include(joinpath(@__DIR__, "antarctic_icesheet_resv_component.jl"))

const SCRIPT  = "sej25_resv.jl"
const SMOKE   = "--smoke" in ARGS
_arg(k) = (i = findfirst(a -> startswith(a, "--$k="), ARGS); i === nothing ? nothing : split(ARGS[i], "=", limit=2)[2])
const OUTDIR  = something(_arg("out"), joinpath(LADRILLO_REPO, "outputs/sej25"))
const SEED    = 20261201                     # RNG for the box candidates (recorded in the output)
const NTHIN   = SMOKE ? 6 : parse(Int, something(_arg("nthin"), "125"))
const K       = SMOKE ? 4 : parse(Int, something(_arg("k"), "480"))
const CHUNK   = parse.(Int, split(something(_arg("chunk"), "1/1"), "/"))   # (i, n)
const POST_PATH = LADRILLO_POSTERIOR_CSV     # L27
const LAM_BOX   = (1e-3, 0.2)                # m SLE / yr, log-uniform (as test 2a; paleo draws span 0.0022-0.029)
const TCRIT_BOX = (-18.0, -12.0)             # C Antarctic, uniform (as test 2a)
const R0_BOX    = (0.3, 50.0)                # m SLE, log-uniform (the sheet is 57 m in the model's convention)
const TAU_BOX   = (3.0, 300.0)               # yr, log-uniform
const ARMS = [("control", false, false), ("resv", true, false), ("lag", false, true), ("both", true, true)]

post = ladrillo_posterior(path=POST_PATH, cols=:all, nthin=NTHIN)
ladrillo_attach_propagated!(post)
const VARIANT = ladrillo_posterior_variant(POST_PATH)
base = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
rng = Xoshiro(SEED)
lu(b) = exp(rand(rng, Uniform(log.(b)...)))
cands = NamedTuple{(:row, :cand, :lam, :tc, :R0, :tau),Tuple{Int,Int,Float64,Float64,Float64,Float64}}[]
for i in eachindex(base)
    push!(cands, (row=i, cand=0, lam=Float64(base[i]["antarctic_lambda"]), tc=Float64(base[i]["antarctic_temp_threshold"]), R0=Inf, tau=0.0))
    for k in 1:K
        lam = lu(LAM_BOX); tc = rand(rng, Uniform(TCRIT_BOX...)); R0 = lu(R0_BOX); tau = lu(TAU_BOX)
        push!(cands, (row=i, cand=k, lam=lam, tc=tc, R0=R0, tau=tau))
    end
end
## this chunk's rows: the CHUNK[1]-th of CHUNK[2] contiguous blocks
rlo = div((CHUNK[1] - 1) * length(base), CHUNK[2]) + 1; rhi = div(CHUNK[1] * length(base), CHUNK[2])
mine = filter(c -> rlo <= c.row <= rhi, cands)
@printf("%s | seed %d | %d L27 rows x (%d box + 1 paleo) | chunk %d/%d = rows %d-%d, %d candidates x 4 arms x %d scenarios%s\n",
        SCRIPT, SEED, length(base), K, CHUNK..., rlo, rhi, length(mine), length(SCEN), SMOKE ? "  ** SMOKE **" : "")

function resv_swap!(bf)
    replace!(bf.m, _AIS => antarctic_icesheet_resv)
    for (k, v) in ((:ais_fastdyn_exponent, 0.0), (:ais_fastdyn_ref_excess, 1.0), (:ais_fastdyn_gmax, Inf),
                   (:ais_ramp_slope, 0.0), (:ais_ramp_threshold, 0.0), (:ais_fastdyn_reservoir, Inf), (:ais_fastdyn_lag, 0.0))
        update_param!(bf.m, _AIS, k, v)
    end
    bf
end

const OUTCOLS = vcat(["net_$y" for y in YEARS_OUT], ["fast_$y" for y in YEARS_OUT], ["cum_7923_cm", "fire_year"])
rows = DataFrame()
t0 = time()
for s in SCEN
    bf = resv_swap!(ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=gmst_path(s), ohc=ohc_of(OHC_TAG[s]), gis_variant=VARIANT))
    nfail = 0
    for c in mine
        r = copy(base[c.row]); r["antarctic_lambda"] = c.lam; r["antarctic_temp_threshold"] = c.tc
        amp = Float64(r["ais_gmst_amp"])
        applied = try ladrillo_apply_draw!(bf, r); true catch err; err isa InterruptException && rethrow(); false end
        for (arm, useR, useT) in ARMS
            c.cand == 0 && arm != "control" && continue
            R0 = useR ? c.R0 : Inf; tau = useT ? c.tau : 0.0
            rec = Dict{String,Any}("row" => c.row, "cand" => c.cand, "arm" => arm, "gsat_2100_C" => s, "lambda" => c.lam,
                                   "t_crit" => c.tc, "R0" => c.R0, "tau" => c.tau, "amp" => amp,
                                   "g_crit" => (c.tc - LADRILLO_AIS_TANT0) / amp)
            ok = applied && try
                update_param!(bf.m, _AIS, :ais_fastdyn_reservoir, R0); update_param!(bf.m, _AIS, :ais_fastdyn_lag, tau)
                run(bf.m); ch = channels(bf); for col in OUTCOLS; rec[col] = ch[col]; end; true
            catch err
                err isa InterruptException && rethrow()
                false
            end
            ok || (nfail += 1; for col in OUTCOLS; rec[col] = NaN; end)
            rec["failed"] = !ok
            push!(rows, rec; cols=:union)
        end
    end
    sub = rows[(rows.gsat_2100_C .== s) .& .!rows.failed .& (rows.cand .> 0), :]
    for (arm, _, _) in ARMS
        a = sub[sub.arm .== arm, :]
        @printf("[%5.0fs] %.1f C %-7s | net 2100 p05/p50/p95 %7.1f %7.1f %7.1f | 2200 %7.1f %7.1f %7.1f | 2300 %7.1f %7.1f %7.1f mm\n",
                time() - t0, s, arm, quantile(a.net_2100, [.05, .5, .95])..., quantile(a.net_2200, [.05, .5, .95])...,
                quantile(a.net_2300, [.05, .5, .95])...)
    end
    @printf("          failed runs %d\n", nfail); flush(stdout)
end

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
rows.provenance .= "$SCRIPT @ $commit | seed $SEED (Xoshiro, all candidates drawn before chunking) | chunk $(CHUNK[1])/$(CHUNK[2]) " *
    "rows $rlo-$rhi | $(basename(POST_PATH)) thinned to $NTHIN rows, other parameters as the row, gamma paleo median | " *
    "cand 0 = paleo pair ($LADRILLO_V11_PROV), control arm only; cand 1-$K lambda logU$(LAM_BOX), T_crit U$(TCRIT_BOX), " *
    "R0 logU$(R0_BOX) m, tau logU$(TAU_BOX) yr | arms control (R0 Inf, tau 0) / resv / lag / both on shared draws | " *
    "antarctic_icesheet_resv component | g_crit = (T_crit - TANT0)/amp, TANT0 $(round(LADRILLO_AIS_TANT0, digits=4)) | " *
    "GMST $HIST_TAG FaIR mean to $HIST_END then SEJ anchors $(sort(collect(SEJ_ANCHORS))) (1850-1900), flat after 2100 | " *
    "OHC $(sort(collect(OHC_TAG))) | LWS $(LWS_MODE) | mm SLE rel $REF_YEAR (model 57 m / V1850) | julia $(VERSION)"
mkpath(OUTDIR)
sfx = SMOKE ? "_smoke" : "_n$(NTHIN)k$(K)" * (CHUNK[2] == 1 ? "" : "_c$(CHUNK[1])of$(CHUNK[2])")
path = joinpath(OUTDIR, "sej25_resv_cands$(sfx).csv")
isfile(path) && error("refusing to overwrite $path")
CSV.write(path, rows)
@printf("wrote %s (%d rows) in %.0fs\n", path, nrow(rows), time() - t0)
