# Dataset Audit — Uploaded CGWB Gujarat and India Monthly Files

**Audit date:** 30 November 2026  
**Files inspected:** three CGWB Gujarat quarterly CSVs and one India monthly groundwater ZIP supplied in this conversation.  
**Scope:** structural and descriptive audit only. This is not yet a full scientific quality-control or model-ready validation.

## 1. Executive finding

The uploaded files contain a promising starting point for a Vadodara-focused study. The CGWB quarterly files include **4,470 records for 79 station names in Vadodara district** across the combined 1996–2023 period. However, the nominal file date ranges are misleading: the “1991–2020” file actually begins in January 1996; the “2021–2025” file ends in August 2023; and the “2026–2030” file is empty. The 2021–2023 file also contains missing target values and duplicate station-date records.

The India monthly ZIP contains 4,514 well-level reconstructed monthly files, but its own README says the monthly series were produced from quarterly CGWB observations through gap-filling and Chow–Lin temporal disaggregation. Across the 4,514 per-well files, each has 311 months (1996–2021) and the mean fraction marked gap-filled is about 70.9%. Treat this as a derived/sensitivity dataset, not as direct monthly observations.

**Recommendation:** use the raw quarterly CGWB observations as the primary target, subject to duplicate resolution and station identity checks. Vadodara is a feasible candidate study area, but confirm continuity and usable sample size per well before finalizing.

## 2. CGWB Gujarat quarterly files

### File-level audit

| Uploaded file | Rows | Unique station names | Actual date range | Target missing | Duplicate station-date rows |
|---|---:|---:|---|---:|---:|
| `gwl_manual_quarterly_cgwb_gj_1991_2020.csv` | 75,201 | 1,617 | 1996-01-05 to 2020-11-30 | 0 | 440 duplicate rows |
| `gwl_manual_quarterly_cgwb_gj_2021_2025.csv` | 6,704 | 1,069 | 2021-01-10 to 2023-08-30 | 37 | 35 duplicate rows |
| `gwl_manual_quarterly_cgwb_gj_2026_2030.csv` | 0 | 0 | No records | N/A | N/A |

All three files have 21 columns. Relevant fields include Station, Agency, District, Tehsil, Block, Village, Latitude, Longitude, Data Acquisition Time and Groundwater Level Quarterly Manual (meter). `RL_MSL` is entirely empty in the two populated files. Latitude and longitude are populated in all rows.

The 1991–2020 file contains 75,201 records, 1,617 station names and 27 district labels. It does **not** contain records from 1991–1995. The 2021–2025 file contains 6,704 records, 1,069 station names and 28 district labels, but its latest observation is August 2023; it has no observations in 2024 or 2025. The 2026–2030 resource downloaded as a valid CSV header with zero data rows.

### Duplicate records

A duplicate was counted when the same station name and acquisition timestamp appeared more than once within a file. The older file has 440 duplicate rows across 385 duplicate station-date groups; 383 groups have more than one groundwater-level value. The newer file has 35 duplicate rows across 32 groups; all 32 groups have differing values.

Do not simply drop duplicates or average conflicting values. Investigate whether station names are reused, multiple measurements are reported for a station/time, or source records differ. Preserve source row numbers and decide a documented rule after inspection. Station name alone may not be a globally stable well identifier; use coordinates and administrative fields as supporting identity evidence.

### Vadodara district subset

Across the two populated files, the exact District label `Vadodara` has:
- 4,470 records;
- 79 distinct station names;
- 70 distinct latitude/longitude pairs;
- observations from 1996-01-05 through 2023-05-30;
- annual record counts: 1996:184, 1997:188, 1998:185, 1999:192, 2000:143, 2001:134, 2002:138, 2003:143, 2004:150, 2005:178, 2006:159, 2007:175, 2008:170, 2009:177, 2010:168, 2011:149, 2012:136, 2013:194, 2014:191, 2015:211, 2016:161, 2017:186, 2018:123, 2019:175, 2020:138, 2021:141, 2022:145, 2023:36.

The 79 station names do not imply 79 independent coordinate locations: only 70 unique coordinate pairs were found. Station identity and coordinate consistency need a station-level audit. Some stations have sparse records; a per-station time-series coverage table is a required next step.

## 3. India monthly ZIP audit

The ZIP includes 9,041 archive entries and a README. The README identifies 4,514 CGWB well series and describes:
- raw quarterly GWD and climate variables from TerraClimate via Google Earth Engine;
- static/climatological well features including coordinates, rainfall, runoff, AET, soil moisture, temperature, slope, elevation, soil texture, soil depth and aquifer type;
- K-means clustering (k=8);
- gap-filling models;
- Chow–Lin temporal disaggregation from quarterly to monthly resolution.

The archive contains 4,514 files under `Zenodo/Final_GWD_data/`. Each inspected monthly file has 311 rows spanning 1996–2021. Fields include `GWD_monthly_final`, lower/upper bounds, `GWD_m` and `is_gapfilled`. Across all 4,514 per-well files, the average fraction with `is_gapfilled=1` is approximately 70.9% (range approximately 68.2%–73.6%). The monthly target is therefore predominantly reconstructed/gap-filled, not a set of 311 direct monthly field observations per well.

The ZIP's `cluster_input_features_final_terra.csv` contains 4,515 rows and coordinates spanning India. A rough Gujarat bounding-box filter (latitude 20–25.5, longitude 68–75) selects 515 candidate rows; a rough Vadodara-area bounding box (latitude 21.5–23.5, longitude 72.5–74.5) selects 109. These are **bounding-box candidates only**, not district/polygon membership, and should not be treated as confirmed Gujarat/Vadodara wells. The archive README does not, by itself, provide a verified crosswalk from the monthly ZIP's internal well IDs to the CGWB Station names in the separate Gujarat CSVs.

## 4. Data decisions

1. **Primary target candidate:** CGWB quarterly manual groundwater depth, preserving its source observation dates and meter units.
2. **Study area candidate:** Vadodara district; 4,470 records and 79 station names make it worth a detailed continuity and identity audit.
3. **Not suitable as direct primary monthly target:** reconstructed India monthly series. Use only as a separate derived-data sensitivity experiment if provenance and geographic crosswalk are established.
4. **Do not use the 2026–2030 file:** it is empty.
5. **Do not claim 1991–2025 coverage:** the actual combined observations run from 1996-01-05 to 2023-08-30.
6. **No AlphaEarth extraction yet:** well coordinate quality and stable well IDs must be resolved first.

## 5. Required next QC steps

- Build a station identity table from station name + coordinates + district/tehsil/block/village.
- Inspect all duplicate station-date groups and resolve conflicting values with a transparent rule or exclude unresolved cases.
- Plot observation counts by station and year/quarter; quantify missing quarters and longest gaps.
- Confirm the target convention (depth below ground level; increasing values mean deeper water table) against official metadata.
- Check physically implausible values and coordinate outliers; do not remove values without a documented reason.
- Decide whether enough Vadodara stations have sufficiently long, consistent histories for temporal and held-out-well testing.
- Only after these checks, sample prior-completed-year AlphaEarth embeddings at verified well coordinates.

## 6. Uploaded file SHA-256 checksums

- `gwl_manual_quarterly_cgwb_gj_1991_2020.csv`: `cabdf2bdde8982a174cea2de47b97626ebad6d2ac3a97c2f585a6dd288b885e3`
- `gwl_manual_quarterly_cgwb_gj_2021_2025.csv`: `0d008db9bde5ccc9d40db7ea2e7bc0837441b82b13b66879efb6023ad8426c60`
- `gwl_manual_quarterly_cgwb_gj_2026_2030.csv`: `cc7824b6b3b72f9e9818f1ca4edab27eeb37b82d6af4092c9d7801d5389d03b6`
- `GWD_monthly_data.zip`: `27652bc8b2f6219e2942946ac1f7d4e1771d15d5532b600e53f2b0209e55bbce`

**Integrity:** descriptive statistics above were computed from the uploaded files. No imputation, model fitting, prediction or accuracy evaluation was performed in this audit.
