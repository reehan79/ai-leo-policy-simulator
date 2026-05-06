"""
SGP4 propagation for synthetic populations (non-operational).

Epoch convention for ``Satrec.sgp4init`` matches python-sgp4 / TLE practice:
``epoch`` is (Julian date including fraction) minus 2433281.5 days — see
``sgp4.io`` twoline path: ``satrec.jdsatepoch - 2433281.5`` combined with
the epoch day fraction.
"""

from __future__ import annotations

from datetime import timezone
from typing import Any, List, Mapping

import numpy as np
import pandas as pd
from sgp4.api import Satrec, WGS72
from sgp4.conveniences import jday_datetime

from population import EARTH_RADIUS_KM
from time_utils import parse_utc

JD_EPOCH_OFFSET = 2433281.5  # days; sgp4init epoch = JD_total - this


def _format_ts_utc(ts) -> str:
    u = ts.astimezone(timezone.utc)
    return u.isoformat().replace("+00:00", "Z")


def _mean_motion_rev_per_day_to_rad_per_min(mm_rev_per_day: float) -> float:
    n_rad_s = float(mm_rev_per_day) * (2.0 * np.pi) / 86400.0
    return n_rad_s * 60.0


def _epoch_from_datetime_utc(dt) -> float:
    jd, fr = jday_datetime(dt)
    return (jd + fr) - JD_EPOCH_OFFSET


def satrec_from_population_row(
    row: pd.Series,
    satnum: int,
    whichconst: int = WGS72,
) -> Satrec:
    """Build an initialized ``Satrec`` from one population row."""
    sat = Satrec()
    inclo = np.radians(float(row["inclination_deg"]))
    nodeo = np.radians(float(row["raan_deg"]))
    argpo = np.radians(float(row["argp_deg"]))
    mo = np.radians(float(row["mean_anomaly_deg"]))
    ecco = float(row["eccentricity"])
    no_kozai = _mean_motion_rev_per_day_to_rad_per_min(
        float(row["mean_motion_rev_per_day"])
    )

    epoch_dt = parse_utc(str(row["epoch_utc"]))
    epoch = _epoch_from_datetime_utc(epoch_dt)

    # opsmode 'i' = improved mode (matches python-sgp4 tests)
    sat.sgp4init(
        whichconst,
        "i",
        satnum,
        epoch,
        0.0,  # bstar
        0.0,  # ndot (unused by propagator)
        0.0,  # nddot
        ecco,
        argpo,
        inclo,
        mo,
        no_kozai,
        nodeo,
    )
    return sat


def propagate_population(
    pop_df: pd.DataFrame,
    scenario_name: str,
    time_grid: List,
    config: Mapping[str, Any],
) -> pd.DataFrame:
    """
    Propagate each satellite over ``time_grid``; return tall state DataFrame.

    ``time_grid`` entries must be timezone-aware UTC datetimes.
    """
    _ = config  # reserved for future filters / options
    rows: list[dict[str, Any]] = []

    for si, (_, prow) in enumerate(pop_df.iterrows()):
        satnum = si + 1
        sat = satrec_from_population_row(prow, satnum=satnum)
        for step_index, ts in enumerate(time_grid):
            jd, fr = jday_datetime(ts)
            err, r, v = sat.sgp4(jd, fr)
            if err != 0 or r is None or v is None:
                rows.append(
                    {
                        "scenario_name": scenario_name,
                        "satellite_id": prow["satellite_id"],
                        "satellite_name": prow["satellite_name"],
                        "operator": prow["operator"],
                        "timestamp_utc": _format_ts_utc(ts),
                        "step_index": step_index,
                        "x_km": np.nan,
                        "y_km": np.nan,
                        "z_km": np.nan,
                        "vx_km_s": np.nan,
                        "vy_km_s": np.nan,
                        "vz_km_s": np.nan,
                        "altitude_km": np.nan,
                        "sgp4_error": int(err),
                    }
                )
                continue

            x, y, z = r
            vx, vy, vz = v
            rmag = float(np.sqrt(x * x + y * y + z * z))
            alt_km = rmag - EARTH_RADIUS_KM
            rows.append(
                {
                    "scenario_name": scenario_name,
                    "satellite_id": prow["satellite_id"],
                    "satellite_name": prow["satellite_name"],
                    "operator": prow["operator"],
                    "timestamp_utc": _format_ts_utc(ts),
                    "step_index": step_index,
                    "x_km": float(x),
                    "y_km": float(y),
                    "z_km": float(z),
                    "vx_km_s": float(vx),
                    "vy_km_s": float(vy),
                    "vz_km_s": float(vz),
                    "altitude_km": alt_km,
                    "sgp4_error": int(err),
                }
            )

    return pd.DataFrame(rows)
