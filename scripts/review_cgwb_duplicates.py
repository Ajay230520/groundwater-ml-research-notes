
import pandas as pd
from pathlib import Path

source = Path(
    "04_Processed_Data/AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv"
)

output = Path(
    "04_Processed_Data/CGWB/QC_Review/"
    "AQUAVISTA_2010_2025_coordinate_date_review.csv"
)

df = pd.read_csv(source)

key = ["latitude", "longitude", "observation_date"]

duplicate_mask = df.duplicated(key, keep=False)
duplicates = df[duplicate_mask].copy()

columns = [
    "latitude",
    "longitude",
    "observation_date",
    "village_name",
    "original_village_name",
    "block",
    "water_level_mbgl",
    "source_pdf",
    "raw_extracted_line"
]

columns = [c for c in columns if c in duplicates.columns]

duplicates = duplicates[columns].sort_values(
    ["latitude", "longitude", "observation_date", "source_pdf"]
)
duplicates["review_basis"] = "COORDINATE_DATE_NOT_CONFIRMED_WELL_ID"

duplicates.to_csv(output, index=False)

print("COORDINATE/DATE REVIEW EXPORTED")
print("Repeated coordinate/date rows:", len(duplicates))
print("Repeated coordinate-date groups:",
      duplicates.groupby(key).ngroups)
print("Saved:", output)

print("\nSAMPLE:")
print(duplicates.head(20).to_string(index=False))
