# Python API Reference

Use `hydroras` programmatically in scripts, Jupyter notebooks, or batch sensitivity workflows:

```python
from pathlib import Path
from hydroras import (
    HECRASReader,
    classify_flood_hazard,
    fit_rating_curve,
    generate_synthetic_hecras_hdf,
)
from hydroras.plotting import plot_hazard_breakdown, plot_rating_curve
from hydroras.report import write_hydraulic_report

hdf_path = Path("demo_data/synthetic_flood.p01.hdf")
generate_synthetic_hecras_hdf(hdf_path)

with HECRASReader(hdf_path) as reader:
    summary = reader.inspect()
    max_depth = reader.max_depth()
    max_vel = reader.max_velocity()
    stage, discharge = reader.boundary_stage_discharge()

hazard = classify_flood_hazard(max_depth, max_vel)
rating = fit_rating_curve(stage, discharge)

out_dir = Path("outputs/api_run")
out_dir.mkdir(parents=True, exist_ok=True)
plot_rating_curve(stage, discharge, rating, out_dir / "rating_curve.png")
plot_hazard_breakdown(hazard, out_dir / "hazard_zones.png")
write_hydraulic_report(summary, hazard, rating, out_dir / "hydraulic_report.md")
```
