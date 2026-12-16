# AQUAVISTA Data Dictionary

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"

The dictionary describes the existing curated CGWB, standardized, rainfall, and merged tables. CSV storage does not preserve pandas types; parse dates explicitly and validate numeric columns when loading.

## CGWB curated master

File: `04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv`  
Rows: 802. This is the preserved analysis source table, not a row-by-row PDF-page-verified transcription.

| Field | Meaning / type | Notes |
|---|---|---|
| `state` | Source state/UT label, text | Expected Gujarat. |
| `district` | Source district label, text | Expected Vadodara. |
| `block` | Source block/taluka, text | Missing for 18 records. |
| `village` | Source village/station label, text | Missing for 18 records; not a unique station key. |
| `latitude`, `longitude` | Decimal-degree coordinates, numeric | Treated as EPSG:4326 for mapping. Preserve recorded precision; coordinate pairs do not confirm well identity. |
| `observation_date` | ISO date, parse as date | Normalized from the source date string. |
| `observation_date_raw` | Original date text | Preserve for traceability. |
| `water_level_mbgl` | Groundwater depth, metres below ground level | Positive values indicate depth below ground, not water elevation. |
| `source_pdf` | Source PDF basename, text | File exists for each source listed in the master. |
| `name_parse_status` | Parsing status, text | `parsed` or `block_and_village_missing`. |
| `raw_extracted_line` | Source row text, text | Useful trace; does not identify a PDF page. |

The standardized working table additionally carries:

| Field | Meaning / type | Notes |
|---|---|---|
| `original_village_name` | Unmodified village spelling, text | Preserved before alias correction. |
| `village_name` | Standardized village spelling, text | 22 occurrences of `Segwa Choukii` are mapped to `Segwa Chowki`; this does not assert station identity. |

The audit outputs add:

| Field | Meaning / type | Notes |
|---|---|---|
| `provisional_location_id` | Coordinate-based text key | Constructed as `COORD-<latitude>_<longitude>` at five decimal places. Provisional only; never a confirmed CGWB well ID. |
| `coordinate_date_status` | QC category | `UNIQUE_COORDINATE_DATE`, `REPEATED_SAME_READING`, or `CONFLICTING_READINGS`. Does not decide whether repeated rows are separate wells. |
| `record_count`, `unique_readings` | Group counts, integer | Number of master rows and distinct depth values at the same coordinate/date. |
| `is_part_of_exact_duplicate_row` | Boolean | Marks rows included in an exactly repeated full row. |
| `exact_duplicate_row_copy_after_first` | Boolean | Marks copies after the first matching full row; none are deleted by the audit. |

## IMD daily rainfall extraction

File: `04_Processed_Data/Rainfall/AQUAVISTA_IMD_Vadodara_daily_rainfall_2010_2025.csv`  
Rows: 403,236 (= 69 coordinate pairs × 5,844 daily labels). Unique grid cells: 12.

| Field | Meaning / type | Notes |
|---|---|---|
| `date` | Daily date label, parse as date | Same calendar labels as NetCDF `TIME`; intra-day accumulation convention is not specified in the inspected metadata. |
| `rainfall_mm` | Daily IMD rainfall, mm | Extracted at the nearest grid coordinate. |
| `well_latitude`, `well_longitude` | CGWB observation coordinate, degrees | Not a confirmed well identity. |
| `grid_latitude`, `grid_longitude` | Selected IMD grid-cell center, degrees | Grid spacing is 0.25°. Multiple well coordinates share cells. |
| `rainfall_7d_mm`, `rainfall_30d_mm`, `rainfall_60d_mm`, `rainfall_90d_mm` | Rolling rainfall sums, mm | These rolling windows include the current `date`. The first N−1 values for an N-day window are missing. Do not use as strictly antecedent features for a same-date groundwater observation. |

For rainfall-only summaries, group by unique `grid_latitude`, `grid_longitude`, and `date`; the same grid rainfall is repeated for every well coordinate mapped to that cell.

## CGWB–IMD merged observation table

File: `04_Processed_Data/AQUAVISTA_CGWB_IMD_observation_master_2010_2025.csv`  
Rows: 433; date span 2010-05-30 to 2025-08-30.

It retains the CGWB master/standardized fields and adds `well_latitude`, `well_longitude`, `grid_latitude`, and `grid_longitude`. The `well_*` fields duplicate the CGWB observation coordinates used for the rainfall mapping.

| Field | Meaning | Exact time window |
|---|---|---|
| `rainfall_7d_prior_mm` | Antecedent rainfall total, mm | `observation_date - 7 days` through `observation_date - 1 day`, inclusive. |
| `rainfall_30d_prior_mm` | Antecedent rainfall total, mm | `observation_date - 30 days` through `observation_date - 1 day`, inclusive. |
| `rainfall_60d_prior_mm` | Antecedent rainfall total, mm | `observation_date - 60 days` through `observation_date - 1 day`, inclusive. |
| `rainfall_90d_prior_mm` | Antecedent rainfall total, mm | `observation_date - 90 days` through `observation_date - 1 day`, inclusive. |

All four merged feature columns are populated and were independently recalculated for all 433 rows. They are predictors, not causal effects. Higher mbgl values mean deeper groundwater.

## NetCDF source

Files: `03_Raw_Data/Rainfall/IMD/RF25_indYYYY_rfp25.nc`, 2010–2025.  
Variable: `RAINFALL`; units: `mm`; dimensions: `TIME`, `LATITUDE`, `LONGITUDE`; spatial interval: 0.25°. The encoded time origin is 1900-12-31. The complete year-by-year checks are in `AQUAVISTA_IMD_netcdf_audit.csv`.
