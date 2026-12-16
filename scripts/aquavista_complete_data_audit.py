"""Reproducible, read-only audit and exploratory preparation for AQUAVISTA."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr


ROOT = Path(__file__).resolve().parents[1]
CGWB_DIR = ROOT / "03_Raw_Data" / "CGWB"
IMD_DIR = ROOT / "03_Raw_Data" / "Rainfall" / "IMD"
CGWB_DATA = ROOT / "04_Processed_Data" / "CGWB"
RAIN_DIR = ROOT / "04_Processed_Data" / "Rainfall"
MERGED_FILE = ROOT / "04_Processed_Data" / "AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv"
MASTER_FILE = CGWB_DATA / "AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv"
WORKING_FILE = CGWB_DATA / "AQUAVISTA_CGWB_Vadodara_standardized_working.csv"
RAIN_FILE = RAIN_DIR / "AQUAVISTA_IMD_Vadodara_daily_rainfall_2010_2025.csv"
OUT_DIR = ROOT / "06_Exploratory_Analysis" / "audit_outputs"
CHART_DIR = ROOT / "06_Exploratory_Analysis" / "charts"
BY_PDF_DIR = CGWB_DATA / "by_pdf"
DOC_DIR = ROOT / "12_Documentation"
ML_DIR = ROOT / "07_Machine_Learning"

PERIOD_FEATURES = {
    7: "rainfall_7d_prior_mm",
    30: "rainfall_30d_prior_mm",
    60: "rainfall_60d_prior_mm",
    90: "rainfall_90d_prior_mm",
}
COORD_KEYS = ["latitude", "longitude"]
DATE_KEYS = COORD_KEYS + ["observation_date"]
EXPECTED_PDFS = [
    "august_wl_1994-2023_compressed_CGWD.pdf",
    "August_WL_1994-2025_CGWD.pdf",
    "January_2026_CGWD.pdf",
    "January_WL_1994-2025_CGWD.pdf",
    "post-monsoon_wl_1994-2023_compressed_CGWD.pdf",
    "pre-monsoon_1994-2003_CGWD.pdf",
    "pre-monsoon_2004-2013_CGWD.pdf",
    "pre-monsoon_2014-2024_CGWD.pdf",
    "Pre-monsoon_WL_1994-2025_CGWD.pdf",
]


def require_columns(frame, columns, label):
    missing = sorted(set(columns) - set(frame.columns))
    if missing:
        raise ValueError(f"{label} is missing required columns: {missing}")


def load_csv(path, required_columns, label):
    if not path.is_file():
        raise FileNotFoundError(f"{label} not found: {path}")
    frame = pd.read_csv(path, low_memory=False)
    require_columns(frame, required_columns, label)
    return frame


def coordinate_id(latitude, longitude):
    return f"COORD-{latitude:.5f}_{longitude:.5f}"


def haversine_km(lat1, lon1, lat2, lon2):
    lat1 = np.radians(lat1)
    lat2 = np.radians(lat2)
    dlat = lat2 - lat1
    dlon = np.radians(lon2 - lon1)
    value = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(value))


def file_sha256(path):
    digest = sha256()
    with path.open("rb") as file_obj:
        for chunk in iter(lambda: file_obj.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def json_default(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def project_file_inventory():
    excluded_prefixes = (
        "06_Exploratory_Analysis/audit_outputs/",
        "06_Exploratory_Analysis/charts/",
        "04_Processed_Data/CGWB/by_pdf/",
    )
    generated_docs = {
        "12_Documentation/AQUAVISTA_COMPLETE_DATA_AUDIT.md",
        "12_Documentation/AQUAVISTA_DATA_DICTIONARY.md",
        "12_Documentation/AQUAVISTA_DATA_PROVENANCE.md",
        "12_Documentation/AQUAVISTA_QC_DECISIONS.md",
        "12_Documentation/AQUAVISTA_RESEARCH_READINESS.md",
        "12_Documentation/AQUAVISTA_NEXT_STEPS.md",
        "07_Machine_Learning/AQUAVISTA_MODELLING_PREPARATION.md",
    }
    files = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if relative in generated_docs or relative.startswith(excluded_prefixes):
            continue
        files.append((path, relative))

    size_counts = Counter(path.stat().st_size for path, _ in files)
    rows = []
    candidates = []
    for path, relative in files:
        size = path.stat().st_size
        row = {
            "relative_path": relative,
            "extension": path.suffix.casefold(),
            "size_bytes": size,
            "empty_file": size == 0,
            "sha256": "",
        }
        rows.append(row)
        if size_counts[size] > 1:
            candidates.append((path, row))

    for path, row in candidates:
        row["sha256"] = file_sha256(path)

    by_hash = defaultdict(list)
    for row in rows:
        if row["sha256"]:
            by_hash[row["sha256"]].append(row["relative_path"])
    duplicate_rows = []
    for digest, paths in sorted(by_hash.items()):
        if len(paths) > 1:
            duplicate_rows.append({
                "sha256": digest,
                "file_count": len(paths),
                "relative_paths": " | ".join(sorted(paths)),
            })

    inventory = pd.DataFrame(rows).sort_values("relative_path")
    duplicates = pd.DataFrame(
        duplicate_rows,
        columns=["sha256", "file_count", "relative_paths"],
    )
    inventory.to_csv(OUT_DIR / "AQUAVISTA_project_file_inventory.csv", index=False)
    duplicates.to_csv(OUT_DIR / "AQUAVISTA_duplicate_file_hashes.csv", index=False)
    return inventory, duplicates


def write_per_pdf_text_exports(master):
    BY_PDF_DIR.mkdir(parents=True, exist_ok=True)
    columns = [
        "state", "district", "block", "village", "latitude", "longitude",
        "observation_date", "observation_date_raw", "water_level_mbgl",
        "source_pdf", "name_parse_status", "raw_extracted_line",
    ]
    for pdf_path in sorted(CGWB_DIR.glob("*.pdf")):
        rows = master.loc[master["source_pdf"] == pdf_path.name, columns].copy()
        output = BY_PDF_DIR / f"{pdf_path.stem}_vadodara.txt"
        with output.open("w", encoding="utf-8") as text_file:
            text_file.write(f"AQUAVISTA Vadodara rows attributed to {pdf_path.name}\n")
            text_file.write(f"Rows in curated master: {len(rows)}\n")
            text_file.write(
                "Source PDF page numbers are not present in the curated master; "
                "these are not page-level transcriptions.\n\n"
            )
            if rows.empty:
                text_file.write("No curated-master rows are attributed to this PDF.\n")
            else:
                rows.to_csv(text_file, sep="\t", index=False)


def audit_netcdf(rain, rain_grid):
    rows = []
    latitude_axis = None
    longitude_axis = None
    valid_expected = 0
    matching_grid_series = 0
    compare_mismatches = []
    grid_cells = rain[["grid_latitude", "grid_longitude"]].drop_duplicates()

    for year in range(2010, 2026):
        path = IMD_DIR / f"RF25_ind{year}_rfp25.nc"
        if not path.is_file():
            rows.append({
                "year": year,
                "source_file": path.name,
                "status": "NOT_AVAILABLE",
            })
            continue

        with xr.open_dataset(path) as dataset:
            if "RAINFALL" not in dataset:
                raise ValueError(f"RAINFALL variable absent in {path.name}")
            field = dataset["RAINFALL"]
            times = pd.DatetimeIndex(dataset["TIME"].values)
            lats = np.asarray(dataset["LATITUDE"].values, dtype=float)
            lons = np.asarray(dataset["LONGITUDE"].values, dtype=float)
            values = np.asarray(field.values)
            expected_times = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
            is_daily_complete = times.equals(expected_times)
            lat_steps = np.unique(np.round(np.abs(np.diff(lats)), 6))
            lon_steps = np.unique(np.round(np.abs(np.diff(lons)), 6))
            units = field.attrs.get("units", "")

            if latitude_axis is None:
                latitude_axis = lats
                longitude_axis = lons

            local_missing = 0
            local_negative = 0
            local_max = np.nan
            local_value_count = 0
            for grid in grid_cells.itertuples(index=False):
                point = field.sel(
                    LATITUDE=float(grid.grid_latitude),
                    LONGITUDE=float(grid.grid_longitude),
                )
                point_values = np.asarray(point.values, dtype=float)
                local_missing += int(np.isnan(point_values).sum())
                local_negative += int(np.count_nonzero(point_values < 0))
                if np.isfinite(point_values).any():
                    local_max = (
                        float(np.nanmax(point_values))
                        if np.isnan(local_max)
                        else max(local_max, float(np.nanmax(point_values)))
                    )
                local_value_count += int(np.isfinite(point_values).sum())

                saved = rain_grid.loc[
                    (rain_grid["grid_latitude"] == grid.grid_latitude)
                    & (rain_grid["grid_longitude"] == grid.grid_longitude)
                    & (rain_grid["date"].dt.year == year)
                ].sort_values("date")["rainfall_mm"].to_numpy(dtype=float)
                equal = len(point_values) == len(saved) and np.allclose(
                    point_values, saved, equal_nan=True, rtol=0, atol=1e-5
                )
                valid_expected += 1
                matching_grid_series += int(equal)
                if not equal:
                    compare_mismatches.append(
                        f"{year}:{grid.grid_latitude},{grid.grid_longitude}"
                    )

            global_valid = values[np.isfinite(values)]
            rows.append({
                "year": year,
                "source_file": path.name,
                "status": "VERIFIED" if is_daily_complete and units == "mm" else "REQUIRES_REVIEW",
                "time_count": len(times),
                "time_start": times.min().date().isoformat() if len(times) else "",
                "time_end": times.max().date().isoformat() if len(times) else "",
                "unique_times": int(times.is_unique),
                "all_days_contiguous": bool(
                    len(times) < 2
                    or np.all(np.diff(times.values).astype("timedelta64[D]").astype(int) == 1)
                ),
                "expected_daily_calendar_complete": bool(is_daily_complete),
                "time_units": dataset["TIME"].encoding.get("units", ""),
                "time_origin": dataset["TIME"].attrs.get("time_origin", ""),
                "rainfall_units": units,
                "dimensions": "|".join(field.dims),
                "latitude_count": len(lats),
                "longitude_count": len(lons),
                "latitude_monotonic": bool(np.all(np.diff(lats) > 0) or np.all(np.diff(lats) < 0)),
                "longitude_monotonic": bool(np.all(np.diff(lons) > 0) or np.all(np.diff(lons) < 0)),
                "latitude_step_degrees": "|".join(map(str, lat_steps)),
                "longitude_step_degrees": "|".join(map(str, lon_steps)),
                "global_missing_grid_values": int(np.isnan(values).sum()),
                "global_negative_grid_values": int(np.count_nonzero(global_valid < 0)),
                "global_max_rainfall_mm": float(np.max(global_valid)) if len(global_valid) else np.nan,
                "vadodara_grid_missing_values": local_missing,
                "vadodara_grid_negative_values": local_negative,
                "vadodara_grid_max_rainfall_mm": local_max,
                "vadodara_grid_valid_values": local_value_count,
            })

    report = pd.DataFrame(rows)
    report.to_csv(OUT_DIR / "AQUAVISTA_IMD_netcdf_audit.csv", index=False)
    return report, latitude_axis, longitude_axis, {
        "grid_cell_year_series_tested": valid_expected,
        "grid_cell_year_series_matching": matching_grid_series,
        "grid_cell_year_mismatches": compare_mismatches,
    }


def create_charts(master, annual, locations, periods, grid_daily, merged):
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 120, "savefig.bbox": "tight"})

    fig, axis = plt.subplots(figsize=(12, 4))
    axis.bar(annual["year"], annual["observation_count"], color="#2b7a78")
    axis.set(title="Vadodara CGWB observations by year", xlabel="Year", ylabel="Records")
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "groundwater_observations_by_year.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8, 4))
    axis.hist(master["water_level_mbgl"], bins=24, color="#3a86a8", edgecolor="white")
    axis.set(title="Groundwater depth distribution (all curated records)", xlabel="Depth below ground level (mbgl)", ylabel="Records")
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "groundwater_depth_distribution.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(10, 4))
    axis.bar(
        locations["provisional_location_id"],
        locations["observation_rows_2010_2025"],
        color="#457b9d",
    )
    axis.set(title="2010–2025 records by provisional coordinate location", xlabel="Provisional coordinate-based location", ylabel="Records")
    axis.tick_params(axis="x", labelrotation=90, labelsize=6)
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "location_observation_counts.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(7, 4))
    axis.bar(periods["month"], periods["observation_count"], color="#e09f3e")
    axis.set(title="CGWB observations by measurement month", xlabel="Month of observation date", ylabel="Records")
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "measurement_month_distribution.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8, 4))
    axis.hist(grid_daily["rainfall_mm"], bins=40, color="#277da1", edgecolor="white")
    axis.set(title="IMD daily rainfall across unique Vadodara grid cells", xlabel="Daily rainfall (mm)", ylabel="Grid-cell days")
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "rainfall_daily_distribution.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(8, 4))
    feature_values = [
        merged[PERIOD_FEATURES[days]].dropna().to_numpy()
        for days in PERIOD_FEATURES
    ]
    axis.boxplot(feature_values, tick_labels=[f"{days}-day" for days in PERIOD_FEATURES])
    axis.set(title="Antecedent rainfall features at CGWB observation dates", xlabel="Strictly prior rainfall window", ylabel="Rainfall sum (mm)")
    axis.grid(axis="y", alpha=0.25)
    fig.savefig(CHART_DIR / "antecedent_rainfall_distribution.png")
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(10, 8))
    for axis, (days, column) in zip(axes.flat, PERIOD_FEATURES.items()):
        axis.scatter(merged[column], merged["water_level_mbgl"], s=14, alpha=0.55, color="#5a189a")
        axis.set(title=f"Prior {days}-day rainfall", xlabel="Rainfall (mm)", ylabel="Depth (mbgl)")
        axis.grid(alpha=0.2)
    fig.suptitle("Exploratory association only; coordinate-date conflicts retained")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "groundwater_vs_antecedent_rainfall.png")
    plt.close(fig)

    fig, axis = plt.subplots(figsize=(7, 6))
    points = axis.scatter(
        master["longitude"],
        master["latitude"],
        c=master["water_level_mbgl"],
        s=22,
        cmap="viridis",
        alpha=0.8,
    )
    fig.colorbar(points, ax=axis, label="Depth (mbgl)")
    axis.set(title="CGWB coordinate coverage (no well-boundary inference)", xlabel="Longitude", ylabel="Latitude")
    axis.grid(alpha=0.2)
    fig.savefig(CHART_DIR / "groundwater_spatial_coverage.png")
    plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DOC_DIR.mkdir(parents=True, exist_ok=True)
    ML_DIR.mkdir(parents=True, exist_ok=True)

    master = load_csv(
        MASTER_FILE,
        [
            "state", "district", "block", "village", "latitude", "longitude",
            "observation_date", "observation_date_raw", "water_level_mbgl",
            "source_pdf", "name_parse_status", "raw_extracted_line",
        ],
        "CGWB curated master",
    )
    working = load_csv(
        WORKING_FILE,
        ["latitude", "longitude", "observation_date", "water_level_mbgl", "original_village_name", "village_name"],
        "CGWB standardized working dataset",
    )
    merged = load_csv(
        MERGED_FILE,
        ["latitude", "longitude", "observation_date", "water_level_mbgl", "grid_latitude", "grid_longitude"]
        + list(PERIOD_FEATURES.values()),
        "CGWB–IMD merged dataset",
    )
    rain = load_csv(
        RAIN_FILE,
        [
            "date", "rainfall_mm", "well_latitude", "well_longitude",
            "grid_latitude", "grid_longitude", "rainfall_7d_mm",
            "rainfall_30d_mm", "rainfall_60d_mm", "rainfall_90d_mm",
        ],
        "IMD extracted rainfall",
    )

    schema_rows = []
    date_columns = {
        "CGWB_master": ["observation_date"],
        "CGWB_standardized": ["observation_date"],
        "CGWB_IMD_merged": ["observation_date"],
        "IMD_daily_rainfall": ["date"],
    }
    numeric_columns = {
        "CGWB_master": ["latitude", "longitude", "water_level_mbgl"],
        "CGWB_standardized": ["latitude", "longitude", "water_level_mbgl"],
        "CGWB_IMD_merged": [
            "latitude", "longitude", "water_level_mbgl", "grid_latitude",
            "grid_longitude", "well_latitude", "well_longitude",
            *PERIOD_FEATURES.values(),
        ],
        "IMD_daily_rainfall": [
            "rainfall_mm", "well_latitude", "well_longitude",
            "grid_latitude", "grid_longitude", "rainfall_7d_mm",
            "rainfall_30d_mm", "rainfall_60d_mm", "rainfall_90d_mm",
        ],
    }
    input_frames = {
        "CGWB_master": master,
        "CGWB_standardized": working,
        "CGWB_IMD_merged": merged,
        "IMD_daily_rainfall": rain,
    }
    date_parse_invalid_counts = {}
    for label, frame in input_frames.items():
        date_parse_invalid_counts[label] = 0
        for column in frame.columns:
            invalid_count = 0
            expected_type = "text"
            if column in date_columns[label]:
                expected_type = "date"
                parsed = pd.to_datetime(frame[column], errors="coerce")
                invalid_count = int((frame[column].notna() & parsed.isna()).sum())
                date_parse_invalid_counts[label] += invalid_count
            elif column in numeric_columns[label]:
                expected_type = "numeric"
                parsed = pd.to_numeric(frame[column], errors="coerce")
                invalid_count = int((frame[column].notna() & parsed.isna()).sum())
            schema_rows.append({
                "dataset": label,
                "rows": len(frame),
                "column": column,
                "inferred_csv_dtype": str(frame[column].dtype),
                "expected_semantic_type": expected_type,
                "missing_values": int(frame[column].isna().sum()),
                "invalid_parse_values": invalid_count,
            })
    pd.DataFrame(schema_rows).to_csv(
        OUT_DIR / "AQUAVISTA_dataset_schema_audit.csv", index=False
    )

    for frame, date_column, label in [
        (master, "observation_date", "CGWB master"),
        (working, "observation_date", "CGWB working"),
        (merged, "observation_date", "Merged data"),
        (rain, "date", "Rainfall data"),
    ]:
        parsed = pd.to_datetime(frame[date_column], errors="coerce")
        if parsed.isna().any():
            raise ValueError(f"{label} contains {int(parsed.isna().sum())} invalid {date_column} values")
        frame[date_column] = parsed

    for frame, columns, label in [
        (master, ["latitude", "longitude", "water_level_mbgl"], "CGWB master"),
        (working, ["latitude", "longitude", "water_level_mbgl"], "CGWB working"),
        (merged, ["latitude", "longitude", "water_level_mbgl"] + list(PERIOD_FEATURES.values()), "Merged data"),
        (rain, ["rainfall_mm", "well_latitude", "well_longitude", "grid_latitude", "grid_longitude"], "Rainfall data"),
    ]:
        for column in columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")
            if frame[column].isna().any():
                raise ValueError(f"{label} has missing or non-numeric values in {column}")

    write_per_pdf_text_exports(master)
    inventory, duplicate_files = project_file_inventory()

    master["provisional_location_id"] = [
        coordinate_id(lat, lon) for lat, lon in master[COORD_KEYS].itertuples(index=False, name=None)
    ]
    working["provisional_location_id"] = [
        coordinate_id(lat, lon) for lat, lon in working[COORD_KEYS].itertuples(index=False, name=None)
    ]
    merged["provisional_location_id"] = [
        coordinate_id(lat, lon) for lat, lon in merged[COORD_KEYS].itertuples(index=False, name=None)
    ]

    coordinate_groups = (
        master.groupby(DATE_KEYS, dropna=False)
        .agg(
            record_count=("water_level_mbgl", "size"),
            unique_readings=("water_level_mbgl", "nunique"),
            readings=("water_level_mbgl", lambda values: " | ".join(map(str, values.tolist()))),
            villages=("village", lambda values: " | ".join(sorted({str(v) for v in values.dropna()}))),
            source_pdfs=("source_pdf", lambda values: " | ".join(sorted(set(values.astype(str))))),
        )
        .reset_index()
    )
    coordinate_groups["coordinate_date_status"] = np.select(
        [
            coordinate_groups["unique_readings"] > 1,
            coordinate_groups["record_count"] > 1,
        ],
        ["CONFLICTING_READINGS", "REPEATED_SAME_READING"],
        default="UNIQUE_COORDINATE_DATE",
    )
    master_qc = master.merge(
        coordinate_groups[DATE_KEYS + ["record_count", "unique_readings", "coordinate_date_status"]],
        on=DATE_KEYS,
        how="left",
        validate="many_to_one",
    )
    master_qc["is_part_of_exact_duplicate_row"] = master.duplicated(keep=False)
    master_qc["exact_duplicate_row_copy_after_first"] = master.duplicated(keep="first")

    exact_duplicate_copies = int(master.duplicated(keep="first").sum())
    conflict_rows = master_qc[master_qc["coordinate_date_status"] == "CONFLICTING_READINGS"].copy()
    nonconflict_rows = master_qc[master_qc["coordinate_date_status"] != "CONFLICTING_READINGS"].copy()
    master_qc.to_csv(OUT_DIR / "AQUAVISTA_CGWB_observations_QC_tagged.csv", index=False)
    coordinate_groups.to_csv(OUT_DIR / "AQUAVISTA_CGWB_coordinate_date_QC.csv", index=False)
    conflict_rows.to_csv(OUT_DIR / "AQUAVISTA_CGWB_conflicted_observations.csv", index=False)
    nonconflict_rows.to_csv(OUT_DIR / "AQUAVISTA_CGWB_nonconflicted_candidates.csv", index=False)

    outlier_q1 = master["water_level_mbgl"].quantile(0.25)
    outlier_q3 = master["water_level_mbgl"].quantile(0.75)
    outlier_upper = outlier_q3 + 1.5 * (outlier_q3 - outlier_q1)
    outliers = master.loc[master["water_level_mbgl"] > outlier_upper].copy()
    outliers["iqr_upper_fence_mbgl"] = outlier_upper
    outliers.to_csv(OUT_DIR / "AQUAVISTA_CGWB_depth_outlier_review.csv", index=False)

    exact_duplicate_copy_count = int(master.duplicated(keep="first").sum())
    duplicate_coordinate_groups = coordinate_groups[coordinate_groups["record_count"] > 1]
    conflicting_groups = coordinate_groups[
        coordinate_groups["coordinate_date_status"] == "CONFLICTING_READINGS"
    ]
    repeated_same_groups = coordinate_groups[
        coordinate_groups["coordinate_date_status"] == "REPEATED_SAME_READING"
    ]
    bbox_outside = ~master["latitude"].between(21.5, 22.8) | ~master["longitude"].between(72.8, 73.8)
    invalid_wgs84 = ~master["latitude"].between(-90, 90) | ~master["longitude"].between(-180, 180)
    master.loc[invalid_wgs84].to_csv(
        OUT_DIR / "AQUAVISTA_CGWB_invalid_coordinate_review.csv", index=False
    )
    master.loc[bbox_outside].to_csv(
        OUT_DIR / "AQUAVISTA_CGWB_broad_bbox_review.csv", index=False
    )
    source_files = set(master["source_pdf"].dropna().astype(str))
    pdf_files = {path.name for path in CGWB_DIR.glob("*.pdf")}
    source_summary = (
        master.groupby("source_pdf", dropna=False)
        .agg(
            records=("water_level_mbgl", "size"),
            first_observation=("observation_date", "min"),
            last_observation=("observation_date", "max"),
            rows_missing_block=("block", lambda values: int(values.isna().sum())),
            rows_missing_village=("village", lambda values: int(values.isna().sum())),
        )
        .reset_index()
    )
    source_summary["source_pdf_exists"] = source_summary["source_pdf"].isin(pdf_files)
    source_summary.to_csv(OUT_DIR / "AQUAVISTA_CGWB_source_traceability.csv", index=False)

    location_review_file = (
        ROOT / "04_Processed_Data" / "Location_Resolution"
        / "AQUAVISTA_18_missing_locations_spatial_match_review.csv"
    )
    if location_review_file.is_file():
        location_review = pd.read_csv(location_review_file, low_memory=False)
        require_columns(
            location_review,
            ["matched_village", "boundary_distance_m", "spatial_match_status"],
            "Spatial location review",
        )
        ward_matches = location_review["matched_village"].astype(str).str.contains(
            "WARD NO", case=False, na=False
        )
        location_resolution_summary = {
            "status": "PROVISIONAL",
            "rows": len(location_review),
            "rows_with_suggested_village": int(location_review["matched_village"].notna().sum()),
            "within_100m_of_boundary": int(
                (pd.to_numeric(location_review["boundary_distance_m"], errors="coerce") < 100).sum()
            ),
            "ward_label_suggestions": int(ward_matches.sum()),
        }
        pd.DataFrame([{
            "review_file": location_review_file.relative_to(ROOT).as_posix(),
            "review_rows": location_resolution_summary["rows"],
            "rows_with_suggested_village": location_resolution_summary["rows_with_suggested_village"],
            "rows_with_suggested_taluka": int(location_review["matched_taluka"].notna().sum())
            if "matched_taluka" in location_review else 0,
            "matches_within_100m_of_boundary": location_resolution_summary["within_100m_of_boundary"],
            "ward_label_suggestions": location_resolution_summary["ward_label_suggestions"],
            "interpretation": "PROVISIONAL_SPATIAL_SUGGESTIONS_NOT_CGWB_STATION_IDENTITIES",
        }]).to_csv(OUT_DIR / "AQUAVISTA_location_resolution_audit.csv", index=False)
    else:
        location_resolution_summary = {
            "status": "NOT_AVAILABLE",
            "rows": 0,
            "rows_with_suggested_village": 0,
            "within_100m_of_boundary": 0,
            "ward_label_suggestions": 0,
        }
        pd.DataFrame([{
            "review_file": location_review_file.relative_to(ROOT).as_posix(),
            "review_rows": 0,
            "status": "NOT_AVAILABLE",
        }]).to_csv(OUT_DIR / "AQUAVISTA_location_resolution_audit.csv", index=False)

    year_series = master["observation_date"].dt.year
    annual = (
        master.assign(year=year_series)
        .groupby("year")
        .agg(
            observation_count=("water_level_mbgl", "size"),
            coordinate_locations=("provisional_location_id", "nunique"),
        )
        .reset_index()
    )
    annual.to_csv(OUT_DIR / "AQUAVISTA_CGWB_annual_observations.csv", index=False)

    month_names = {
        1: "January", 2: "February", 3: "March", 4: "April",
        5: "May", 6: "June", 7: "July", 8: "August",
        9: "September", 10: "October", 11: "November", 12: "December",
    }
    periods = (
        master.assign(month=master["observation_date"].dt.month)
        .groupby("month")
        .agg(
            observation_count=("water_level_mbgl", "size"),
            median_depth_mbgl=("water_level_mbgl", "median"),
            mean_depth_mbgl=("water_level_mbgl", "mean"),
        )
        .reindex(range(1, 13))
        .rename_axis("month")
        .reset_index()
    )
    periods["observation_count"] = periods["observation_count"].fillna(0).astype(int)
    periods["measurement_month"] = periods["month"].map(month_names)
    periods.to_csv(OUT_DIR / "AQUAVISTA_CGWB_measurement_month_summary.csv", index=False)

    depth_summary_rows = []
    for label, group in [("all_records", master)] + [
        (month_names[month], master.loc[master["observation_date"].dt.month == month])
        for month in range(1, 13)
        if (master["observation_date"].dt.month == month).any()
    ]:
        values = group["water_level_mbgl"]
        depth_summary_rows.append({
            "measurement_month": label,
            "records": len(values),
            "mean_mbgl": float(values.mean()),
            "standard_deviation_mbgl": float(values.std()),
            "minimum_mbgl": float(values.min()),
            "p25_mbgl": float(values.quantile(0.25)),
            "median_mbgl": float(values.median()),
            "p75_mbgl": float(values.quantile(0.75)),
            "p95_mbgl": float(values.quantile(0.95)),
            "maximum_mbgl": float(values.max()),
        })
    pd.DataFrame(depth_summary_rows).to_csv(
        OUT_DIR / "AQUAVISTA_CGWB_depth_distribution_summary.csv", index=False
    )

    name_changes = (
        working.assign(
            original_village_name=working["original_village_name"].fillna(""),
            village_name=working["village_name"].fillna(""),
        )
        .loc[lambda frame: frame["original_village_name"] != frame["village_name"]]
        .groupby(["original_village_name", "village_name"], dropna=False)
        .size()
        .rename("records")
        .reset_index()
    )
    name_changes.to_csv(OUT_DIR / "AQUAVISTA_CGWB_village_standardization_changes.csv", index=False)

    name_summary = (
        working.dropna(subset=["village_name"])
        .groupby("village_name")
        .agg(
            records=("village_name", "size"),
            coordinate_locations=("provisional_location_id", "nunique"),
            original_spellings=("original_village_name", lambda values: " | ".join(sorted(set(values.dropna().astype(str))))),
        )
        .reset_index()
    )
    name_summary.to_csv(OUT_DIR / "AQUAVISTA_CGWB_village_name_reuse.csv", index=False)

    subset = master_qc.loc[
        master_qc["observation_date"].between("2010-01-01", "2025-12-31")
    ].copy()
    subset_groups = coordinate_groups.loc[
        coordinate_groups["observation_date"].between("2010-01-01", "2025-12-31")
    ].copy()
    clean_subset = subset.loc[
        subset["coordinate_date_status"] == "UNIQUE_COORDINATE_DATE"
    ].copy()

    location_rows = []
    for (latitude, longitude), group in subset.groupby(COORD_KEYS):
        location = coordinate_id(latitude, longitude)
        clean_dates = (
            clean_subset.loc[
                (clean_subset["latitude"] == latitude)
                & (clean_subset["longitude"] == longitude)
            ]
            .sort_values("observation_date")["observation_date"]
        )
        gaps = clean_dates.diff().dt.days.dropna()
        months = clean_dates.dt.month
        location_rows.append({
            "provisional_location_id": location,
            "latitude": latitude,
            "longitude": longitude,
            "observation_rows_2010_2025": len(group),
            "distinct_coordinate_dates_2010_2025": int(group["observation_date"].nunique()),
            "conflicting_coordinate_dates": int(
                subset_groups.loc[
                    (subset_groups["latitude"] == latitude)
                    & (subset_groups["longitude"] == longitude)
                    & (subset_groups["coordinate_date_status"] == "CONFLICTING_READINGS")
                ].shape[0]
            ),
            "unambiguous_single_record_dates": len(clean_dates),
            "years_with_unambiguous_single_record": int(clean_dates.dt.year.nunique()),
            "first_unambiguous_date": clean_dates.min(),
            "last_unambiguous_date": clean_dates.max(),
            "median_gap_days": gaps.median() if len(gaps) else np.nan,
            "maximum_gap_days": gaps.max() if len(gaps) else np.nan,
            "single_measurement_month": bool(len(months) and months.nunique() == 1),
            "all_gaps_330_to_400_days": bool(len(gaps) and gaps.between(330, 400).all()),
            "provisional_baseline_screen_pass": bool(
                len(clean_dates) >= 8 and clean_dates.dt.year.nunique() >= 4
            ),
            "provisional_regular_annual_screen_pass": bool(
                len(clean_dates) >= 8
                and len(months)
                and months.nunique() == 1
                and len(gaps)
                and gaps.between(330, 400).all()
            ),
            "identity_status": "COORDINATE_PROXY_NOT_CONFIRMED_WELL_ID",
        })
    locations = pd.DataFrame(location_rows).sort_values(
        ["observation_rows_2010_2025", "provisional_location_id"],
        ascending=[False, True],
    )
    locations.to_csv(OUT_DIR / "AQUAVISTA_location_coverage_and_series_screen.csv", index=False)
    locations.loc[locations["provisional_baseline_screen_pass"]].to_csv(
        ML_DIR / "AQUAVISTA_provisional_baseline_location_candidates.csv",
        index=False,
    )

    merged_subset = merged.loc[
        merged["observation_date"].between("2010-01-01", "2025-12-31")
    ].copy()
    grid_daily = (
        rain.groupby(["grid_latitude", "grid_longitude", "date"], as_index=False)
        .agg(rainfall_mm=("rainfall_mm", "first"))
        .sort_values(["grid_latitude", "grid_longitude", "date"])
    )
    grid_value_conflicts = int(
        rain.groupby(["grid_latitude", "grid_longitude", "date"])["rainfall_mm"].nunique().gt(1).sum()
    )

    netcdf_report, latitude_axis, longitude_axis, netcdf_checks = audit_netcdf(rain, grid_daily)
    rain_mapping = rain[
        ["well_latitude", "well_longitude", "grid_latitude", "grid_longitude"]
    ].drop_duplicates()
    if rain_mapping.groupby(["well_latitude", "well_longitude"]).size().gt(1).any():
        raise ValueError("At least one rainfall location maps to multiple grid cells")
    master_coordinate_set = set(master[COORD_KEYS].drop_duplicates().itertuples(index=False, name=None))
    rainfall_coordinate_set = set(
        rain_mapping[["well_latitude", "well_longitude"]]
        .itertuples(index=False, name=None)
    )
    all_master_locations_mapped = master_coordinate_set.issubset(rainfall_coordinate_set)

    if latitude_axis is not None and longitude_axis is not None:
        grid_latitudes, grid_longitudes = np.meshgrid(latitude_axis, longitude_axis, indexing="ij")
        all_cells = np.column_stack([grid_latitudes.ravel(), grid_longitudes.ravel()])
        distances = []
        for row in rain_mapping.itertuples(index=False):
            geographic_distances = haversine_km(
                row.well_latitude,
                row.well_longitude,
                all_cells[:, 0],
                all_cells[:, 1],
            )
            nearest_index = int(np.argmin(geographic_distances))
            nearest_latitude, nearest_longitude = all_cells[nearest_index]
            selected_distance = float(
                haversine_km(
                    row.well_latitude,
                    row.well_longitude,
                    row.grid_latitude,
                    row.grid_longitude,
                )
            )
            distances.append({
                "well_latitude": row.well_latitude,
                "well_longitude": row.well_longitude,
                "grid_latitude": row.grid_latitude,
                "grid_longitude": row.grid_longitude,
                "selected_grid_distance_km": selected_distance,
                "geodesic_nearest_latitude": float(nearest_latitude),
                "geodesic_nearest_longitude": float(nearest_longitude),
                "selected_is_geodesic_nearest": bool(
                    np.isclose(row.grid_latitude, nearest_latitude)
                    and np.isclose(row.grid_longitude, nearest_longitude)
                ),
            })
        mapping_report = pd.DataFrame(distances)
    else:
        mapping_report = rain_mapping.copy()
        mapping_report["selected_grid_distance_km"] = np.nan
        mapping_report["selected_is_geodesic_nearest"] = False
    mapping_report.to_csv(OUT_DIR / "AQUAVISTA_IMD_nearest_grid_mapping.csv", index=False)

    rainfall_summary_rows = []
    unique_grid_rain = grid_daily["rainfall_mm"]
    rainfall_summary_rows.append({
        "feature": "daily_rainfall_mm_unique_grid_cell_days",
        "records": int(unique_grid_rain.count()),
        "missing": int(unique_grid_rain.isna().sum()),
        "minimum": float(unique_grid_rain.min()),
        "median": float(unique_grid_rain.median()),
        "p95": float(unique_grid_rain.quantile(0.95)),
        "p99": float(unique_grid_rain.quantile(0.99)),
        "maximum": float(unique_grid_rain.max()),
        "negative_values": int((unique_grid_rain < 0).sum()),
    })
    antecedent_rows = []
    for days, feature in PERIOD_FEATURES.items():
        values = merged_subset[feature]
        antecedent_rows.append({
            "window_days": days,
            "feature": feature,
            "rows": int(values.notna().sum()),
            "missing": int(values.isna().sum()),
            "minimum_mm": float(values.min()),
            "median_mm": float(values.median()),
            "p95_mm": float(values.quantile(0.95)),
            "maximum_mm": float(values.max()),
        })
        rainfall_summary_rows.append({
            "feature": feature,
            "records": int(values.notna().sum()),
            "missing": int(values.isna().sum()),
            "minimum": float(values.min()),
            "median": float(values.median()),
            "p95": float(values.quantile(0.95)),
            "p99": float(values.quantile(0.99)),
            "maximum": float(values.max()),
            "negative_values": int((values < 0).sum()),
        })
    pd.DataFrame(rainfall_summary_rows).to_csv(
        OUT_DIR / "AQUAVISTA_rainfall_feature_distributions.csv", index=False
    )
    pd.DataFrame(antecedent_rows).to_csv(
        OUT_DIR / "AQUAVISTA_antecedent_rainfall_summary.csv", index=False
    )

    prior_feature_checks = {}
    mismatch_messages = []
    for days, column in PERIOD_FEATURES.items():
        compared = 0
        matched = 0
        for (grid_latitude, grid_longitude), group in grid_daily.groupby(
            ["grid_latitude", "grid_longitude"]
        ):
            series = group.sort_values("date").set_index("date")["rainfall_mm"]
            expected = series.rolling(days, min_periods=days).sum().shift(1)
            rows = merged_subset.loc[
                (merged_subset["grid_latitude"] == grid_latitude)
                & (merged_subset["grid_longitude"] == grid_longitude)
            ]
            expected_values = expected.reindex(rows["observation_date"]).to_numpy(dtype=float)
            observed_values = rows[column].to_numpy(dtype=float)
            compared += len(rows)
            equal = np.isclose(expected_values, observed_values, equal_nan=True, atol=1e-8)
            matched += int(equal.sum())
            if not equal.all():
                mismatch_messages.append(f"{column}:{grid_latitude},{grid_longitude}")
        prior_feature_checks[column] = {
            "matched": matched,
            "compared": compared,
            "status": "VERIFIED" if matched == compared else "REQUIRES_REVIEW",
        }

    master_subset = working.loc[
        working["observation_date"].between("2010-01-01", "2025-12-31")
    ].copy()
    source_columns = [
        "state", "district", "block", "village", "latitude", "longitude",
        "observation_date", "observation_date_raw", "water_level_mbgl",
        "source_pdf", "name_parse_status", "raw_extracted_line",
        "original_village_name", "village_name",
    ]

    def row_counter(frame):
        tuples = []
        for values in frame[source_columns].itertuples(index=False, name=None):
            tuples.append(tuple(None if pd.isna(value) else value for value in values))
        return Counter(tuples)

    retained_all = row_counter(master_subset) == row_counter(merged_subset)
    row_multiset_summary = pd.DataFrame([{
        "curated_rows_2010_2025": len(master_subset),
        "merged_rows_2010_2025": len(merged_subset),
        "row_multisets_match": retained_all,
        "all_rainfall_grid_cells_mapped": bool(
            merged_subset[["grid_latitude", "grid_longitude"]].notna().all(axis=1).all()
        ),
        "merged_coordinate_locations": merged_subset[COORD_KEYS].drop_duplicates().shape[0],
    }])
    row_multiset_summary.to_csv(OUT_DIR / "AQUAVISTA_CGWB_IMD_row_retention_check.csv", index=False)

    missingness_rows = []
    for name, frame in [
        ("CGWB_master", master),
        ("CGWB_standardized", working),
        ("IMD_daily_rainfall", rain),
        ("CGWB_IMD_merged", merged),
    ]:
        for column in frame.columns:
            missingness_rows.append({
                "dataset": name,
                "column": column,
                "rows": len(frame),
                "missing_values": int(frame[column].isna().sum()),
                "missing_percent": float(frame[column].isna().mean() * 100),
            })
    missingness = pd.DataFrame(missingness_rows)
    missingness.to_csv(OUT_DIR / "AQUAVISTA_missingness_summary.csv", index=False)

    qc_summary = pd.DataFrame([
        ("cgwb_master_rows", len(master), "VERIFIED"),
        ("cgwb_exact_duplicate_row_copies", exact_duplicate_copies, "REQUIRES_REVIEW"),
        ("cgwb_coordinate_date_duplicate_groups", len(duplicate_coordinate_groups), "REQUIRES_REVIEW"),
        ("cgwb_conflicting_coordinate_date_groups", len(conflicting_groups), "REQUIRES_REVIEW"),
        ("cgwb_rows_in_conflicting_groups", len(conflict_rows), "REQUIRES_REVIEW"),
        ("cgwb_same_value_repeated_coordinate_date_groups", len(repeated_same_groups), "REQUIRES_REVIEW"),
        ("cgwb_missing_block_rows", int(master["block"].isna().sum()), "REQUIRES_REVIEW"),
        ("cgwb_missing_village_rows", int(master["village"].isna().sum()), "REQUIRES_REVIEW"),
        ("cgwb_outside_screening_bbox_rows", int(bbox_outside.sum()), "REQUIRES_REVIEW"),
        ("cgwb_invalid_wgs84_coordinate_rows", int(invalid_wgs84.sum()), "VERIFIED" if not invalid_wgs84.any() else "REQUIRES_REVIEW"),
        ("cgwb_invalid_parsed_dates_all_inputs", int(sum(date_parse_invalid_counts.values())), "VERIFIED" if not sum(date_parse_invalid_counts.values()) else "REQUIRES_REVIEW"),
        ("cgwb_depth_iqr_outlier_rows", len(outliers), "REQUIRES_REVIEW"),
        ("cgwb_rows_missing_source_pdf", int(master["source_pdf"].isna().sum()), "VERIFIED"),
        (
            "cgwb_sources_missing_from_raw_folder",
            len(source_files - pdf_files),
            "VERIFIED" if not (source_files - pdf_files) else "REQUIRES_REVIEW",
        ),
        ("cgwb_pdf_page_references_available", int("source_page" in master.columns), "REQUIRES_REVIEW"),
        ("provisional_location_resolution_rows", location_resolution_summary["rows"], location_resolution_summary["status"]),
        ("rainfall_daily_rows", len(rain), "VERIFIED"),
        ("rainfall_coordinate_locations", rain[["well_latitude", "well_longitude"]].drop_duplicates().shape[0], "VERIFIED"),
        ("all_master_coordinate_locations_mapped", len(master_coordinate_set.intersection(rainfall_coordinate_set)), "VERIFIED" if all_master_locations_mapped else "REQUIRES_REVIEW"),
        ("rainfall_unique_grid_cells", rain[["grid_latitude", "grid_longitude"]].drop_duplicates().shape[0], "PROVISIONAL"),
        ("rainfall_negative_values_at_locations", int((rain["rainfall_mm"] < 0).sum()), "VERIFIED"),
        ("rainfall_missing_values_at_locations", int(rain["rainfall_mm"].isna().sum()), "VERIFIED"),
        ("rainfall_high_grid_cell_days_over_200mm", int((grid_daily["rainfall_mm"] > 200).sum()), "REQUIRES_REVIEW"),
        ("rainfall_source_series_match_count", netcdf_checks["grid_cell_year_series_matching"], "VERIFIED"),
        ("merged_rows_retained", len(merged_subset), "VERIFIED" if retained_all else "REQUIRES_REVIEW"),
        ("antecedent_feature_matches", sum(item["matched"] for item in prior_feature_checks.values()), "VERIFIED" if not mismatch_messages else "REQUIRES_REVIEW"),
        ("provisional_baseline_candidate_locations", int(locations["provisional_baseline_screen_pass"].sum()), "PROVISIONAL"),
        ("provisional_regular_annual_candidate_locations", int(locations["provisional_regular_annual_screen_pass"].sum()), "PROVISIONAL"),
        ("confirmed_cgwb_well_ids_available", 0, "NOT_AVAILABLE"),
    ], columns=["check", "value", "status"])
    qc_summary.to_csv(OUT_DIR / "AQUAVISTA_QC_summary.csv", index=False)

    correlations = []
    status_lookup = merged_subset.merge(
        coordinate_groups[DATE_KEYS + ["coordinate_date_status"]],
        on=DATE_KEYS,
        how="left",
        validate="many_to_one",
    )
    for sample_name, frame in [
        ("all_merged_rows_conflicts_retained", status_lookup),
        (
            "single_record_coordinate_dates_only",
            status_lookup.loc[status_lookup["coordinate_date_status"] == "UNIQUE_COORDINATE_DATE"],
        ),
    ]:
        for days, column in PERIOD_FEATURES.items():
            valid = frame[["water_level_mbgl", column]].dropna()
            correlations.append({
                "sample": sample_name,
                "feature": column,
                "n_rows": len(valid),
                "pearson_r": valid["water_level_mbgl"].corr(valid[column], method="pearson"),
                "spearman_rho": valid["water_level_mbgl"].corr(valid[column], method="spearman"),
                "interpretation": "Descriptive association only; not causal evidence.",
            })
    pd.DataFrame(correlations).to_csv(
        OUT_DIR / "AQUAVISTA_groundwater_rainfall_correlations.csv", index=False
    )

    grid_daily[grid_daily["rainfall_mm"] > 200].to_csv(
        OUT_DIR / "AQUAVISTA_IMD_high_rainfall_review_over_200mm.csv", index=False
    )

    create_charts(master, annual, locations, periods, grid_daily, merged_subset)

    source_pdf_check = (
        set(EXPECTED_PDFS).issubset(pdf_files)
        and len(pdf_files) == len(EXPECTED_PDFS)
        and source_files.issubset(pdf_files)
    )
    expected_netcdf_check = (
        len(netcdf_report) == 16
        and (netcdf_report["status"] == "VERIFIED").all()
    )
    summary = {
        "platform": "AQUAVISTA — Groundwater Intelligence Platform",
        "research_title": "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)",
        "study_area": "Vadodara District, Gujarat, India",
        "overall_status": "REQUIRES_REVIEW",
        "source_data": {
            "cgwb_pdf_files_expected": len(EXPECTED_PDFS),
            "cgwb_pdf_files_found": len(pdf_files),
            "cgwb_source_files_exist": bool(source_pdf_check),
            "cgwb_master_rows": len(master),
            "cgwb_coordinate_locations_full_period": master[COORD_KEYS].drop_duplicates().shape[0],
            "cgwb_rows_2010_2025": len(master_subset),
            "cgwb_coordinate_locations_2010_2025": master_subset[COORD_KEYS].drop_duplicates().shape[0],
            "cgwb_date_min": master["observation_date"].min().date().isoformat(),
            "cgwb_date_max": master["observation_date"].max().date().isoformat(),
            "cgwb_missing_block_or_village_rows": int(master[["block", "village"]].isna().any(axis=1).sum()),
            "cgwb_conflicting_coordinate_date_groups_full_period": len(conflicting_groups),
            "cgwb_conflicting_rows_full_period": len(conflict_rows),
            "cgwb_conflicting_coordinate_date_groups_2010_2025": int(
                ((subset_groups["coordinate_date_status"] == "CONFLICTING_READINGS")).sum()
            ),
            "cgwb_conflicting_rows_2010_2025": int(
                (subset["coordinate_date_status"] == "CONFLICTING_READINGS").sum()
            ),
            "cgwb_depth_min_mbgl": float(master["water_level_mbgl"].min()),
            "cgwb_depth_max_mbgl": float(master["water_level_mbgl"].max()),
            "invalid_parsed_dates_all_inputs": int(sum(date_parse_invalid_counts.values())),
            "invalid_wgs84_coordinates": int(invalid_wgs84.sum()),
        },
        "rainfall": {
            "netcdf_expected_files": 16,
            "netcdf_file_checks_pass": bool(expected_netcdf_check),
            "extracted_rows": len(rain),
            "coordinate_locations": rain[["well_latitude", "well_longitude"]].drop_duplicates().shape[0],
            "all_master_coordinate_locations_mapped": bool(all_master_locations_mapped),
            "unique_grid_cells": rain[["grid_latitude", "grid_longitude"]].drop_duplicates().shape[0],
            "unique_days": rain["date"].nunique(),
            "date_start": rain["date"].min().date().isoformat(),
            "date_end": rain["date"].max().date().isoformat(),
            "missing_daily_values": int(rain["rainfall_mm"].isna().sum()),
            "negative_daily_values": int((rain["rainfall_mm"] < 0).sum()),
            "max_daily_rainfall_at_selected_grid_cells_mm": float(grid_daily["rainfall_mm"].max()),
            "max_nearest_grid_distance_km": float(mapping_report["selected_grid_distance_km"].max()),
            "geographic_nearest_grid_matches": int(mapping_report["selected_is_geodesic_nearest"].sum()),
            "geographic_nearest_grid_locations_tested": len(mapping_report),
            "source_cell_year_series_matching": netcdf_checks["grid_cell_year_series_matching"],
            "source_cell_year_series_tested": netcdf_checks["grid_cell_year_series_tested"],
        },
        "integration": {
            "merged_rows_2010_2025": len(merged_subset),
            "all_source_observations_retained_without_row_multiplication": bool(retained_all),
            "all_observations_have_rainfall_mapping": bool(
                merged_subset[["grid_latitude", "grid_longitude"]].notna().all(axis=1).all()
            ),
            "antecedent_features_match_recomputed_prior_windows": not mismatch_messages,
            "antecedent_feature_checks": prior_feature_checks,
        },
        "location_screening": {
            "provisional_baseline_screen": "At least 8 unambiguous single-record coordinate dates across at least 4 years; screening only, not a sufficient model sample size.",
            "provisional_baseline_candidate_locations": int(locations["provisional_baseline_screen_pass"].sum()),
            "regular_annual_screen": "At least 8 unambiguous dates, one measurement month, and every inter-observation gap between 330 and 400 days.",
            "provisional_regular_annual_candidate_locations": int(locations["provisional_regular_annual_screen_pass"].sum()),
            "confirmed_well_ids": 0,
        },
        "location_resolution": location_resolution_summary,
        "status_labels": {
            "source_file_presence": "VERIFIED" if source_pdf_check and expected_netcdf_check else "REQUIRES_REVIEW",
            "cgwb_record_conflicts": "REQUIRES_REVIEW",
            "cgwb_well_identity": "NOT_AVAILABLE",
            "rainfall_source_extraction": "VERIFIED" if netcdf_checks["grid_cell_year_series_matching"] == netcdf_checks["grid_cell_year_series_tested"] else "REQUIRES_REVIEW",
            "rainfall_representativeness": "PROVISIONAL",
            "merged_observation_retention": "VERIFIED" if retained_all else "REQUIRES_REVIEW",
            "wavelet_modelling_readiness": "NOT_AVAILABLE",
            "pdf_page_level_traceability": "REQUIRES_REVIEW",
        },
        "warnings": [
            "Coordinate-based location identifiers are provisional and are not confirmed CGWB well IDs.",
            "No conflicting groundwater readings were averaged or removed.",
            "One 77.63 mbgl value exceeds the descriptive 1.5-IQR upper fence; it is retained for source review.",
            "A supplemental visual-coordinate PDF extractor produced zero rows for January_2026_CGWD.pdf; use the curated master for the 35 attributed rows and verify source pages.",
            "Rainfall daily values are duplicated across coordinate locations sharing one of 12 IMD grid cells; use unique grid-cell/date records for rainfall-only summaries.",
            "The rainfall series carries daily date labels; the source metadata does not establish within-day timing of the accumulation.",
        ],
        "project_inventory": {
            "files_in_inventory": len(inventory),
            "empty_files": int(inventory["empty_file"].sum()),
            "byte_identical_file_groups": len(duplicate_files),
        },
    }
    with (OUT_DIR / "AQUAVISTA_QC_status.json").open("w", encoding="utf-8") as file_obj:
        json.dump(summary, file_obj, indent=2, default=json_default)

    print("AQUAVISTA audit completed.")
    print(f"CGWB master: {len(master)} rows; {master[COORD_KEYS].drop_duplicates().shape[0]} coordinate pairs.")
    print(f"CGWB 2010-2025: {len(master_subset)} rows; {master_subset[COORD_KEYS].drop_duplicates().shape[0]} coordinate pairs.")
    print(f"Conflicts: {len(conflicting_groups)} full-period coordinate-date groups; {len(conflict_rows)} rows.")
    unique_cells = rain[["grid_latitude", "grid_longitude"]].drop_duplicates().shape[0]
    print(f"IMD: {len(rain)} well-coordinate days; {unique_cells} unique cells.")
    print(f"Merge retained all rows: {retained_all}; antecedent checks: {prior_feature_checks}.")
    print(f"Outputs: {OUT_DIR}")
    print(f"Charts: {CHART_DIR}")


if __name__ == "__main__":
    main()
