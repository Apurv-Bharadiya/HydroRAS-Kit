"""Hydraulic analytics: 2D summaries, ARR/USBR flood hazard zones, and rating curve fitting."""

from dataclasses import dataclass
import numpy as np
from scipy.optimize import curve_fit


@dataclass
class HydraulicSummary:
    n_cells: int
    n_timesteps: int
    peak_depth_m: float
    p95_depth_m: float
    mean_wet_depth_m: float
    peak_velocity_ms: float
    p95_velocity_ms: float
    max_wse_m: float
    peak_inundation_pct: float
    time_of_peak_hr: float


@dataclass
class HazardSummary:
    """Peak flood hazard distribution based on Depth (D) and Depth x Velocity (DV)."""

    dry_pct: float
    h1_low_pct: float         # Wet, DV <= 0.3 m²/s and D <= 0.3 m
    h2_moderate_pct: float    # 0.3 < DV <= 0.6 m²/s or 0.3 < D <= 0.5 m
    h3_significant_pct: float # 0.6 < DV <= 1.2 m²/s or 0.5 < D <= 1.2 m
    h4_extreme_pct: float     # DV > 1.2 m²/s or D > 1.2 m


@dataclass
class RatingCurveFit:
    """Power-law rating curve Q = a * (H - h0)^b with goodness-of-fit diagnostics."""

    a: float
    h0: float
    b: float
    r2: float
    rmse_m3s: float
    nse: float

    def predict(self, stage_m: np.ndarray) -> np.ndarray:
        return self.a * np.power(np.maximum(1e-6, stage_m - self.h0), self.b)


def summarize_2d_hydraulics(
    depth_m: np.ndarray,
    velocity_ms: np.ndarray,
    wse_m: np.ndarray,
    time_hr: np.ndarray,
    wet_threshold_m: float = 0.05,
) -> HydraulicSummary:
    """Compute domain-wide hydraulic statistics from 2D (time, cell) arrays."""
    max_depth_per_cell = np.max(depth_m, axis=0)
    max_vel_per_cell = np.max(velocity_ms, axis=0)
    wet_mask = max_depth_per_cell >= wet_threshold_m

    wet_depths = max_depth_per_cell[wet_mask]
    wet_vels = max_vel_per_cell[wet_mask]

    mean_depth_t = np.mean(depth_m, axis=1)
    peak_t_idx = int(np.argmax(mean_depth_t))

    return HydraulicSummary(
        n_cells=int(depth_m.shape[1]),
        n_timesteps=int(depth_m.shape[0]),
        peak_depth_m=round(float(np.max(max_depth_per_cell)), 3),
        p95_depth_m=round(float(np.percentile(wet_depths, 95)) if len(wet_depths) else 0.0, 3),
        mean_wet_depth_m=round(float(np.mean(wet_depths)) if len(wet_depths) else 0.0, 3),
        peak_velocity_ms=round(float(np.max(max_vel_per_cell)), 3),
        p95_velocity_ms=round(float(np.percentile(wet_vels, 95)) if len(wet_vels) else 0.0, 3),
        max_wse_m=round(float(np.max(wse_m)), 3),
        peak_inundation_pct=round(float(np.mean(wet_mask) * 100.0), 2),
        time_of_peak_hr=round(float(time_hr[peak_t_idx]), 2),
    )


def classify_flood_hazard(
    depth_m: np.ndarray,
    velocity_ms: np.ndarray,
    wet_threshold_m: float = 0.05,
) -> HazardSummary:
    """Classify peak cell hazard into Dry / H1 Low / H2 Moderate / H3 Significant / H4 Extreme."""
    d_max = np.max(depth_m, axis=0)
    dv_max = np.max(depth_m * velocity_ms, axis=0)
    n = float(len(d_max))

    dry = d_max < wet_threshold_m
    h4 = (~dry) & ((dv_max > 1.2) | (d_max > 1.2))
    h3 = (~dry) & (~h4) & ((dv_max > 0.6) | (d_max > 0.5))
    h2 = (~dry) & (~h4) & (~h3) & ((dv_max > 0.3) | (d_max > 0.3))
    h1 = (~dry) & (~h4) & (~h3) & (~h2)

    return HazardSummary(
        dry_pct=round(float(np.sum(dry) / n * 100.0), 2),
        h1_low_pct=round(float(np.sum(h1) / n * 100.0), 2),
        h2_moderate_pct=round(float(np.sum(h2) / n * 100.0), 2),
        h3_significant_pct=round(float(np.sum(h3) / n * 100.0), 2),
        h4_extreme_pct=round(float(np.sum(h4) / n * 100.0), 2),
    )


def fit_rating_curve(stage_m: np.ndarray, discharge_m3s: np.ndarray) -> RatingCurveFit:
    """Fit power-law stage-discharge curve Q = a * (H - h0)^b via nonlinear least squares."""
    h = np.asarray(stage_m, dtype=float)
    q = np.asarray(discharge_m3s, dtype=float)
    valid = np.isfinite(h) & np.isfinite(q) & (q > 0)
    h, q = h[valid], q[valid]

    h_min = float(np.min(h))

    def power_law(stage, a, h0, b):
        return a * np.power(np.maximum(1e-6, stage - h0), b)

    p0 = [15.0, h_min - 0.5, 1.6]
    bounds = ([0.01, h_min - 5.0, 0.5], [1e5, h_min - 0.01, 4.0])
    popt, _ = curve_fit(power_law, h, q, p0=p0, bounds=bounds, maxfev=10000)
    a, h0, b = [float(x) for x in popt]

    q_pred = power_law(h, a, h0, b)
    ss_res = float(np.sum((q - q_pred) ** 2))
    ss_tot = float(np.sum((q - np.mean(q)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    rmse = float(np.sqrt(np.mean((q - q_pred) ** 2)))
    nse = r2  # Identical to Nash-Sutcliffe Efficiency for observed vs predicted

    return RatingCurveFit(
        a=round(a, 4),
        h0=round(h0, 4),
        b=round(b, 4),
        r2=round(r2, 5),
        rmse_m3s=round(rmse, 3),
        nse=round(nse, 5),
    )