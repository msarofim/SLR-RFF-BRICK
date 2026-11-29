## ============================================================================
## sej25_common.jl — shared pieces of the SEJ 2025 tests (include AFTER ladrillo_projection.jl)
##
## The SEJ's scenario paths, its reference year, and the per-run extraction of DAIS's channels.
## Source of the conventions: the elicitation instrument (data/sej2025/instrument/, p. 7):
##   "cumulative mm contribution to GMSL rise, relative to the 1995-2014 baseline level employed by AR6,
##    which we treat as equal to zero in the mid-point year 2005"; GSAT 0.7 C by 2000, 1.2 C by 2020,
##    then 1.7 / 2.0 / 2.5 C by 2050 and 2.0 / 3.5 / 5.0 C by 2100, stabilised (1850-1900 baseline);
##   accumulation, runoff and discharge are GROSS cumulative fluxes from 2005 (baseline rates on pp. 8, 13, 18).
## ============================================================================
const Y0, Y1 = 1850, 2300
const HIST_TAG, HIST_END = "ssp245", 2020
const SCEN = [2.0, 3.5, 5.0]                                   # GSAT in 2100 (C), flat after
const SEJ_ANCHORS = Dict(2.0 => [(2050, 1.7), (2100, 2.0)],
                         3.5 => [(2050, 2.0), (2100, 3.5)],
                         5.0 => [(2050, 2.5), (2100, 5.0)])
const OHC_TAG  = Dict(2.0 => "ssp126", 3.5 => "ssp245", 5.0 => "ssp585")
const REF_YEAR = 2005                                          # the SEJ's zero (instrument p. 7)
const YEARS_OUT = [2100, 2200, 2300]
const V_SLE = 57.0                                             # m SLE of the 1850 volume, as in the component
const FIRE_RECORD_END = 2025                                   # products drop draws whose fast dynamics fires by here

years = collect(Y0:Y1); yi(y) = findfirst(==(y), years)

gfile = _yearmap(joinpath(LADRILLO_OBS, "fair_mean_gmst_$(HIST_TAG).csv"), "gmst_C")
graw  = [gfile[y] for y in years]
goff  = mean(graw[yi(1850):yi(1900)])           # the file's own 1850-1900 mean (frame of the SEJ anchors)
"""GMST for SEJ scenario `s`: FaIR mean to HIST_END, then linear through the SEJ anchors, flat after 2100."""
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
f64(v) = [ismissing(e) ? NaN : Float64(e) for e in v]

"""
AIS net and channels of the last run, cumulative from REF_YEAR, mm SLE in the model's own conversion
(57 m <-> the draw's 1850 volume) so the channels sum to the net; plus the 1979-2023 cumulative (cm)
and the first year fast dynamics fires (NaN if never).
"""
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
    j = findfirst(k -> k >= 2 && fd[k] != 0.0, eachindex(fd))
    out["fire_year"] = j === nothing ? NaN : Float64(years[j])
    out
end
