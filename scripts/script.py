
from pathlib import Path
import xarray as xr
import pandas as pd

folder = Path("03_Raw_Data/Rainfall/IMD")
results = []

for year in range(2010, 2026):
    file = folder / f"RF25_ind{year}_rfp25.nc"

    if not file.exists():
        results.append({
            "year": year,
            "status": "MISSING"
        })
        continue

    try:
        with xr.open_dataset(file) as ds:
            rainfall = ds["RAINFALL"]

            results.append({
                "year": year,
                "status": "READABLE",
                "records": rainfall.sizes.get("TIME"),
                "latitude_points": rainfall.sizes.get("LATITUDE"),
                "longitude_points": rainfall.sizes.get("LONGITUDE"),
                "unit": rainfall.attrs.get("units", "Check metadata"),
                "dimensions": str(rainfall.dims)
            })

    except Exception as error:
        results.append({
            "year": year,
            "status": f"ERROR: {error}"
        })

report = pd.DataFrame(results)

output = Path("04_Processed_Data/Rainfall")
output.mkdir(parents=True, exist_ok=True)

report.to_csv(output / "imd_annual_file_audit.csv", index=False)

print(report.to_string(index=False))
print("\nAudit saved to:", output / "imd_annual_file_audit.csv")
