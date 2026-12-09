# HydroRAS-Kit

**Python API & CLI Toolkit for USACE HEC-RAS 2D `.hdf` Post-Processing, Depth × Velocity Flood Hazard Classification, and Stage–Discharge Rating Curve Calibration.**

- **PyPI Package:** `pip install hydroras-kit`
- **Source Code:** [github.com/Apurv-Bharadiya/HydroRAS-Kit](https://github.com/Apurv-Bharadiya/HydroRAS-Kit)
- **Archived Zenodo DOI:** [10.5281/zenodo.25002180](https://doi.org/10.5281/zenodo.25002180)

## Why HydroRAS-Kit?

Hydraulic engineers routinely spend hours manually exporting depth, velocity, and boundary-condition tables from USACE HEC-RAS 6.x / 7.0 `.pXX.hdf` plan files. **HydroRAS-Kit** turns that entire post-processing workflow into a single reproducible command:

- **Native HDF5 Reader (`HECRASReader`)** — reads 2D Flow Area WSE, velocity, and boundary time series directly via `h5py`.
- **Rating-Curve Calibration** — fits $Q = a(H - H_0)^b$ via SciPy nonlinear least squares with $R^2$, NSE, and RMSE diagnostics.
- **Flood Hazard Mapping** — classifies cells into Dry and H1–H4 ($D \times V$) zones aligned with ARR / USBR criteria.
- **300-DPI Figures & Reports** — automatically generates PNG figures, CSV summaries, and `hydraulic_report.md`.
- **Zero-Data Demo Mode** — ships with `hydroras demo` to synthesize a realistic `.p01.hdf` plan file for instant testing.

## Citation

> Bharadiya, A. (2026). *HydroRAS-Kit: Python API & CLI Toolkit for USACE HEC-RAS 2D .hdf Post-Processing, Flood Hazard Classification, and Rating-Curve Fitting*. Zenodo. https://doi.org/10.5281/zenodo.25002180
