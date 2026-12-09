"""Generate a realistic USACE HEC-RAS 2D plan HDF5 file (.p01.hdf) for testing and demos."""

from pathlib import Path
import h5py
import numpy as np


def generate_sample_hecras_hdf(
    output_path: str | Path = "data/sample_urban_flood.p01.hdf",
    n_cells: int = 400,
    n_steps: int = 49,
    seed: int = 42,
) -> Path:
    """Create a synthetic HEC-RAS 2D unsteady HDF5 file following standard USACE hierarchy."""
    rng = np.random.default_rng(seed)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    # 24-hour storm simulation at 0.5 hr intervals (HEC-RAS stores time in days)
    time_hr = np.linspace(0.0, 24.0, n_steps)
    time_days = time_hr / 24.0

    # Flood wave hydrograph shape (skewed gamma-like urban flood wave peaking near t = 8 hr)
    wave = np.exp(-0.5 * ((time_hr - 8.0) / 3.4) ** 2)
    wave = np.where(time_hr >= 8.0, np.exp(-0.5 * ((time_hr - 8.0) / 5.2) ** 2), wave)

    # Synthetic 2D mesh cell minimum elevations (m): river channel (41 m) to urban terraces (46 m)
    bed_elev = np.sort(rng.uniform(41.0, 46.2, size=n_cells)).astype(np.float32)

    # Water Surface Elevation (m) & derived Depth (m) across all (time, cell) pairs
    peak_stage_m = 45.4
    base_stage_m = 41.6
    stage_t = base_stage_m + (peak_stage_m - base_stage_m) * wave
    spatial_slope = rng.normal(0.0, 0.12, size=(1, n_cells))
    wse = np.maximum(bed_elev[None, :], stage_t[:, None] + spatial_slope).astype(np.float32)
    depth = np.maximum(0.0, wse - bed_elev[None, :]).astype(np.float32)

    # Velocity magnitude (m/s): Manning-inspired scaling with depth^(2/3) + mild noise
    velocity = np.where(
        depth > 0.02,
        np.clip(0.85 * np.power(depth, 0.67) + rng.normal(0.0, 0.08, size=depth.shape), 0.05, 4.2),
        0.0,
    ).astype(np.float32)

    # Outfall gauge Stage-Discharge series following Q = 18.5 * (H - 41.2)^1.65 + small noise
    h0_true, a_true, b_true = 41.2, 18.5, 1.65
    q_true = a_true * np.power(np.maximum(0.05, stage_t - h0_true), b_true)
    q_obs = np.maximum(0.5, q_true + rng.normal(0.0, 0.025 * q_true))
    bc_series = np.column_stack([stage_t, q_obs]).astype(np.float32)

    area_name = "Urban_Floodplain"
    with h5py.File(out, "w") as hf:
        plan_info = hf.create_group("Plan Data/Plan Information")
        plan_info.attrs["Plan Title"] = "Synthetic Urban 2D Design Storm (100-yr)"
        plan_info.attrs["Flow Title"] = "Unsteady_Inflow_Hydrograph"
        plan_info.attrs["Geometry Title"] = "Urban_River_2D_Mesh"
        plan_info.attrs["Program Version"] = "HEC-RAS 6.6 / 7.0 Compatible"

        geom_grp = hf.create_group(f"Geometry/2D Flow Areas/{area_name}")
        geom_grp.create_dataset("Cells Minimum Elevation", data=bed_elev)

        ts_base = "Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series"
        ts_grp = hf.create_group(ts_base)
        ts_grp.create_dataset("Time", data=time_days)

        area_grp = ts_grp.create_group(f"2D Flow Areas/{area_name}")
        area_grp.create_dataset("Water Surface", data=wse)
        area_grp.create_dataset("Depth", data=depth)
        area_grp.create_dataset("Velocity", data=velocity)

        bc_grp = ts_grp.create_group("Boundary Conditions")
        bc_ds = bc_grp.create_dataset("Outfall_Gauge", data=bc_series)
        bc_ds.attrs["Columns"] = np.array(["Stage (m)", "Flow (m3/s)"], dtype="S")

    return out