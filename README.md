<div align="center">

# HydroRAS-Kit

**Enterprise Python API & CLI Toolkit for USACE HEC-RAS 2D `.hdf` Post-Processing, Depth × Velocity Flood Hazard Classification, and Stage–Discharge Rating Curve Fitting.**

<p align="center">
  <a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/actions/workflows/ci.yml"><img src="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/actions/workflows/ci.yml/badge.svg" alt="HydroRAS-Kit CI" /></a>
  <a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/LICENSE"><img src="https://img.shields.io/static/v1?label=License&message=MIT&color=blue" alt="MIT License" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/static/v1?label=Python&message=3.10%2B&color=3776AB&logo=python&logoColor=white" alt="Python 3.10+" /></a>
  <a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/CITATION.cff"><img src="https://img.shields.io/static/v1?label=Citation&message=CITATION.cff&color=A6CE39" alt="Citation Ready" /></a>
</p>

[Capabilities](#key-capabilities) · [CLI Quick Start](#cli-quick-start) · [Python API](#python-api) · [Outputs](#generated-outputs) · [Citation](#citation)

</div>

## Overview

Hydraulic engineers routinely spend hours manually extracting depth, velocity, inundation envelopes, and stage–discharge tables from USACE **HEC-RAS 6.x / 7.0** HDF5 plan files (`.pXX.hdf`). **HydroRAS-Kit** automates the entire post-processing workflow—producing 300-DPI publication figures, CSV summaries, ARR/USBR flood hazard zone breakdowns, and a structured Markdown engineering report from a single CLI command or Python script.

## Key Capabilities

- **Native HEC-RAS HDF5 Reader (`HECRASReader`):** Reads 2D Flow Area Water Surface Elevations, Velocity, and Boundary Condition time series—automatically computing `Depth = max(0, WSE - Cells Minimum Elevation)` when `Depth` is not explicitly stored.
- **Stage–Discharge Rating Curve Engine:** Fits nonlinear power-law rating curves $Q = a(H - H_0)^b$ via `scipy.optimize.curve_fit` and reports $R^2$, **Nash–Sutcliffe Efficiency (NSE)**, and **RMSE (m³/s)**.
- **Flood Hazard Classification (Depth × Velocity):** Classifies peak cell hazard into **Dry**, **H1 Low**, **H2 Moderate**, **H3 Significant**, and **H4 Extreme** zones.
- **300-DPI Publication Figures & Reports:** Automatically renders stage–discharge rating curves, 2D depth/velocity envelopes, hazard-zone bar charts, and `hydraulic_report.md`.
- **Zero-Data Demo Mode:** Ships with `hydroras demo` to synthesize a realistic HEC-RAS 2D `.p01.hdf` file so anyone can verify the full pipeline without multi-gigabyte model files.

## CLI Quick Start

```bash
git clone [https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git](https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git)
cd HydroRAS-Kit
pip install -e ".[dev]"

# 1. Generate a realistic synthetic HEC-RAS 2D .p01.hdf file
hydroras demo

# 2. Inspect plan metadata, 2D areas, timesteps, and boundary conditions
hydroras inspect data/sample_urban_flood.p01.hdf

# 3. Run full post-processing (300-DPI plots, CSV summaries & Markdown report)
hydroras analyze data/sample_urban_flood.p01.hdf --out-dir outputs
```

## Python API

```python
from hydroras import HECRASReader, summarize_2d_hydraulics, classify_flood_hazard, fit_rating_curve

with HECRASReader("data/sample_urban_flood.p01.hdf") as ras:
    res = ras.get_2d_results()
    summary = summarize_2d_hydraulics(res.depth_m, res.velocity_ms, res.wse_m, res.time_hr)
    hazard = classify_flood_hazard(res.depth_m, res.velocity_ms)
    bc = ras.get_stage_discharge()
    curve = fit_rating_curve(bc["stage_m"], bc["discharge_m3s"])
    print(summary, hazard, curve)
```

## Generated Outputs

Running `hydroras analyze` writes the following deliverables to `outputs/`:
- `hydraulic_report.md` — Structured Markdown engineering report
- `rating_curve.png` — 300-DPI stage–discharge power-law fit with $R^2$, NSE & RMSE
- `hydraulic_hydrographs.png` — 300-DPI 2D depth & velocity envelopes (Mean, P95, Peak)
- `flood_hazard_zones.png` — 300-DPI Depth × Velocity flood hazard chart
- `hydraulic_summary.csv`, `hazard_summary.csv`, `stage_discharge_series.csv`

## Citation & License

Click **"Cite this repository"** in the GitHub sidebar or use `CITATION.cff`.  
Built by **Apurv Bharadiya** (M.E. Water Resources Engineering, LDCE Ahmedabad) — **[ORCID](https://orcid.org/0009-0009-1556-0899)** · **[Google Scholar](https://scholar.google.com/citations?hl=en&user=_5eaeHAAAAAJ)** · **[LinkedIn](https://www.linkedin.com/in/apurv-bharadiya)**. Released under the MIT License.