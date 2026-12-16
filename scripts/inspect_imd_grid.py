import xarray as xr
import pandas as pd
import numpy as np
from pathlib import Path

nc_path = Path("03_Raw_Data/Rainfall/IMD/RF25_ind2010_rfp25.nc")
csv_path = Path(
    "04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_standardized_working.csv"
)

ds = xr.open_dataset(nc_path)
df = pd.read_csv(csv_path)

print("TIME INFORMATION:")
print(ds.TIME.values[:5])
print("Time attributes:", ds.TIME.attrs)

rain = ds["RAINFALL"]

print("\nRAINFALL METADATA:")
print(rain.attrs)

locations = (
    df[["latitude", "longitude"]]
    .drop_duplicates()
    .sort_values(["latitude", "longitude"])
)

results = []

for _, loc in locations.iterrows():
    point = rain.sel(
        LATITUDE=loc.latitude,
        LONGITUDE=loc.longitude,
        method="nearest"
    )

    values = point.values
    valid = np.isfinite(values)

    results.append({
        "well_latitude": loc.latitude,
        "well_longitude": loc.longitude,
        "grid_latitude": float(point.LATITUDE),
        "grid_longitude": float(point.LONGITUDE),
        "total_days": len(values),
        "valid_days": int(valid.sum()),
        "missing_days": int((~valid).sum()),
        "minimum_rainfall": float(np.nanmin(values)) if valid.any() else np.nan,
        "maximum_rainfall": float(np.nanmax(values)) if valid.any() else np.nan,
    })

result_df = pd.DataFrame(results)

print("\nVADODARA GRID VALIDATION:")
print(result_df.to_string(index=False))

print("\nSUMMARY:")
print("Unique locations:", len(result_df))
print("Locations with valid data:", (result_df.valid_days > 0).sum())
print("Locations with all days missing:", (result_df.valid_days == 0).sum())

ds.close()