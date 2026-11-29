## ============================================================================
## sej25_resv_gate.jl — gates for julia/antarctic_icesheet_resv_component.jl (SEJ test 2b)
##
## [IDENT]  R0 = Inf, tau = 0: the resv component reproduces the STOCK DAIS run bit for bit
##          (AIS and total sea level, every year) for L27 rows with their paleo pair and with a
##          firing box pair, on the three SEJ paths and on ssp585.
## [MUT]    the same comparison must FAIL for R0 = 1e6 m and for tau = 20 yr on the firing pairs, so
##          [IDENT] can detect a change. R0 = 1e6 changes every post-onset step by ~1e-8. The lag can only
##          change the AIS series by moving the onset YEAR (the flux is binary), so its mutation must be big
##          enough to move it: tau = 1 yr (lag ~0.6 yr of warming) left 30 of 86 firing runs bit-identical
##          on the first run of this gate (2026-11-29), which is correct behaviour, not a defect.
## [RESV]   a pair that stays above threshold from onset: cumulative fast loss after n years equals
##          R0 (1 - (1 - lambda/R0)^n), the closed form, to rtol 1e-9; the mass floor never binds.
## [LAG]    on the flat part of the 5 C path (T_ant constant after 2101) the trigger temperature
##          equals Tp - (Tp - Tl_2101) exp(-n/tau), the closed form, to atol 1e-9 C; the first
##          firing year with the lag is the first year that closed form exceeds T_crit.
## [INERT]  a pair that does not fire by 2025 in stock leaves 1850-2025 unchanged in every arm.
##
##   julia --project=julia_v2 julia/sej25_resv_gate.jl
## Exits non-zero on any failure.
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Dates, Random, Distributions
include(joinpath(@__DIR__, "ladrillo_projection.jl"))
include(joinpath(@__DIR__, "sej25_common.jl"))
include(joinpath(@__DIR__, "antarctic_icesheet_resv_component.jl"))

const NROWS = 12
const FIRE_PAIR = (0.03, -16.8)          # lambda (m/yr), T_crit (C): fires mid-century on every SEJ path
const RTOL_RESV, ATOL_LAG = 1e-9, 1e-9
const MUT_TAU = 20.0                     # yr; see [MUT] above

"""Swap the AIS slot for the resv component: magdep extras off (n = 0, ramp 0), R0 = Inf, tau = 0."""
function resv_swap!(bf)
    replace!(bf.m, _AIS => antarctic_icesheet_resv)
    for (k, v) in ((:ais_fastdyn_exponent, 0.0), (:ais_fastdyn_ref_excess, 1.0), (:ais_fastdyn_gmax, Inf),
                   (:ais_ramp_slope, 0.0), (:ais_ramp_threshold, 0.0),
                   (:ais_fastdyn_reservoir, Inf), (:ais_fastdyn_lag, 0.0))
        update_param!(bf.m, _AIS, k, v)
    end
    bf
end
setarm!(bf, R0, tau) = (update_param!(bf.m, _AIS, :ais_fastdyn_reservoir, R0); update_param!(bf.m, _AIS, :ais_fastdyn_lag, tau))
series(bf) = (f64(bf.m[_AIS, :ais_sea_level]), f64(bf.m[:global_sea_level, :sea_level_rise]))
same(a, b) = all(isequal.(a, b))          # NaN-safe, bit-level for finite values

post = ladrillo_posterior(path=LADRILLO_POSTERIOR_CSV, cols=:all, nthin=NROWS)
ladrillo_attach_propagated!(post)
VARIANT = ladrillo_posterior_variant(LADRILLO_POSTERIOR_CSV)
rows = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
fails = String[]
fail!(msg) = (push!(fails, msg); println("  FAIL ", msg))

paths = [("SEJ $(s) C", gmst_path(s), ohc_of(OHC_TAG[s])) for s in SCEN]
push!(paths, ("ssp585 file", f64(_yearmap(joinpath(LADRILLO_OBS, "fair_mean_gmst_ssp585.csv"), "gmst_C") |> d -> [d[y] for y in years]),
              ohc_of("ssp585")))

nident, nmut_r, nmut_l, nfire = 0, 0, 0, 0
for (lab, g, o) in paths
    bs = ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=g, ohc=o, gis_variant=VARIANT)
    br = resv_swap!(ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=g, ohc=o, gis_variant=VARIANT))
    for r0 in rows, pair in (:paleo, :fire)
        r = copy(r0)
        if pair === :fire
            r["antarctic_lambda"], r["antarctic_temp_threshold"] = FIRE_PAIR
        end
        ladrillo_run_draw!(bs, r); a_s, t_s = series(bs)
        fired = any(!=(0.0), f64(bs.m[_AIS, :disintegration_rate])[2:end])
        ladrillo_apply_draw!(br, r)
        setarm!(br, Inf, 0.0); run(br.m); a_r, t_r = series(br)
        (same(a_s, a_r) && same(t_s, t_r)) ? (global nident += 1) : fail!("[IDENT] $lab $pair row differs from stock")
        if fired
            global nfire += 1
            setarm!(br, 1e6, 0.0); run(br.m); a_m, _ = series(br)
            same(a_s, a_m) ? fail!("[MUT] R0 = 1e6 left $lab $pair bit-identical: [IDENT] cannot see a reservoir") : (global nmut_r += 1)
            setarm!(br, Inf, MUT_TAU); run(br.m); a_m, _ = series(br)
            same(a_s, a_m) ? fail!("[MUT] tau = $MUT_TAU left $lab $pair bit-identical: [IDENT] cannot see a lag") : (global nmut_l += 1)
        end
    end
end
@printf("[IDENT] %d of %d row x pair x path runs bit-identical to stock (%d fired)\n", nident, 2 * NROWS * length(paths), nfire)
@printf("[MUT]   %d / %d fired runs moved by R0 = 1e6; %d / %d by tau = %g\n", nmut_r, nfire, nmut_l, nfire, MUT_TAU)
nfire >= length(paths) * NROWS || fail!("[MUT] the firing pair fired in only $nfire runs; the mutation test lacks power")

## [RESV] and [LAG] on the 5 C path, first row
s = 5.0
br = resv_swap!(ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=gmst_path(s), ohc=ohc_of(OHC_TAG[s]), gis_variant=VARIANT))
r = copy(rows[1]); lam, tc = FIRE_PAIR; r["antarctic_lambda"], r["antarctic_temp_threshold"] = lam, tc
ladrillo_apply_draw!(br, r)
for R0 in (0.5, 2.0, 8.0)
    setarm!(br, R0, 0.0); run(br.m)
    F = f64(br.m[_AIS, :fastdyn_cumulative]); trig = f64(br.m[_AIS, :fastdyn_trigger_temperature])
    j = findfirst(k -> k >= 2 && trig[k] > tc, eachindex(trig))
    all(trig[j:end] .> tc) || fail!("[RESV] the trigger dips below T_crit after onset; closed form does not apply")
    n = collect(1:(length(years) - j + 1))
    Fcf = R0 .* (1 .- (1 - lam / R0) .^ n)
    err = maximum(abs.(F[j:end] .- Fcf) ./ Fcf)
    flo = sum(f64(br.m[_AIS, :disintegration_floored])[2:end])
    @printf("[RESV]  R0 %4.1f m: onset %d, F(2300) %.4f m (closed form %.4f), max rel err %.2e, floor hits %d\n",
            R0, years[j], F[end], Fcf[end], err, flo)
    (err < RTOL_RESV && flo == 0 && F[j - 1] == 0.0) || fail!("[RESV] R0 $R0: rel err $err, floor hits $flo, F before onset $(F[j-1])")
end
iflat = yi(2101)                           # T_ant[t] uses GMST[t-1]; GMST is flat from 2100, so T_ant is flat from 2101
for tau in (10.0, 60.0, 250.0)
    setarm!(br, Inf, tau); run(br.m)
    T = f64(br.m[_AIS, :antartic_surface_temperature]); trig = f64(br.m[_AIS, :fastdyn_trigger_temperature])
    Tp = T[iflat]
    all(T[iflat:end] .== Tp) || fail!("[LAG] T_ant is not flat after 2101; closed form does not apply")
    n = collect(0:(length(years) - iflat))
    cf = Tp .- (Tp - trig[iflat]) .* exp.(-n ./ tau)
    err = maximum(abs.(trig[iflat:end] .- cf))
    fd = f64(br.m[_AIS, :disintegration_rate])
    jf = findfirst(k -> k >= 2 && fd[k] != 0.0, eachindex(fd)); jt = findfirst(k -> k >= 2 && trig[k] > tc, eachindex(trig))
    @printf("[LAG]   tau %5.1f yr: trigger 2101 %.3f, 2300 %.3f (T_ant %.3f), max |err| %.2e C, onset %s (trigger crosses %s)\n",
            tau, trig[iflat], trig[end], Tp, err, jf === nothing ? "never" : string(years[jf]), jt === nothing ? "never" : string(years[jt]))
    (err < ATOL_LAG && jf == jt) || fail!("[LAG] tau $tau: err $err, onset index $jf vs crossing $jt")
end

## [INERT] non-firing-by-2025 pairs: 1850-2025 identical across arms (paleo pairs of all rows, 5 C path)
i25 = yi(2025); ninert = 0
for r0 in rows
    ladrillo_apply_draw!(br, r0); setarm!(br, Inf, 0.0); run(br.m)
    fd = f64(br.m[_AIS, :disintegration_rate]); any(!=(0.0), fd[2:i25]) && continue
    a0 = f64(br.m[_AIS, :ais_sea_level])[1:i25]
    for (R0, tau) in ((0.5, 0.0), (Inf, 100.0), (0.5, 100.0))
        setarm!(br, R0, tau); run(br.m)
        same(a0, f64(br.m[_AIS, :ais_sea_level])[1:i25]) || fail!("[INERT] R0 $R0 tau $tau moved 1850-2025")
    end
    global ninert += 1
end
@printf("[INERT] %d rows not firing by 2025: 1850-2025 identical in all three non-control arms\n", ninert)
ninert >= NROWS ÷ 2 || fail!("[INERT] only $ninert rows tested")

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
println(isempty(fails) ? "ALL GATES PASS (sej25_resv_gate.jl @ $commit, $(basename(LADRILLO_POSTERIOR_CSV)) $NROWS rows)" :
                         "GATE FAILURES: $(length(fails))")
isempty(fails) || exit(1)
