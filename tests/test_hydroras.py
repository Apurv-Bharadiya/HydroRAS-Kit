from pathlib import Path
from hydroras import (
    HECRASReader,
    classify_flood_hazard,
    fit_rating_curve,
    generate_sample_hecras_hdf,
    summarize_2d_hydraulics,
)


def test_end_to_end_hecras_hdf_pipeline(tmp_path: Path):
    hdf_file = generate_sample_hecras_hdf(tmp_path / "test_urban.p01.hdf")
    assert hdf_file.exists()

    with HECRASReader(hdf_file) as reader:
        meta = reader.inspect()
        assert meta["n_timesteps"] == 49
        assert meta["n_cells"] == 400
        assert "Urban_Floodplain" in meta["areas_2d"]

        res = reader.get_2d_results()
        summary = summarize_2d_hydraulics(res.depth_m, res.velocity_ms, res.wse_m, res.time_hr)
        assert summary.peak_depth_m > 1.0
        assert 0.0 < summary.peak_inundation_pct <= 100.0

        hazard = classify_flood_hazard(res.depth_m, res.velocity_ms)
        total_pct = (
            hazard.dry_pct
            + hazard.h1_low_pct
            + hazard.h2_moderate_pct
            + hazard.h3_significant_pct
            + hazard.h4_extreme_pct
        )
        assert abs(total_pct - 100.0) < 0.1

        bc_df = reader.get_stage_discharge()
        fit = fit_rating_curve(bc_df["stage_m"].to_numpy(), bc_df["discharge_m3s"].to_numpy())
        assert fit.r2 > 0.98
        assert fit.nse > 0.98
        assert 1.3 < fit.b < 2.0