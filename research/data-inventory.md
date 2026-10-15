# Data Inventory and Feasibility Checklist

**Status:** Pending; no dataset is verified in this repository.

## Record for each candidate

Dataset/source title and official URL; provider; access date; licence/terms; geographic coverage and coordinates; frequency and date range; number of wells/stations; variable, units and datum; missingness/duplicates; observed vs estimated status; spatial resolution; file format/retrieval steps; version/hash; decision to use, use for sensitivity only, or reject.

## Candidate source categories

| Data | Candidate | Status and caution |
|---|---|---|
| Groundwater observations | CGWB and India-WRIS portals | Verify well count, frequency, units, access and licence |
| National monthly dataset | Solanki et al. (2026), DOI 10.1038/s41597-026-08089-z; Zenodo record 19806950 | Verify files, Gujarat coverage and licence; monthly values may be reconstructed from quarterly data |
| Rainfall | IMD gridded data or other open products | Align spatially and temporally |
| Temperature / evapotranspiration | Verified public meteorological or satellite products | Record units, resolution and period |
| Terrain | Public DEM products such as SRTM, subject to terms | Include only if useful |
| Geology/aquifer | Official maps or expert-validated data | Consult domain expert |
| Land cover | Suitable public remote-sensing products | Optional; include only if resolution and period align |

## Feasibility gates

1. Can observations be accessed legally and freely?
2. Are there enough observations per well for the forecast horizon?
3. Are there enough wells for a held-out-well test?
4. Are units, datums and frequency consistent?
5. Are predictors available for matching periods and locations?
6. How much missingness exists, and can it be handled without leakage?
7. Can directly observed values be separated from reconstructed estimates?

Prefer genuine observed groundwater measurements for the primary test set. If reconstructed data are used, label them and perform sensitivity analysis where feasible.
