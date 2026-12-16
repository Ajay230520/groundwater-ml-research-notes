
import pandas as pd
from pathlib import Path

source = Path(
    "04_Processed_Data/AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv"
)

out_dir = Path("04_Processed_Data/CGWB/QC_Review")
out_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(source)

keys = ["latitude", "longitude", "observation_date"]

summary = (
    df.groupby(keys)
    .agg(
        record_count=("water_level_mbgl", "size"),
        unique_readings=("water_level_mbgl", "nunique"),
        readings=("water_level_mbgl",
                  lambda x: " | ".join(map(str, x.tolist()))),
        villages=("village_name",
                  lambda x: " | ".join(x.astype(str).unique())),
        sources=("source_pdf",
                 lambda x: " | ".join(x.astype(str).unique()))
    )
    .reset_index()
)

summary = summary[summary["record_count"] > 1].copy()

summary["qc_status"] = summary["unique_readings"].apply(
    lambda n: "REPEATED_SAME_READING" if n == 1
    else "CONFLICTING_READINGS"
)

summary.to_csv(
    out_dir / "AQUAVISTA_duplicate_classification.csv",
    index=False
)

print("COORDINATE/DATE CLASSIFICATION")
print(summary["qc_status"].value_counts().to_string())
print("\nTotal repeated coordinate/date groups:", len(summary))
print("Total affected coordinate/date rows:", summary.record_count.sum())
print("\nSaved:", out_dir / "AQUAVISTA_duplicate_classification.csv")
