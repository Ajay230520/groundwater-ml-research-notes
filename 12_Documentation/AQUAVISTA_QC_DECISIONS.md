# AQUAVISTA QC Decisions

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"

These are conservative preparation decisions. The audit preserves raw observations and reports uncertainty rather than cleaning it away.

| Issue | Observed evidence | Decision | Status |
|---|---|---|---|
| Exact duplicate CGWB rows | 3 duplicate row copies in 802-row master | Tag and retain in master. The existing clean-candidate file omits only these three copies; use its status as provisional, not as the raw source. Verify the original pages before considering exclusion. | REQUIRES_REVIEW |
| Coordinate/date conflicts | 77 full-period groups / 154 rows; 47 groups / 94 rows in 2010–2025 | Keep every reading. Do not average, select, or call these confirmed duplicate wells. They may reflect multiple wells at rounded coordinates or transcription/source issues. | REQUIRES_REVIEW |
| Same value repeated at a coordinate/date | 6 full-period groups | Do not automatically call them exact duplicate wells. Exact full-row duplication is a separate check. | REQUIRES_REVIEW |
| Missing block/village | 18 January 2026 rows; coordinates/depth/source row are present | Retain names as missing. Existing polygon-derived suggestions are administrative and provisional; do not overwrite source names. | REQUIRES_REVIEW |
| Provisional location key | 69 exact coordinate pairs full period; 40 in 2010–2025 | Use `COORD-<lat>_<lon>` only as a stable coordinate-based analysis key. It is not a confirmed well or CGWB station ID. | PROVISIONAL |
| Village spellings | 22 `Segwa Choukii` occurrences normalized to `Segwa Chowki` | Preserve both `original_village_name` and `village_name`; do not infer well identity from the standardized name. | PROVISIONAL |
| Depth anomaly | 77.63 mbgl exceeds 1.5-IQR fence 54.175 mbgl | Retain and compare with its original PDF page. A statistical fence is not a physical invalidity rule. | REQUIRES_REVIEW |
| Geographic screening | One row outside the pre-existing broad box: Padra / Chokari at 23.22111, 72.93111 | Retain and verify against official district boundaries and PDF coordinates. A bounding box is not a district polygon. | REQUIRES_REVIEW |
| Source traceability | All rows name a source PDF and preserve row text; no page field | Do not claim page-level verification. Add verified PDF page identifiers before final scientific release. | REQUIRES_REVIEW |
| Rainfall mapping | 69 coordinate pairs map to 12 nearest cells; maximum distance about 17.38 km | Retain the selected mapping and report distance. Interpret as gridded regional rainfall, not point rainfall. | PROVISIONAL |
| High daily rainfall | 13 unique selected grid-cell days exceed 200 mm; max 294.66113 mm | Keep values; review original NetCDF cell/date and units. Do not clip or winsorize in QC. | REQUIRES_REVIEW |
| Rainfall missingness | No missing/negative values at selected cells; first N−1 inclusive rolling features are missing by construction | No fill is needed for daily values. Do not replace missing early-window sums with zero. | VERIFIED |
| Existing filtered folder | 13 byte-identical processed file groups in `CGWB` and `CGWB_FIltered` | Leave both directories untouched. Treat the latter as a duplicate copy, not an independent dataset. | VERIFIED |
| Heuristic PDF extraction | Supplemental parser returned zero rows for January 2026, while curated master attributes 35 | Report the parser limitation explicitly. Use curated rows for this audit, with page-level source verification still outstanding. | REQUIRES_REVIEW |
| Integrated rainfall timing | All 433 merged rows retained; four prior features match independently recomputed windows | Keep `prior` features, which use t−N through t−1. Do not substitute rainfall CSV features that include date t. | VERIFIED |

“Conflict-free” in the audit means only one CGWB record at the exact recorded coordinate/date. It is not equivalent to a validated well identity, verified source transcription, or scientifically clean observation.
