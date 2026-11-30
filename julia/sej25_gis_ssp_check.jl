## ============================================================================
## sej25_gis_ssp_check.jl — check test G1's Greenland numbers against the model's SSP projections
##
## Marcus 2026-11-30: "I am surprised by how much lower our median is than the SEJ median, given that our median
## was designed to match the literature. Can you double check that work."
##
## Runs the SAME L27 draws (thinned to 2000, as test G1) through the SAME code path as `sej25_gis_reach.jl`
## (ladrillo_setup with a GMST vector, ladrillo_run_draw!, greenland_sea_level), on two kinds of path:
##   * the SEJ 2 / 3.5 / 5 C paths (regression: must reproduce test G1's L27 rows exactly), and
##   * the FaIR 2.2.4 (calib 1.6.0) mean ssp126 / ssp245 / ssp585 GMST and OHC files (the projection's fixed arm),
## each with the volume tap off and shipped. Reports net Greenland on three bases (rel 2005 = the SEJ's zero;
## rel the 1995-2014 mean = AR6 and the benchmark; rel 2015 = ISMIP6 / PROTECT), plus each path's GMST, so the
## SEJ paths can be placed among the SSPs. Summary only (medians and 5/95); no draws file.
##
## Usage: julia --project=julia_v2 julia/sej25_gis_ssp_check.jl [--out=DIR]
## ============================================================================
using CSV, DataFrames, Mimi, MimiBRICK, Statistics, Printf, Logging
include(joinpath(@__DIR__, "ladrillo_projection.jl"))
include(joinpath(@__DIR__, "sej25_common.jl"))

const SCRIPT = "sej25_gis_ssp_check.jl"
argval(k, d) = (i = findfirst(a -> startswith(a, "--$k="), ARGS); i === nothing ? d : ARGS[i][length(k)+4:end])
const OUTDIR = argval("out", joinpath(LADRILLO_REPO, "outputs/sej25"))
const NTHIN  = 2000                                  # as test G1
const POST_PATH = LADRILLO_POSTERIOR_CSV             # L27
const SSPS = ["ssp126", "ssp245", "ssp585"]
const BASES = [("rel2005", (2005, 2005)), ("rel1995_2014", (1995, 2014)), ("rel2015", (2015, 2015))]
const G = :greenland_icesheet
quiet(f) = with_logger(f, ConsoleLogger(stderr, Logging.Warn))

post = ladrillo_posterior(path=POST_PATH, cols=:all, nthin=NTHIN)
ladrillo_attach_propagated!(post)
const VARIANT = ladrillo_posterior_variant(POST_PATH)
rows_in = [Dict{String,Any}(string(c) => post[i, c] for c in names(post)) for i in 1:nrow(post)]
gfile_of(tag) = (g = _yearmap(joinpath(LADRILLO_OBS, "fair_mean_gmst_$(tag).csv"), "gmst_C"); [g[y] for y in years])

paths = vcat([("SEJ $(s) C", gmst_path(s), ohc_of(OHC_TAG[s])) for s in SCEN],
             [("FaIR mean $(t)", gfile_of(t), ohc_of(t)) for t in SSPS])
out = DataFrame()
t0 = time()
for (lab, g, o) in paths, tap in ("off", "shipped")
    bf = ladrillo_setup(ssp="ssp245", y0=Y0, y1=Y1, gmst=g, ohc=o, gis_variant=VARIANT)
    tap == "shipped" && quiet(() -> ladrillo_set_tap!(bf))
    net = Matrix{Float64}(undef, length(rows_in), length(years))
    for (k, r) in enumerate(rows_in)
        ladrillo_run_draw!(bf, r)
        net[k, :] = 1000.0 .* [ismissing(e) ? NaN : Float64(e) for e in bf.m[G, :greenland_sea_level]]
    end
    any(isnan, net) && error("$lab: NaN in greenland_sea_level")
    gpi = g .- goff                                   # GMST rel 1850-1900 (the file's own mean, as test G1)
    rec = Dict{String,Any}("path" => lab, "tap" => tap, "n" => size(net, 1),
                           "gmst_2050" => gpi[yi(2050)], "gmst_2100" => gpi[yi(2100)],
                           "gmst_2200" => gpi[yi(2200)], "gmst_2300" => gpi[yi(2300)],
                           "gmst_mean_2005_2100" => mean(gpi[yi(2005):yi(2100)]),
                           "gmst_mean_2100_2300" => mean(gpi[yi(2100):yi(2300)]))
    for (bn, (a, b)) in BASES
        ref = vec(mean(net[:, yi(a):yi(b)], dims=2))
        for y in YEARS_OUT
            v = net[:, yi(y)] .- ref
            rec["p05_$(bn)_$y"], rec["p50_$(bn)_$y"], rec["p95_$(bn)_$y"] = quantile(v, [0.05, 0.5, 0.95])
        end
    end
    push!(out, rec; cols=:union)
    @printf("[%4.0fs] %-16s tap %-7s | GMST 2100 %.2f 2300 %.2f | GIS rel2005 p50 %6.1f %6.1f %6.1f mm | rel1995-2014 2100 %5.2f cm | rel2015 2100 %5.2f cm\n",
            time() - t0, lab, tap, rec["gmst_2100"], rec["gmst_2300"], rec["p50_rel2005_2100"], rec["p50_rel2005_2200"],
            rec["p50_rel2005_2300"], rec["p50_rel1995_2014_2100"] / 10, rec["p50_rel2015_2100"] / 10)
    flush(stdout)
end

commit = try readchomp(`git -C $LADRILLO_REPO rev-parse --short HEAD`) catch; "unknown" end
out.provenance .= "$SCRIPT @ $commit | L27 = $(basename(POST_PATH)) thinned to $NTHIN (as test G1), variant $VARIANT | " *
    "Greenland net (greenland_sea_level) mm SLE on three bases | SEJ paths = $HIST_TAG FaIR mean to $HIST_END then linear through " *
    "$(sort(collect(SEJ_ANCHORS))), flat after 2100; FaIR mean = fair_mean_{gmst,ohc}_<ssp>.csv (FaIR 2.2.4, calib 1.6.0) | " *
    "tap shipped = $(GIS_TAP_CELL) | GMST rel 1850-1900 (file offset $(round(goff, digits=4)) K) | LWS $(LWS_MODE) | julia $(VERSION)"
mkpath(OUTDIR)
path = joinpath(OUTDIR, "sej25_gis_ssp_check.csv")
isfile(path) && error("refusing to overwrite $path")
CSV.write(path, select(out, "path", "tap", "n", r"^gmst", r"^p\d\d_", "provenance"))
@printf("wrote %s (%d rows) in %.0fs\n", path, nrow(out), time() - t0)
