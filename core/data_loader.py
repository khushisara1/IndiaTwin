import numpy as np
import xarray as xr
import calendar
from pathlib import Path

# ── IMD Grid Specifications ───────────────────────────────────────────────────
RAIN_ROWS, RAIN_COLS = 135, 129          # 0.25° rainfall grid
TMAX_ROWS, TMAX_COLS = 31,  31           # 1.0°  max-temp grid
TMIN_ROWS, TMIN_COLS = 31,  31           # 1.0°  min-temp grid

# Use linspace to guarantee exact lengths regardless of float rounding
LAT_RAIN = np.round(np.linspace(6.5,  38.5, RAIN_ROWS), 2)   # 135 lats
LON_RAIN = np.round(np.linspace(66.5, 100.0, RAIN_COLS), 2)   # 129 lons
LAT_TEMP = np.round(np.linspace(7.5,  37.5, TMAX_ROWS), 1)    # 31 lats
LON_TEMP = np.round(np.linspace(67.5, 97.5, TMAX_COLS), 1)    # 31 lons

MISSING = -999.0

_GRID_CONFIG = {
    "rainfall": (RAIN_ROWS, RAIN_COLS, LAT_RAIN, LON_RAIN),
    "tmax":     (TMAX_ROWS, TMAX_COLS, LAT_TEMP, LON_TEMP),
    "tmin":     (TMIN_ROWS, TMIN_COLS, LAT_TEMP, LON_TEMP),
}


def _date_range(year):
    """Return daily np.datetime64 array for the full calendar year."""
    start = np.datetime64(f"{year}-01-01", "D")
    n_days = 366 if calendar.isleap(year) else 365
    return start + np.arange(n_days)


def _read_yearly_grd(filepath, rows, cols, year):
    """
    Read one IMD yearly .grd file.

    IMD stores ALL daily grids concatenated in a single flat binary:
        [day1_grid | day2_grid | ... | day365/366_grid]
    Each grid is (rows × cols) float32 values, big-endian.

    Returns ndarray of shape (n_days, rows, cols) with NaN for missing.
    """
    n_days   = 366 if calendar.isleap(year) else 365
    expected = n_days * rows * cols
    filepath = Path(filepath)

    # Try big-endian first (standard IMD), fall back to little-endian
    raw = np.fromfile(filepath, dtype=">f4")
    if raw.size != expected:
        raw = np.fromfile(filepath, dtype="<f4")

    if raw.size != expected:
        raise ValueError(
            f"'{filepath.name}' has {raw.size} float32 values; "
            f"expected {expected} ({n_days} days × {rows}×{cols} grid).\n"
            "Check that the file is not corrupted or partially downloaded."
        )

    grids = raw.reshape(n_days, rows, cols)
    return np.where(grids <= MISSING, np.nan, grids)


# ── Public API ────────────────────────────────────────────────────────────────

def read_imd_rainfall(filepath, year):
    """
    Read a yearly IMD rainfall .grd file.

    Parameters
    ----------
    filepath : str | Path   e.g. 'data/raw/rainfall/Rainfall_ind2022_rfp25.grd'
    year     : int

    Returns
    -------
    xr.DataArray  shape (365 or 366, 135, 129)  dims=(time, lat, lon)
                  units: mm/day
    """
    grids = _read_yearly_grd(filepath, RAIN_ROWS, RAIN_COLS, year)
    return xr.DataArray(
        grids,
        coords={"time": _date_range(year),
                "lat":  LAT_RAIN,
                "lon":  LON_RAIN},
        dims=["time", "lat", "lon"],
        name="rainfall",
        attrs={"units": "mm/day",
               "source": "IMD 0.25° gridded rainfall",
               "missing_value": MISSING}
    )


def read_imd_temperature(filepath, year, variable="tmax"):
    """
    Read a yearly IMD temperature .grd file.

    Parameters
    ----------
    filepath : str | Path
    year     : int
    variable : 'tmax' or 'tmin'

    Returns
    -------
    xr.DataArray  shape (365 or 366, 31, 31)  dims=(time, lat, lon)
                  units: °C
    """
    if variable not in ("tmax", "tmin"):
        raise ValueError("variable must be 'tmax' or 'tmin'")
    rows, cols, lats, lons = _GRID_CONFIG[variable]
    grids = _read_yearly_grd(filepath, rows, cols, year)
    return xr.DataArray(
        grids,
        coords={"time": _date_range(year),
                "lat":  lats,
                "lon":  lons},
        dims=["time", "lat", "lon"],
        name=variable,
        attrs={"units": "°C",
               "source": f"IMD 1.0° gridded {variable}",
               "missing_value": MISSING}
    )


def load_year(data_dir, year, variable="rainfall"):
    """
    Load one year of IMD data from a folder containing yearly .grd files.

    Scans `data_dir` for any file matching *{year}*.grd (case-insensitive).
    Works with the standard IMD naming scheme:
        Rainfall_ind2022_rfp25.grd
        Maxtemp_MaxT_2022.GRD
        Mintemp_MinT_2022.GRD

    Parameters
    ----------
    data_dir : str | Path
    year     : int
    variable : 'rainfall' | 'tmax' | 'tmin'

    Returns
    -------
    xr.DataArray with dims (time, lat, lon)
    """
    folder  = Path(data_dir)
    matches = sorted(folder.glob(f"*{year}*.grd")) + \
              sorted(folder.glob(f"*{year}*.GRD"))

    if not matches:
        raise FileNotFoundError(
            f"No .grd file for year {year} in '{folder}'.\n"
            f"Expected a file like 'Rainfall_ind{year}_rfp25.grd'.\n"
            f"Files present: {[f.name for f in folder.iterdir()]}"
        )
    if len(matches) > 1:
        print(f"[WARNING] Multiple .grd files found for {year}: "
              f"{[m.name for m in matches]}. Using first.")

    filepath = matches[0]
    print(f"[load_year] {variable} {year} → {filepath.name}")

    if variable == "rainfall":
        return read_imd_rainfall(filepath, year)
    return read_imd_temperature(filepath, year, variable)


def load_multi_year(data_dir, years, variable="rainfall"):
    """
    Load and concatenate multiple years into one DataArray.

    Parameters
    ----------
    data_dir : str | Path
    years    : list[int]   e.g. [2020, 2021, 2022, 2023]
    variable : 'rainfall' | 'tmax' | 'tmin'

    Returns
    -------
    xr.DataArray  shape (total_days, lat, lon)
    """
    arrays   = [load_year(data_dir, y, variable) for y in years]
    combined = xr.concat(arrays, dim="time")
    print(f"[load_multi_year] {variable}: shape={combined.shape}, "
          f"time={str(combined.time.values[0])[:10]} → "
          f"{str(combined.time.values[-1])[:10]}")
    return combined