# AQUAVISTA Complete Data Audit

**Platform:** AQUAVISTA — Groundwater Intelligence Platform  
**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"  
**Study area:** Vadodara District, Gujarat, India  
**Audit status:** **REQUIRES_REVIEW** — source coverage and rainfall integration are verified, but CGWB identity, conflicts, and PDF page traceability remain unresolved.

## Scope and reproducibility

The audit inspected the nine CGWB source PDFs, all 16 annual IMD NetCDF files, the curated CGWB master and standardized table, the extracted daily rainfall CSV, the merged CGWB–IMD table, existing QC outputs, scripts, and project folders. It does not claim that every curated observation has been transcribed correctly from its original PDF page: the master has no page-number column.

Run from any working directory with:

```powershell
py scripts\aquavista_complete_data_audit.py
```

The script anchors paths to its project location, reads original inputs without changing them, and regenerates audit tables, QC-tagged candidate tables, figures, per-source text exports, and the machine-readable status file. Outputs are under `06_Exploratory_Analysis/audit_outputs/` and `06_Exploratory_Analysis/charts/`.

## Verified dataset counts

| Asset | Verified result | Status |
|---|---:|---|
| Original CGWB PDFs | 9 of 9 expected files present | VERIFIED |
| Curated CGWB master | 802 rows; 69 exact coordinate pairs; 1994-05-01 to 2026-01-10 | VERIFIED as file contents |
| 2010–2025 CGWB subset | 433 rows; 40 coordinate pairs | VERIFIED |
| IMD annual NetCDFs | 16 files, daily continuous 2010-01-01 to 2025-12-31; 365/366 days per year | VERIFIED |
| Extracted IMD rainfall | 403,236 well-coordinate/day rows; 69 coordinate pairs; 12 distinct grid cells; 5,844 dates | VERIFIED against source |
| CGWB–IMD merged table | 433 rows; all source records retained; no row multiplication found | VERIFIED |
| Prior rainfall features | 7, 30, 60, and 90 day features match recalculation for all 433 rows | VERIFIED |

## Material quality findings

### CGWB

- Three full-row duplicate copies occur in the 802-row master. The existing 799-row clean-candidate file drops these exact copies, but the original master remains unchanged.
- Across the full period, 83 coordinate/date groups contain repeated records: 77 groups (154 rows) have differing groundwater readings, and six groups repeat the same reading. The six same-reading groups are not automatically proven duplicate wells or transcription errors.
- In 2010–2025, all 47 repeated coordinate/date groups conflict, affecting 94 rows. The remaining 339 rows have a single record at their coordinate/date. No conflicting readings were averaged or selected.
- Eighteen January 2026 rows have no block or village name. They remain in the master. The separate spatial-match review provides provisional administrative-area suggestions, not CGWB-confirmed identities.
- The existing targeted `AQUAVISTA_CGWB_QC_review.csv` has 30 rows: the 18 missing-name cases plus 12 additional flagged rows. It is not a comprehensive replacement for the full-master QC tables.
- The location-resolution review contains 18 of 18 spatial suggestions and no unmatched points; one is within 100 m of a polygon boundary and two suggestions contain ward labels. These remain provisional administrative labels. The GeoJSON and outputs exist, but no dedicated regeneration script was found in `scripts/`.
- The depth range is 0.45–77.63 mbgl (median 13.31 mbgl). One row, 77.63 mbgl, exceeds the descriptive 1.5-IQR upper fence of 54.175 mbgl. It is retained for review, not removed as an error.
- One record is outside the existing broad screening box: Padra / Chokari, 23.22111°N, 72.93111°E. This is a screening flag, not proof that the observation is outside an authoritative district boundary.
- The standardizer changes 22 occurrences of `Segwa Choukii` to `Segwa Chowki`; it retains the original spelling. Repeated village names occur at multiple coordinates, so names are not station identifiers.
- `source_pdf` and `raw_extracted_line` are present, but the curated master lacks source PDF page numbers. Page-level provenance is therefore **REQUIRES_REVIEW**.

### IMD rainfall

- Every annual file has a continuous, unique daily calendar; `RAINFALL` is in `mm`, and the grid is 129 × 135 at 0.25° increments. Time metadata uses days since 1900-12-31.
- The selected Vadodara cells have no missing or negative values. The wider India grid contains masked/missing cells outside valid coverage; those must not be confused with Vadodara extraction gaps.
- All 192 extracted cell/year series (12 cells × 16 years) match the NetCDF source.
- The 69 CGWB coordinates map to only 12 unique IMD cells. The selected cell is the geographic nearest center for all 69 tested coordinates; distances range from about 1.62 km to 17.38 km (mean about 9.61 km). This is a coarse-grid proxy, not point rainfall.
- There are 13 unique grid-cell days above 200 mm/day; the maximum selected-cell daily value is 294.66113 mm on 2022-07-12. These values are flagged for source review, not clipped or deleted.
- The daily rainfall CSV repeats the same grid-cell value across all wells sharing that cell. Rainfall-only summaries must use unique grid-cell/date rows, not treat the repeated rows as independent rainfall observations.

### Integration

The merged table retains all 433 CGWB rows from 2010–2025 and maps every row to a rainfall cell. Its prior-window features use sums from dates `t-7` through `t-1`, `t-30` through `t-1`, `t-60` through `t-1`, and `t-90` through `t-1`. Recalculation matched every value. No future rainfall leakage or accidental row multiplication was found in the existing merged file.

The rainfall extraction CSV also contains `rainfall_7d_mm`, `rainfall_30d_mm`, `rainfall_60d_mm`, and `rainfall_90d_mm`, which are rolling windows ending on and including the rainfall row's date. Do not substitute these same-day features for the strictly prior merged features in forecasting.

IMD `TIME` values are daily calendar labels; the metadata does not establish the within-day accumulation interval. The daily observation-date convention must be confirmed or clearly stated before interpreting same-date rainfall.

## Paths, duplicates, scripts, and missing items

- `04_Processed_Data/CGWB/Location_Resolution/` does not exist. The existing resolution files and GeoJSON are in `04_Processed_Data/Location_Resolution/`.
- Thirteen byte-identical file groups were found by SHA-256. They are duplicate processed CGWB CSV/README copies between `04_Processed_Data/CGWB/` and the misspelled `04_Processed_Data/CGWB_FIltered/`. No files were deleted.
- The in-scope file inventory found no zero-byte files. `07_Machine_Learning/` was empty before this audit; no model training outputs were present.
- `01_Research/`, `02_Literature/`, and the `05_GIS/GeoLibre/` and `05_GIS/QGIS/` folders contain no files. The documentation folder previously contained only `Resource.md`.
- Several older scripts use paths relative to the current working directory, so they require launching from the project root. The new audit script resolves its root from `__file__`.
- The existing `AQUAVISTA_2010_2025_duplicate_well_date_review.csv` is a legacy filename for coordinate/date repeats; coordinates are not confirmed wells. The updated review script writes a clearly named coordinate/date report.
- The heuristic visual-column extractor `scripts/extract_cgwb_vadodara.py` returned zero Vadodara rows for `January_2026_CGWD.pdf`, despite 35 rows in the curated master. Its audit now reports that known case as `REQUIRES_REVIEW`. Its `cgwb_vadodara_raw.csv` and `cgwb_vadodara_deduplicated.csv` outputs are supplemental and must not replace the curated 802-row master.
- Per-PDF `.txt` files in `04_Processed_Data/CGWB/by_pdf/` are generated from the curated master, not independently re-extracted PDF page text. They preserve source row fields and explicitly note that page references are unavailable. The January 2026 Vadodara section was directly located on PDF pages 108–109, but the master does not map each row to a page.
- No package lock/requirements manifest or source-page verification map was found.

## Research interpretation

The observations are irregular and predominantly May measurements (708 of 802 overall); January, August, and November account for 52, 37, and 5 records. The 2010–2025 subset has 433 observations and 47 conflicting coordinate/date groups. Coordinates are not confirmed well identifiers.

Exploratory Pearson correlations between groundwater depth and the four antecedent rainfall windows are weakly negative in the current 433-row merged table (approximately −0.18 to −0.20); the conflict-free coordinate/date subset is approximately −0.15 to −0.18. These are descriptive statistics only and are sensitive to sampling season, sparse observations, shared cells, and unresolved identities.

Under the explicitly provisional screen of at least eight single-record coordinate dates across four or more years, 23 coordinate locations pass. Only one coordinate series meets the stricter screen of at least eight clean observations, one observation month, and every gap between 330 and 400 days; that series has only 13 annual observations. These are screening counts, not confirmed eligible wells. The coverage table reports interval statistics only among single-record coordinate/date observations; repeated same-day rows remain in the conflict tables.

Descriptive trends and measurement-month summaries are feasible with caveats. Rainfall association analysis is exploratory and limited by conflicts, sparse observations, and 0.25° rainfall. A validated forecasting baseline requires station-identity and conflict review. Wavelet-enhanced gradient boosting is **not currently justified**: the sample is sparse, irregular, and identity-uncertain, and the one regular annual coordinate series is far too short for a robust wavelet model. No advanced models were trained.

## Audit outputs

- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_QC_status.json`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_QC_summary.csv`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_project_file_inventory.csv`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_duplicate_file_hashes.csv`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_CGWB_coordinate_date_QC.csv`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_IMD_netcdf_audit.csv`
- `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_CGWB_IMD_row_retention_check.csv`
- `06_Exploratory_Analysis/charts/`

See [AQUAVISTA_QC_DECISIONS.md](./AQUAVISTA_QC_DECISIONS.md), [AQUAVISTA_RESEARCH_READINESS.md](./AQUAVISTA_RESEARCH_READINESS.md), and [AQUAVISTA_NEXT_STEPS.md](./AQUAVISTA_NEXT_STEPS.md) for action decisions.
