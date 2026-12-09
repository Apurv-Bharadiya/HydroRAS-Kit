# Quick Start & CLI Reference

## Installation

Install the latest stable release directly from PyPI:

```bash
pip install hydroras-kit
```

Or install from source for development:

```bash
git clone [https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git](https://github.com/Apurv-Bharadiya/HydroRAS-Kit.git)
cd HydroRAS-Kit
pip install -e ".[dev]"
```

## CLI Workflow

### 1. Generate a Synthetic HEC-RAS 2D `.p01.hdf` Plan File
```bash
hydroras demo --output demo_data/synthetic_flood.p01.hdf
```

### 2. Inspect 2D Mesh & Timestep Metadata
```bash
hydroras inspect demo_data/synthetic_flood.p01.hdf
```

### 3. Run Full Post-Processing, Plots & Markdown Report
```bash
hydroras analyze demo_data/synthetic_flood.p01.hdf --out-dir outputs/demo_run
```

## Output Deliverables

| File | Description |
| :--- | :--- |
| `rating_curve.png` | 300-DPI observed vs. fitted power-law stage–discharge plot |
| `hazard_zones.png` | 300-DPI Dry and H1–H4 flood hazard zone distribution chart |
| `depth_velocity_envelope.png` | 300-DPI peak depth and velocity spatial envelope |
| `cell_hydraulics_summary.csv` | Per-cell peak depth, velocity, $D \times V$, and hazard class |
| `hydraulic_report.md` | Automated executive engineering report |
