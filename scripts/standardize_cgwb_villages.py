import pandas as pd
from pathlib import Path

source = Path(
    "04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv"
)

output = Path(
    "04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_standardized_working.csv"
)

df = pd.read_csv(source)

# Find the village column
possible_columns = ["village", "village_name", "VILLAGE"]

village_col = next(
    (c for c in possible_columns if c in df.columns),
    None
)

if village_col is None:
    print("Village column not found.")
    print("Available columns:", df.columns.tolist())
    raise SystemExit(1)

# Preserve the original source spelling
df["original_village_name"] = df[village_col]

# Create standardized village name
df["village_name"] = df[village_col].astype("string").str.strip()

aliases = {
    "segwa choukii": "Segwa Chowki",
    "segwa chowki": "Segwa Chowki",
}

df["village_name"] = df["village_name"].apply(
    lambda name: aliases.get(name.casefold(), name)
    if pd.notna(name) else name
)

df.to_csv(output, index=False)

print("Standardization completed.")
print("Original records:", len(df))
print("Output:", output)
print("\nSegwa Chowki records:")
print(
    df[df["village_name"].str.casefold() == "segwa chowki"][
        ["original_village_name", "village_name"]
    ].value_counts()
)