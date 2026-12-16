# AQUAVISTA Data Provenance

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"

## Source-to-analysis lineage

### Groundwater

1. Nine original CGWB PDFs are stored in `03_Raw_Data/CGWB/`.
2. The curated source table is `04_Processed_Data/CGWB/AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv` (802 rows). It retains source PDF names, normalized and original date values, source row text, and parsing status.
3. `scripts/standardize_cgwb_villages.py` creates `AQUAVISTA_CGWB_Vadodara_standardized_working.csv`. It retains the original village value and only maps `Segwa Choukii` to `Segwa Chowki` (22 rows). It does not assign station IDs.
4. `04_Processed_Data/CGWB/QC_Review/` contains prior reviews and a 799-row clean candidate. The original 802-row master remains preserved; the clean candidate excludes three exact duplicate row copies only, and does not resolve coordinate/date conflicts.
5. The reproducible audit script creates the QC-tagged data, coordinate-date review, provisional coordinate-location screen, and per-source `.txt` exports in `06_Exploratory_Analysis/` and `04_Processed_Data/CGWB/by_pdf/`.

**Traceability limitation:** The curated master does not contain PDF page numbers, and no verified row-to-page key was found. The per-PDF `.txt` exports are generated from curated CSV rows by `source_pdf`; they are not direct page transcriptions. The separate heuristic `scripts/extract_cgwb_vadodara.py` is not canonical: it failed to parse Vadodara from `January_2026_CGWD.pdf` in its last observed run and produced a different 1,406-row supplemental table. Its output must not overwrite or replace the curated master.

### Rainfall

1. Sixteen annual IMD NetCDF files reside in `03_Raw_Data/Rainfall/IMD/`.
2. `scripts/extract_imd_vadodara_rainfall.py` extracts daily `RAINFALL` at the nearest 0.25° cell for each of the 69 coordinate pairs in the CGWB working table.
3. The rainfall CSV contains 403,236 location/date rows, equivalent to 69 coordinate pairs over 5,844 calendar days. There are only 12 unique selected grid cells; rainfall values are consequently repeated for wells sharing a cell.
4. The audit independently compares every selected cell/year series with the NetCDF source: 192 of 192 match. It reports the nearest-cell distances, missing/negative values, extremes, and annual time continuity.

### Integration

`scripts/build_cgwb_imd_dataset.py` restricts CGWB observations to the 2010–2025 rainfall coverage, aggregates daily rainfall by grid cell, computes rolling sums, shifts each sum by one daily row, maps each groundwater coordinate to its grid cell, and joins on grid cell plus observation date. The resulting 433-row file was verified against the standardized CGWB subset: every observation is retained, no row multiplication is present, and every rainfall feature matches an independent recomputation using only prior date labels.

The rainfall CSV's own `rainfall_Nd_mm` columns end on the current rainfall date. The merged `rainfall_Nd_prior_mm` columns instead end on the day before the groundwater observation. Preserve that distinction.

## Transformation and reproducibility notes

- Dates are normalized to ISO form in the curated table; raw date text remains available.
- The village alias is reversible from `original_village_name`.
- No groundwater observation is interpolated, averaged, or dropped by the audit.
- Rainfall nearest-grid mapping is deterministic from recorded coordinates and the NetCDF grid. A 0.25° cell is a regional proxy, not a station measurement.
- The audit and charts can be regenerated with `py scripts\aquavista_complete_data_audit.py` from any current directory.
- Existing scripts other than the new audit commonly use paths relative to the current working directory. Launch those from the project root.
- The project has no dependency lock/requirements file. The audit uses the already-installed Python, pandas, NumPy, xarray, and Matplotlib stack; PDF extraction scripts also use PyMuPDF.

## Preserve raw and derived layers

Do not alter source PDFs or NetCDF files. Preserve the 802-row master and the original rainfall and merged CSVs. Treat the audit's QC-tagged, conflict-free candidate, and per-PDF text files as derived views with provenance, not replacements for their source files.
