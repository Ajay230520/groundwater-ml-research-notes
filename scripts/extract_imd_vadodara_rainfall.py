
import xarray as xr
import pandas as pd
import numpy as np
from pathlib import Path

BASE = Path(".")
NC_DIR = BASE / "03_Raw_Data/Rainfall/IMD"
CGWB_FILE = BASE / "04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_standardized_working.csv"
OUT_DIR = BASE / "04_Processed_Data/Rainfall"

OUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CGWB_FILE)
locations = df[["latitude", "longitude"]].drop_duplicates()

daily_parts = []

for nc_file in sorted(NC_DIR.glob("RF25_ind*_rfp25.nc")):
    print(f"Processing {nc_file.name}")

    with xr.open_dataset(nc_file) as ds:
        rain = ds["RAINFALL"]

        for _, loc in locations.iterrows():
            point = rain.sel(
                LATITUDE=loc.latitude,
                LONGITUDE=loc.longitude,
                method="nearest"
            )

            series = point.to_series().rename("rainfall_mm")
            part = series.reset_index()

            part["well_latitude"] = loc.latitude
            part["well_longitude"] = loc.longitude
            part["grid_latitude"] = float(point.LATITUDE)
            part["grid_longitude"] = float(point.LONGITUDE)

            daily_parts.append(part)

daily = pd.concat(daily_parts, ignore_index=True)
daily = daily.rename(columns={"TIME": "date"})

daily["date"] = pd.to_datetime(daily["date"])
daily["rainfall_mm"] = pd.to_numeric(
    daily["rainfall_mm"], errors="coerce"
)

daily = daily.sort_values(
    ["well_latitude", "well_longitude", "date"]
)

daily["rainfall_7d_mm"] = (
    daily.groupby(["well_latitude", "well_longitude"])["rainfall_mm"]
    .transform(lambda s: s.rolling(7, min_periods=7).sum())
)

daily["rainfall_30d_mm"] = (
    daily.groupby(["well_latitude", "well_longitude"])["rainfall_mm"]
    .transform(lambda s: s.rolling(30, min_periods=30).sum())
)

daily["rainfall_60d_mm"] = (
    daily.groupby(["well_latitude", "well_longitude"])["rainfall_mm"]
    .transform(lambda s: s.rolling(60, min_periods=60).sum())
)

daily["rainfall_90d_mm"] = (
    daily.groupby(["well_latitude", "well_longitude"])["rainfall_mm"]
    .transform(lambda s: s.rolling(90, min_periods=90).sum())
)

output = OUT_DIR / "AQUAVISTA_IMD_Vadodara_daily_rainfall_2010_2025.csv"
daily.to_csv(output, index=False)

print("\nEXTRACTION COMPLETE")
print("Rows:", len(daily))
print("Locations:", daily[["well_latitude", "well_longitude"]].drop_duplicates().shape[0])
print("Date range:", daily["date"].min(), "to", daily["date"].max())
print("Missing daily rainfall:", daily["rainfall_mm"].isna().sum())
print("Saved:", output)
