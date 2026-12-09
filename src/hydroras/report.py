"""Automated Markdown engineering post-processing report generator."""

from pathlib import Path
from typing import Any

from hydroras.analytics import HazardSummary, HydraulicSummary, RatingCurveFit


def write_engineering_report(
    meta: dict[str, Any],
    summary: HydraulicSummary,
    hazard: HazardSummary,
    rating_fit: RatingCurveFit | None,
    output_path: str | Path,
) -> Path:
    """Write a structured Markdown hydraulic post-processing report."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# HydroRAS-Kit — HEC-RAS 2D Hydraulic Post-Processing Report",
        "",
        "## 1. Plan Metadata",
        f"- **HDF5 Source:** `{meta.get('file', 'N/A')}`",
        f"- **Plan Title:** {meta.get('Plan Title', 'N/A')}",
        f"- **Program Version:** {meta.get('Program Version', 'HEC-RAS')}",
        f"- **Simulation Duration:** {meta.get('duration_hr', 0)} hr ({meta.get('n_timesteps', 0)} timesteps)",
        f"- **2D Mesh Cells:** {summary.n_cells:,}",
        "",
        "## 2. Domain-Wide 2D Hydraulic Summary",
        "| Metric | Value |",
        "| :--- | ---: |",
        f"| Peak Inundation Depth | {summary.peak_depth_m:.3f} m |",
        f"| 95th-Percentile Wet Depth | {summary.p95_depth_m:.3f} m |",
        f"| Mean Wet Depth | {summary.mean_wet_depth_m:.3f} m |",
        f"| Peak Velocity | {summary.peak_velocity_ms:.3f} m/s |",
        f"| 95th-Percentile Velocity | {summary.p95_velocity_ms:.3f} m/s |",
        f"| Maximum Water Surface Elevation | {summary.max_wse_m:.3f} m |",
        f"| Peak Inundated Mesh Area | {summary.peak_inundation_pct:.2f}% |",
        f"| Time of Peak Inundation | {summary.time_of_peak_hr:.2f} hr |",
        "",
        "## 3. Peak Flood Hazard Classification (Depth × Velocity)",
        "| Hazard Zone | Mesh Cells (%) |",
        "| :--- | ---: |",
        f"| Dry (< 0.05 m) | {hazard.dry_pct:.2f}% |",
        f"| H1 — Low | {hazard.h1_low_pct:.2f}% |",
        f"| H2 — Moderate | {hazard.h2_moderate_pct:.2f}% |",
        f"| H3 — Significant | {hazard.h3_significant_pct:.2f}% |",
        f"| H4 — Extreme | {hazard.h4_extreme_pct:.2f}% |",
        "",
    ]

    if rating_fit is not None:
        lines.extend(
            [
                "## 4. Stage–Discharge Rating Curve Fit",
                f"- **Fitted Equation:** `Q = {rating_fit.a:.4f} * (H - {rating_fit.h0:.4f})^{rating_fit.b:.4f}`",
                f"- **Coefficient of Determination ($R^2$):** `{rating_fit.r2:.5f}`",
                f"- **Nash–Sutcliffe Efficiency (NSE):** `{rating_fit.nse:.5f}`",
                f"- **RMSE:** `{rating_fit.rmse_m3s:.3f} m³/s`",
                "",
            ]
        )

    lines.extend(
        [
            "## 5. Generated Figures",
            "- `hydraulic_hydrographs.png` — 2D depth & velocity envelopes (300 DPI)",
            "- `flood_hazard_zones.png` — ARR/USBR Depth × Velocity hazard distribution (300 DPI)",
            "- `rating_curve.png` — Stage–discharge power-law fit & diagnostics (300 DPI)",
            "",
        ]
    )

    out.write_text("\n".join(lines), encoding="utf-8")
    return out