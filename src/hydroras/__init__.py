"""HydroRAS-Kit: Enterprise HEC-RAS .hdf Post-Processing & Rating-Curve Toolkit."""

from hydroras.analytics import (
    HazardSummary,
    HydraulicSummary,
    RatingCurveFit,
    classify_flood_hazard,
    fit_rating_curve,
    summarize_2d_hydraulics,
)
from hydroras.demo import generate_sample_hecras_hdf
from hydroras.reader import HECRASReader

__version__ = "1.0.0"
__all__ = [
    "HECRASReader",
    "HydraulicSummary",
    "HazardSummary",
    "RatingCurveFit",
    "generate_sample_hecras_hdf",
    "summarize_2d_hydraulics",
    "classify_flood_hazard",
    "fit_rating_curve",
]