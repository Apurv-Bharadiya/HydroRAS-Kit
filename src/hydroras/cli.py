"""Command-Line Interface for HydroRAS-Kit (`hydroras`)."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path
import pandas as pd

from hydroras.analytics import classify_flood_hazard, fit_rating_curve, summarize_2d_hydraulics
from hydroras.demo import generate_sample_hecras_hdf
from hydroras.plotting import plot_2d_hydrographs, plot_hazard_distribution, plot_rating_curve
from hydroras.reader import HECRASReader
from hydroras.report import write_engineering_report


def cmd_demo(args: argparse.Namespace) -> None:
    out = generate_sample_hecras_hdf(args.output)
    print(f"Generated sample HEC-RAS 2D HDF5 file -> {out}")


def cmd_inspect(args: argparse.Namespace) -> None:
    with HECRASReader(args.hdf_file) as reader:
        meta = reader.inspect()
    print(json.dumps(meta, indent=2))


def cmd_analyze(args: argparse.Namespace) -> None:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with HECRASReader(args.hdf_file) as reader:
        meta = reader.inspect()
        res = reader.get_2d_results(area_name=args.area)
        summary = summarize_2d_hydraulics(res.depth_m, res.velocity_ms, res.wse_m, res.time_hr)
        hazard = classify_flood_hazard(res.depth_m, res.velocity_ms)

        plot_2d_hydrographs(res, out_dir / "hydraulic_hydrographs.png")
        plot_hazard_distribution(hazard, out_dir / "flood_hazard_zones.png")

        rating_fit = None
        if reader.list_boundary_conditions():
            bc_df = reader.get_stage_discharge()
            bc_df.to_csv(out_dir / "stage_discharge_series.csv", index=False)
            rating_fit = fit_rating_curve(
                bc_df["stage_m"].to_numpy(), bc_df["discharge_m3s"].to_numpy()
            )
            plot_rating_curve(bc_df, rating_fit, out_dir / "rating_curve.png")

    pd.DataFrame([asdict(summary)]).to_csv(out_dir / "hydraulic_summary.csv", index=False)
    pd.DataFrame([asdict(hazard)]).to_csv(out_dir / "hazard_summary.csv", index=False)
    report_path = write_engineering_report(
        meta, summary, hazard, rating_fit, out_dir / "hydraulic_report.md"
    )
    print(f"Analysis complete! Outputs written to: {out_dir}")
    print(f"Report: {report_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hydroras",
        description="HydroRAS-Kit: Enterprise HEC-RAS .hdf Post-Processing & Rating-Curve CLI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Generate a synthetic HEC-RAS 2D .p01.hdf demo file")
    p_demo.add_argument("--output", default="data/sample_urban_flood.p01.hdf", help="Output HDF5 path")
    p_demo.set_defaults(func=cmd_demo)

    p_insp = sub.add_parser("inspect", help="Inspect metadata and 2D flow areas of an HDF5 file")
    p_insp.add_argument("hdf_file", help="Path to HEC-RAS .pXX.hdf file")
    p_insp.set_defaults(func=cmd_inspect)

    p_an = sub.add_parser("analyze", help="Run full post-processing, 300-DPI plots, CSVs & report")
    p_an.add_argument("hdf_file", help="Path to HEC-RAS .pXX.hdf file")
    p_an.add_argument("--area", default=None, help="Optional 2D Flow Area name")
    p_an.add_argument("--out-dir", default="outputs", help="Output directory")
    p_an.set_defaults(func=cmd_analyze)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()