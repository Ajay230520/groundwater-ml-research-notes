
import pandas as pd
from pathlib import Path

source = Path(
    "04_Processed_Data/AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv"
)

out = Path("06_Exploratory_Analysis")
out.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(source, parse_dates=["observation_date"])

# Add a provisional coordinate key; it is not a confirmed well identifier.
df["provisional_location_id"] = [
    f"COORD-{lat:.5f}_{lon:.5f}"
    for lat, lon in df[["latitude", "longitude"]].itertuples(index=False, name=None)
]

# Distinguish different readings from repeated identical readings.
keys = ["latitude", "longitude", "observation_date"]
group_status = (
    df.groupby(keys)["water_level_mbgl"]
    .agg(record_count="size", unique_readings="nunique")
    .reset_index()
)
group_status["coordinate_date_status"] = "UNIQUE_COORDINATE_DATE"
group_status.loc[
    group_status["record_count"] > 1, "coordinate_date_status"
] = "REPEATED_SAME_READING"
group_status.loc[
    group_status["unique_readings"] > 1, "coordinate_date_status"
] = "CONFLICTING_COORDINATE_DATE"
df = df.merge(group_status, on=keys, how="left", validate="many_to_one")

df["qc_status"] = df["coordinate_date_status"]
df.loc[
    df["coordinate_date_status"] == "UNIQUE_COORDINATE_DATE", "qc_status"
] = "NO_COORDINATE_DATE_REPEAT"

# Annual coverage by coordinate pair
annual = (
    df.groupby(
        ["latitude", "longitude", df.observation_date.dt.year]
    )
    .agg(
        observation_count=("water_level_mbgl", "size"),
        mean_depth_mbgl=("water_level_mbgl", "mean")
    )
    .reset_index()
    .rename(columns={"observation_date": "year"})
)

# Coordinate-pair coverage summary
coverage = (
    df.groupby(["latitude", "longitude"])
    .agg(
        village=("village_name", "first"),
        first_observation=("observation_date", "min"),
        last_observation=("observation_date", "max"),
        observation_count=("water_level_mbgl", "size"),
        distinct_dates=("observation_date", "nunique"),
        conflicting_rows=("qc_status",
            lambda x: (x == "CONFLICTING_COORDINATE_DATE").sum())
    )
    .reset_index()
)
coverage["provisional_location_id"] = [
    f"COORD-{lat:.5f}_{lon:.5f}"
    for lat, lon in coverage[["latitude", "longitude"]].itertuples(index=False, name=None)
]

df.to_csv(out / "AQUAVISTA_CGWB_2010_2025_QC_tagged.csv", index=False)
annual.to_csv(out / "AQUAVISTA_groundwater_annual_summary.csv", index=False)
coverage.to_csv(out / "AQUAVISTA_location_coverage.csv", index=False)

print("OBSERVATIONS:", len(df))
print("COORDINATE PAIRS:", len(coverage))
print(
    "CONFLICTING COORDINATE/DATE ROWS:",
    (df.qc_status == "CONFLICTING_COORDINATE_DATE").sum()
)

print("\nOBSERVATIONS PER LOCATION:")
print(coverage.observation_count.describe())

print("\nTOP 15 LOCATIONS BY OBSERVATION COUNT:")
print(
    coverage.sort_values("observation_count", ascending=False)
    .head(15).to_string(index=False)
)

print("\nSAVED:")
print(out.resolve())
