"""Reader for USACE HEC-RAS 2D Unsteady HDF5 (.pXX.hdf) output files."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import h5py
import numpy as np
import pandas as pd

TS_BASE = "Results/Unsteady/Output/Output Blocks/Base Output/Unsteady Time Series"


@dataclass
class TwoDResults:
    area_name: str
    time_hr: np.ndarray
    wse_m: np.ndarray
    depth_m: np.ndarray
    velocity_ms: np.ndarray


class HECRASReader:
    """Context-managed reader for HEC-RAS 2D unsteady HDF5 plan files."""

    def __init__(self, hdf_path: str | Path):
        self.hdf_path = Path(hdf_path)
        if not self.hdf_path.exists():
            raise FileNotFoundError(f"HEC-RAS HDF5 file not found: {self.hdf_path}")
        self._hf: h5py.File | None = None

    def __enter__(self) -> "HECRASReader":
        self._hf = h5py.File(self.hdf_path, "r")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if self._hf is not None:
            self._hf.close()
            self._hf = None

    @property
    def hf(self) -> h5py.File:
        if self._hf is None:
            raise RuntimeError("Use HECRASReader inside a 'with' context manager.")
        return self._hf

    def list_2d_areas(self) -> list[str]:
        path = f"{TS_BASE}/2D Flow Areas"
        return list(self.hf[path].keys()) if path in self.hf else []

    def list_boundary_conditions(self) -> list[str]:
        path = f"{TS_BASE}/Boundary Conditions"
        return list(self.hf[path].keys()) if path in self.hf else []

    def inspect(self) -> dict[str, Any]:
        """Return structured metadata summary of the HEC-RAS HDF5 plan file."""
        meta: dict[str, Any] = {"file": str(self.hdf_path)}
        if "Plan Data/Plan Information" in self.hf:
            attrs = self.hf["Plan Data/Plan Information"].attrs
            for k, v in attrs.items():
                meta[k] = v.decode() if isinstance(v, bytes) else str(v)

        time_days = np.asarray(self.hf[f"{TS_BASE}/Time"][:], dtype=float)
        areas = self.list_2d_areas()
        bcs = self.list_boundary_conditions()

        meta.update(
            {
                "n_timesteps": int(len(time_days)),
                "duration_hr": round(float((time_days[-1] - time_days[0]) * 24.0), 2)
                if len(time_days) > 1
                else 0.0,
                "areas_2d": areas,
                "boundary_conditions": bcs,
            }
        )
        if areas:
            wse_shape = self.hf[f"{TS_BASE}/2D Flow Areas/{areas[0]}/Water Surface"].shape
            meta["n_cells"] = int(wse_shape[1])
        return meta

    def get_2d_results(self, area_name: str | None = None) -> TwoDResults:
        """Extract time (hr), WSE (m), Depth (m), and Velocity (m/s) for a 2D Flow Area."""
        areas = self.list_2d_areas()
        if not areas:
            raise ValueError("No 2D Flow Areas found in this HDF5 file.")
        target = area_name or areas[0]
        grp = self.hf[f"{TS_BASE}/2D Flow Areas/{target}"]

        time_days = np.asarray(self.hf[f"{TS_BASE}/Time"][:], dtype=float)
        time_hr = (time_days - time_days[0]) * 24.0
        wse = np.asarray(grp["Water Surface"][:], dtype=float)

        if "Depth" in grp:
            depth = np.asarray(grp["Depth"][:], dtype=float)
        else:
            elev_path = f"Geometry/2D Flow Areas/{target}/Cells Minimum Elevation"
            if elev_path not in self.hf:
                raise KeyError(f"Neither 'Depth' nor '{elev_path}' found in HDF5.")
            bed = np.asarray(self.hf[elev_path][:], dtype=float)
            depth = np.maximum(0.0, wse - bed[None, :])

        if "Velocity" in grp:
            velocity = np.asarray(grp["Velocity"][:], dtype=float)
        else:
            velocity = np.zeros_like(depth)

        return TwoDResults(
            area_name=target,
            time_hr=time_hr,
            wse_m=wse,
            depth_m=depth,
            velocity_ms=velocity,
        )

    def get_stage_discharge(self, bc_name: str | None = None) -> pd.DataFrame:
        """Extract Stage (m) and Discharge (m³/s) time series for a Boundary Condition."""
        bcs = self.list_boundary_conditions()
        if not bcs:
            raise ValueError("No Boundary Conditions found in this HDF5 file.")
        target = bc_name or bcs[0]
        arr = np.asarray(self.hf[f"{TS_BASE}/Boundary Conditions/{target}"][:], dtype=float)
        time_days = np.asarray(self.hf[f"{TS_BASE}/Time"][:], dtype=float)
        time_hr = (time_days - time_days[0]) * 24.0
        return pd.DataFrame(
            {
                "time_hr": time_hr,
                "stage_m": arr[:, 0],
                "discharge_m3s": arr[:, 1],
            }
        )