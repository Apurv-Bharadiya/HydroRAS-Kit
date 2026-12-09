<div align="center">

# HydroRAS-Kit

**Python API & CLI Toolkit for USACE HEC-RAS 2D `.hdf` Post-Processing, Depth × Velocity Flood Hazard Classification, and Stage–Discharge Rating Curve Calibration.**

<a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/actions/workflows/ci.yml"><img src="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/actions/workflows/ci.yml/badge.svg" alt="HydroRAS-Kit CI" /></a>
<a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-2563eb.svg" alt="License: MIT" /></a>
<a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776ab.svg?logo=python&logoColor=white" alt="Python 3.10+" /></a>
<a href="https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/CITATION.cff"><img src="https://img.shields.io/badge/Citation-CITATION.cff-84cc16.svg" alt="Citation CFF" /></a>
<a href="https://doi.org/10.5281/zenodo.25002180"><img src="https://zenodo.org/badge/DOI/10.5281/zenodo.25002180.svg" alt="DOI: 10.5281/zenodo.25002180" /></a>
<a href="https://pypi.org/project/hydroras-kit/"><img src="https://img.shields.io/pypi/v/hydroras-kit?color=0f4c81&logo=pypi&logoColor=white" alt="PyPI" /></a>
<p>
  <a href="#overview">Overview</a> ·
  <a href="#system-architecture">Architecture</a> ·
  <a href="#key-capabilities">Capabilities</a> ·
  <a href="#installation--cli-quick-start">CLI Quick Start</a> ·
  <a href="#python-api">Python API</a> ·
  <a href="#methodology--governing-equations">Methodology</a> ·
  <a href="#generated-outputs">Outputs</a> ·
  <a href="#citation">Citation</a>
</p>

</div>

## Overview

Hydraulic engineers and flood researchers routinely spend hours manually exporting inundation grids, velocity profiles, and stage–discharge tables from USACE **HEC-RAS 6.x / 7.0** HDF5 plan files (`.pXX.hdf`).

**HydroRAS-Kit** automates the end-to-end hydraulic post-processing pipeline from a single CLI command or Python script—reading native 2D Flow Area HDF5 datasets directly via `h5py`, computing peak depth and velocity envelopes, classifying Depth × Velocity ($D \times V$) flood hazard zones, calibrating nonlinear stage–discharge rating curves, rendering 300-DPI publication figures, and compiling a structured Markdown engineering report.

## System Architecture

```mermaid
flowchart LR
    A["HEC-RAS 2D Plan File (.pXX.hdf)"] --> B["HECRASReader (h5py)"]
    B --> C["Depth & Velocity Envelopes"]
    B --> D["Boundary Stage-Discharge Extractor"]
    C --> E["D x V Hazard Classifier (ARR / USBR)"]
    D --> F["Rating Curve Calibration (SciPy NLS)"]
    E --> G["300-DPI Matplotlib Figures"]
    F --> G
    E --> H["CSV Tables & hydraulic_report.md"]
    F --> H
```

## Key Capabilities

- **Native HEC-RAS 2D HDF5 Reader (`HECRASReader`)**: Parses 2D Flow Area mesh geometry, cell center coordinates, minimum terrain elevation, Water Surface Elevation (WSE), velocity magnitude, and boundary-condition time series. Automatically derives $\text{Depth} = \max(0,\, \text{WSE} - z_{\min})$ whenever explicit depth arrays are absent.
- **Nonlinear Stage–Discharge Rating Curve Engine**: Fits power-law hydraulic rating curves $Q = a(H - H_0)^b$ using bounded nonlinear least squares (`scipy.optimize.curve_fit`) and reports goodness-of-fit diagnostics ($R^2$, Nash–Sutcliffe Efficiency $\text{NSE}$, and $\text{RMSE}$ in $\text{m}^3/\text{s}$).
- **Depth × Velocity ($D \times V$) Flood Hazard Classification**: Categorizes peak cell hydraulics into **Dry**, **H1 (Low)**, **H2 (Moderate)**, **H3 (Significant)**, and **H4 (Extreme)** hazard zones aligned with ARR / USBR flood safety guidelines.
- **300-DPI Publication Figures & Automated Reporting**: Uses headless Matplotlib (`Agg`) to generate crisp 300-DPI rating-curve plots, 2D depth/velocity envelopes, hazard-zone distribution charts, CSV tables, and a complete `hydraulic_report.md` engineering summary.
- **Zero-Data Synthetic Demo Mode**: Includes `hydroras demo` to synthesize a standards-compliant HEC-RAS 2D `.p01.hdf` dataset so reviewers, CI pipelines, and users can test the full workflow without multi-gigabyte proprietary model files.

## Installation & CLI Quick Start

### 1. Clone and Install

```bash
git clone [https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git](https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git)
cd HydroRAS-Kit
python -m venv .venv
```

Activate the virtual environment:

- **Windows (PowerShell)**:
  ```powershell
  Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
  .\.venv\Scripts\Activate.ps1
  ```
- **Linux / macOS**:
  ```bash
  source .venv/bin/activate
  ```

Install the package (with development/test tools):

```bash
pip install -e ".[dev]"
```

### 2. Run the Built-In CLI Pipeline

Generate a synthetic HEC-RAS 2D `.p01.hdf` file, inspect its HDF5 structure, and run full post-processing:

```bash
# 1. Generate a realistic synthetic HEC-RAS 2D plan file
hydroras demo --output demo_data/synthetic_flood.p01.hdf

# 2. Inspect 2D flow areas, cell counts, and timesteps
hydroras inspect demo_data/synthetic_flood.p01.hdf

# 3. Run full analytics, 300-DPI plots, CSV exports, and Markdown report
hydroras analyze demo_data/synthetic_flood.p01.hdf --out-dir outputs/demo_run
```

## Python API

Use `hydroras` directly inside Jupyter notebooks, research scripts, or batch uncertainty workflows:

```python
from pathlib import Path
from hydroras import (
    HECRASReader,
    classify_flood_hazard,
    fit_rating_curve,
    generate_synthetic_hecras_hdf,
)
from hydroras.plotting import (
    plot_depth_velocity_envelope,
    plot_hazard_breakdown,
    plot_rating_curve,
)
from hydroras.report import write_hydraulic_report

# 1. Create or point to any HEC-RAS 2D .pXX.hdf plan file
hdf_path = Path("demo_data/synthetic_flood.p01.hdf")
generate_synthetic_hecras_hdf(hdf_path)

# 2. Read 2D hydraulics and boundary series
with HECRASReader(hdf_path) as reader:
    summary = reader.inspect()
    max_depth = reader.max_depth()
    max_vel = reader.max_velocity()
    stage, discharge = reader.boundary_stage_discharge()

# 3. Run flood hazard classification & rating-curve calibration
hazard = classify_flood_hazard(max_depth, max_vel)
rating = fit_rating_curve(stage, discharge)

print(f"Rating Curve: Q = {rating.a:.3f} * (H - {rating.h0:.3f})^{rating.b:.3f}")
print(f"Fit Metrics : R2 = {rating.r2:.4f} | NSE = {rating.nse:.4f} | RMSE = {rating.rmse:.3f} m3/s")

# 4. Export 300-DPI figures and engineering report
out_dir = Path("outputs/api_run")
out_dir.mkdir(parents=True, exist_ok=True)
plot_rating_curve(stage, discharge, rating, out_dir / "rating_curve.png")
plot_hazard_breakdown(hazard, out_dir / "hazard_zones.png")
write_hydraulic_report(summary, hazard, rating, out_dir / "hydraulic_report.md")
```

## Methodology & Governing Equations

### 1. Water Depth Envelope
For each 2D computational cell $i$ across simulation timesteps $t \in \{1, \dots, T\}$:

$$D_i(t) = \max\bigl(0,\; \text{WSE}_i(t) - z_{\min, i}\bigr), \qquad D_{\max, i} = \max_{t} D_i(t)$$

### 2. Stage–Discharge Rating Curve Calibration
Stage $H$ ($\text{m}$) and discharge $Q$ ($\text{m}^3/\text{s}$) are related by the standard hydraulic power law:

$$Q(H) = a\,(H - H_0)^b$$

where $a > 0$ is the channel conveyance coefficient, $H_0$ is the datum of zero flow ($\text{m}$), and $b > 0$ is the stage-exponent reflecting cross-sectional geometry. Calibration quality is evaluated using:

$$\text{NSE} = 1 - \frac{\sum (Q_{\text{obs}} - Q_{\text{pred}})^2}{\sum (Q_{\text{obs}} - \bar{Q}_{\text{obs}})^2}, \qquad \text{RMSE} = \sqrt{\frac{1}{N}\sum (Q_{\text{obs}} - Q_{\text{pred}})^2}$$

### 3. Depth × Velocity ($D \times V$) Flood Hazard Classification

| Hazard Class | Engineering Risk Level | Hydraulic Threshold Criterion | Typical Impact |
| :--- | :--- | :--- | :--- |
| **Dry** | Non-Inundated | $D < 0.01\text{ m}$ | No overland inundation |
| **H1** | Low Hazard | $D \cdot V \le 0.3\text{ m}^2/\text{s}$ and $D \le 0.3\text{ m}$ | Generally safe for vehicles, people, and buildings |
| **H2** | Moderate Hazard | $D \cdot V \le 0.6\text{ m}^2/\text{s}$ and $D \le 0.5\text{ m}$ | Unsafe for small vehicles |
| **H3** | Significant Hazard | $D \cdot V \le 1.2\text{ m}^2/\text{s}$ and $D \le 1.2\text{ m}$ | Unsafe for vehicles, children, and elderly |
| **H4** | Extreme Hazard | $D \cdot V > 1.2\text{ m}^2/\text{s}$ or $D > 1.2\text{ m}$ | Unsafe for all people/vehicles; structural damage risk |

## Generated Outputs

Running `hydroras analyze` populates the output directory with consulting-ready deliverables:

| Output File | Format | Description |
| :--- | :--- | :--- |
| `rating_curve.png` | PNG (300 DPI) | Observed vs. fitted power-law stage–discharge curve with $R^2$, NSE, and RMSE callout |
| `hazard_zones.png` | PNG (300 DPI) | Cell count and percentage breakdown across Dry and H1–H4 flood hazard classes |
| `depth_velocity_envelope.png` | PNG (300 DPI) | Spatial distribution of peak inundation depth and velocity magnitude |
| `cell_hydraulics_summary.csv` | CSV | Per-cell maximum depth, maximum velocity, $D \times V$ product, and hazard zone label |
| `hydraulic_report.md` | Markdown | Structured executive engineering summary with calibrated parameters and tables |

## Repository Structure

```text
HydroRAS-Kit/
├── .github/workflows/ci.yml      # Automated pytest CI pipeline
├── src/hydroras/
│   ├── __init__.py               # Public package exports
│   ├── reader.py                 # Native HEC-RAS 2D HDF5 reader
│   ├── analytics.py              # D x V hazard classifier & rating-curve engine
│   ├── plotting.py               # 300-DPI Agg Matplotlib visualizations
│   ├── report.py                 # Automated Markdown engineering report builder
│   ├── demo.py                   # Synthetic HEC-RAS 2D .p01.hdf generator
│   └── cli.py                    # Console entrypoint (hydroras)
├── tests/
│   └── test_hydroras.py          # End-to-end automated verification tests
├── CITATION.cff                  # Machine-readable academic citation metadata
├── LICENSE                       # MIT License
└── pyproject.toml                # Modern PEP 621 build & dependency configuration
```

## Testing & Continuous Integration

Run the full automated test suite locally:

```bash
pytest -v
```

Every push and pull request is automatically verified via GitHub Actions (`.github/workflows/ci.yml`) against the synthetic HEC-RAS 2D pipeline.

## Citation

If you use **HydroRAS-Kit** in academic research, hydraulic consulting, or flood-risk assessments, please cite the archived Zenodo release (metadata also available in [`CITATION.cff`](https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/CITATION.cff)):

> Bharadiya, A. (2026). *HydroRAS-Kit: Python API & CLI Toolkit for USACE HEC-RAS 2D .hdf Post-Processing, Flood Hazard Classification, and Rating-Curve Fitting (v1.0.0)*. Zenodo. https://doi.org/10.5281/zenodo.25002180

```bibtex
@software{bharadiya_2026_hydroraskit,
  author       = {Bharadiya, Apurv},
  title        = {{HydroRAS-Kit: Python API \& CLI Toolkit for USACE HEC-RAS 2D .hdf Post-Processing, Flood Hazard Classification, and Rating-Curve Fitting}},
  version      = {v1.0.0},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25002180},
  url          = {[https://doi.org/10.5281/zenodo.25002180](https://doi.org/10.5281/zenodo.25002180)}
}
```

## Author & License

Developed by **Apurv Bharadiya** — M.E. Water Resources Engineering, L.D. College of Engineering (LDCE), Ahmedabad, India.

**[ORCID](https://orcid.org/0009-0009-1556-0899)** · **[Google Scholar](https://scholar.google.com/citations?hl=en&user=_5eaeHAAAAAJ)** · **[ResearchGate](https://www.researchgate.net/profile/Apurv-Bharadiya?ev=hdr_xprf)** · **[LinkedIn](https://www.linkedin.com/in/apurv-bharadiya)**

Released under the [MIT License](https://github.com/Apurv-Bharadiya/HydroRAS-Kit/blob/main/LICENSE).
