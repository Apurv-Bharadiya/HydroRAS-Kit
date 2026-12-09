"""Publication-ready 300-DPI Matplotlib figures for HEC-RAS 2D & rating-curve analysis."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hydroras.analytics import HazardSummary, RatingCurveFit
from hydroras.reader import TwoDResults


def plot_rating_curve(
    bc_df: pd.DataFrame,
    fit: RatingCurveFit,
    output_path: str | Path,
) -> Path:
    """Plot observed stage-discharge points and fitted power-law rating curve."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    h = bc_df["stage_m"].to_numpy()
    q = bc_df["discharge_m3s"].to_numpy()
    h_smooth = np.linspace(float(np.min(h)), float(np.max(h)), 200)
    q_smooth = fit.predict(h_smooth)

    fig, ax = plt.subplots(figsize=(7.5, 5.0), dpi=300)
    ax.scatter(q, h, s=26, color="#1d4ed8", alpha=0.72, label="HEC-RAS Simulated Gauge", zorder=3)
    ax.plot(q_smooth, h_smooth, color="#dc2626", linewidth=2.2, label="Power-Law Fit", zorder=4)

    eq_text = (
        f"$Q = {fit.a:.2f}\\,(H - {fit.h0:.2f})^{{{fit.b:.3f}}}$\n"
        f"$R^2 = {fit.r2:.4f}$  |  $\\mathrm{{NSE}} = {fit.nse:.4f}$\n"
        f"$\\mathrm{{RMSE}} = {fit.rmse_m3s:.2f}\\;\\mathrm{{m^3/s}}$"
    )
    ax.text(
        0.04,
        0.95,
        eq_text,
        transform=ax.transAxes,
        va="top",
        fontsize=9.5,
        bbox={"boxstyle": "round,pad=0.45", "facecolor": "#f8fafc", "edgecolor": "#cbd5e1"},
    )

    ax.set_title("Stage–Discharge Rating Curve (HEC-RAS Boundary Gauge)", fontsize=12, fontweight="bold")
    ax.set_xlabel("Discharge $Q$ (m³/s)", fontsize=10.5)
    ax.set_ylabel("Water Surface Elevation $H$ (m)", fontsize=10.5)
    ax.grid(True, linestyle="--", alpha=0.45)
    ax.legend(loc="lower right", frameon=True)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_2d_hydrographs(results: TwoDResults, output_path: str | Path) -> Path:
    """Plot domain-wide depth and velocity time-series envelopes (Mean, P95, Peak)."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    t = results.time_hr
    d_mean = np.mean(results.depth_m, axis=1)
    d_p95 = np.percentile(results.depth_m, 95, axis=1)
    d_max = np.max(results.depth_m, axis=1)

    v_mean = np.mean(results.velocity_ms, axis=1)
    v_max = np.max(results.velocity_ms, axis=1)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.2, 6.2), sharex=True, dpi=300)

    ax1.plot(t, d_max, color="#1d4ed8", linewidth=2.0, label="Peak Depth (m)")
    ax1.plot(t, d_p95, color="#0f766e", linewidth=1.7, linestyle="--", label="95th Percentile Depth (m)")
    ax1.fill_between(t, 0, d_mean, color="#93c5fd", alpha=0.45, label="Domain-Mean Depth (m)")
    ax1.set_ylabel("Depth (m)", fontsize=10)
    ax1.set_title(f"2D Hydraulic Envelopes — {results.area_name}", fontsize=12, fontweight="bold")
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.legend(loc="upper right", fontsize=8.5)

    ax2.plot(t, v_max, color="#b45309", linewidth=2.0, label="Peak Velocity (m/s)")
    ax2.fill_between(t, 0, v_mean, color="#fde68a", alpha=0.6, label="Domain-Mean Velocity (m/s)")
    ax2.set_xlabel("Elapsed Time (hours)", fontsize=10)
    ax2.set_ylabel("Velocity (m/s)", fontsize=10)
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.legend(loc="upper right", fontsize=8.5)

    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


def plot_hazard_distribution(hazard: HazardSummary, output_path: str | Path) -> Path:
    """Plot ARR/USBR Depth x Velocity peak flood hazard distribution."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    labels = ["Dry", "H1 Low", "H2 Moderate", "H3 Significant", "H4 Extreme"]
    values = [
        hazard.dry_pct,
        hazard.h1_low_pct,
        hazard.h2_moderate_pct,
        hazard.h3_significant_pct,
        hazard.h4_extreme_pct,
    ]
    colors = ["#cbd5e1", "#86efac", "#fde047", "#fb923c", "#dc2626"]

    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=300)
    bars = ax.barh(labels, values, color=colors, edgecolor="#334155", linewidth=0.7)
    for bar, val in zip(bars, values):
        ax.text(val + 1.0, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=9.5, fontweight="bold")

    ax.set_xlim(0, max(values) + 12)
    ax.set_xlabel("Percentage of 2D Mesh Cells (%)", fontsize=10)
    ax.set_title("Peak Flood Hazard Classification (Depth × Velocity)", fontsize=12, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out