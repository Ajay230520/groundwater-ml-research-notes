
import pandas as pd
from pathlib import Path

CGWB = Path(
    "04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_standardized_working.csv"
)

RAINFALL = Path(
    "04_Processed_Data/Rainfall/AQUAVISTA_IMD_Vadodara_daily_rainfall_2010_2025.csv"
)

OUTPUT = Path(
    "04_Processed_Data/AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv"
)

gw = pd.read_csv(CGWB, parse_dates=["observation_date"])
rain = pd.read_csv(RAINFALL, parse_dates=["date"])

# Retain only actual CGWB observations within rainfall coverage.
gw = gw[
    gw["observation_date"].between("2010-01-01", "2025-12-31")
].copy()
source_observation_count = len(gw)

# Aggregate grid rainfall once per unique IMD cell.
grid_key = ["grid_latitude", "grid_longitude", "date"]
grid_value_counts = rain.groupby(grid_key)["rainfall_mm"].nunique(dropna=False)
if grid_value_counts.gt(1).any():
    raise ValueError("Conflicting rainfall values found for an IMD grid cell/date.")

grid = (
    rain.groupby(grid_key, as_index=False)["rainfall_mm"].first()
)

grid = grid.sort_values(
    ["grid_latitude", "grid_longitude", "date"]
)

# Build antecedent rainfall features ending on t-1.
feature_frames = []

for (lat, lon), group in grid.groupby(
    ["grid_latitude", "grid_longitude"]
):
    group = group.sort_values("date").set_index("date")

    features = pd.DataFrame(index=group.index)

    for days in [7, 30, 60, 90]:
        features[f"rainfall_{days}d_prior_mm"] = (
            group["rainfall_mm"]
            .rolling(days, min_periods=days)
            .sum()
            .shift(1)
        )

    features["grid_latitude"] = lat
    features["grid_longitude"] = lon

    feature_frames.append(features.reset_index())

rain_features = pd.concat(feature_frames, ignore_index=True)
if rain_features.duplicated(
    ["grid_latitude", "grid_longitude", "date"]
).any():
    raise ValueError("Rainfall feature table has duplicate grid cell/date keys.")

# Match each groundwater observation to its nearest IMD cell.
location_map = rain[
    ["well_latitude", "well_longitude",
     "grid_latitude", "grid_longitude"]
].drop_duplicates()
if location_map.duplicated(["well_latitude", "well_longitude"]).any():
    raise ValueError("A groundwater coordinate maps to multiple IMD grid cells.")

gw = gw.merge(
    location_map,
    on=["well_latitude", "well_longitude"],
    how="left",
    validate="many_to_one",
) if {"well_latitude", "well_longitude"}.issubset(gw.columns) else gw

# The CGWB CSV uses latitude/longitude, while rainfall mapping uses
# the same well coordinates. Add the grid mapping explicitly.
if "grid_latitude" not in gw.columns:
    gw = gw.merge(
        rain[
            ["well_latitude", "well_longitude",
             "grid_latitude", "grid_longitude"]
        ].drop_duplicates(),
        left_on=["latitude", "longitude"],
        right_on=["well_latitude", "well_longitude"],
        how="left",
        validate="many_to_one",
    )

if len(gw) != source_observation_count:
    raise ValueError("Rainfall location mapping changed the groundwater row count.")
if gw[["grid_latitude", "grid_longitude"]].isna().any(axis=1).any():
    raise ValueError("At least one groundwater observation has no IMD grid mapping.")

merged_row_count = len(gw)
gw = gw.merge(
    rain_features,
    left_on=["grid_latitude", "grid_longitude", "observation_date"],
    right_on=["grid_latitude", "grid_longitude", "date"],
    how="left",
    validate="many_to_one",
)
if len(gw) != merged_row_count:
    raise ValueError("Rainfall feature join changed the groundwater row count.")

gw.drop(columns=["date"], errors="ignore", inplace=True)

gw.to_csv(OUTPUT, index=False)

print("CGWB–IMD DATASET CREATED")
print("Rows:", len(gw))
print("Date range:", gw["observation_date"].min(),
      "to", gw["observation_date"].max())
print("Rainfall feature availability:")
for col in [
    "rainfall_7d_prior_mm",
    "rainfall_30d_prior_mm",
    "rainfall_60d_prior_mm",
    "rainfall_90d_prior_mm"
]:
    print(col, "missing:", gw[col].isna().sum())

print("Saved:", OUTPUT)
