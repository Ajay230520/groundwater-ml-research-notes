# Research Progress Report — 30 November 2026

**Student:** Ajay Muniya  
**Programme:** M.E. Software Engineering, L.D. College of Engineering, Ahmedabad  
**Guide:** Prof. Tushar Champaneria  
**Hydrogeology consultation:** Akash Singh, M.Sc. Geology, Senior Geologist  
**Status:** Literature and experiment design update. AlphaEarth feasibility investigated; no groundwater dataset has been audited and no empirical model run has been completed.

## 1. New development: Google DeepMind AlphaEarth Foundations

Google's AlphaEarth Foundations produces annual Satellite Embedding layers available through Google Earth Engine as `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`. The current Earth Engine catalogue describes global 10 m embeddings, one 64-dimensional vector per pixel, with annual layers covering calendar years 2017–2024 in the catalogue summary. Google's GCS documentation, updated more recently, states annual files are available for 2017–2025 inclusive. Check the Earth Engine collection's actual available years at extraction time rather than assuming all years are present in every interface.

Each pixel contains 64 learned dimensions (`A00`–`A63`). They encode multi-source Earth-observation context and are not individually interpretable as rainfall, soil moisture, geology, land use or groundwater. The complete 64-dimensional vector should be treated as a joint feature representation. Google describes the product as integrating multiple observation streams including optical, radar, LiDAR and environmental/contextual sources.

Official references:
- Earth Engine catalogue: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL
- GCS data and licence documentation: https://developers.google.com/earth-engine/guides/aef_on_gcs_readme
- Introductory tutorial: https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction
- AlphaEarth paper: https://arxiv.org/abs/2507.22291

The GCS documentation states CC BY 4.0 and requires attribution: “The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind.” It also states that the GCS bucket is provider-pays as of July 2026. Therefore use Earth Engine access first; do not assume direct GCS access is free. Earth Engine account/project eligibility and quotas should be checked before extraction.

## 2. Relevance to groundwater-level forecasting

AlphaEarth may provide learned spatial context around monitoring wells. It could capture surface/landscape patterns associated with land cover, irrigation, built-up expansion, vegetation, terrain and other multi-source Earth-observation signals. This is potentially useful as an additional feature group when testing whether wells in different settings respond differently.

However:
- It does not measure groundwater level or pumping directly.
- Individual embedding dimensions do not have physical labels.
- SHAP attribution to an embedding dimension cannot be translated into a physical driver without additional analysis.
- A predictive gain would demonstrate usefulness for this dataset and validation design, not causal influence or universal benefit.
- Annual embeddings are not temporally fine-grained enough to resolve within-year changes.

## 3. Critical temporal leakage safeguard

Each annual embedding summarizes observations over a calendar year. If predicting a groundwater observation during year Y, using the embedding for year Y may include satellite information acquired after the groundwater observation date. This creates post-outcome information leakage.

**Primary conservative design:** for a prediction made during year Y, use the most recent fully completed annual embedding (typically Y−1), and document the information cut-off. For observations at the end of a year, the same prior-year rule remains conservative and easy to reproduce.

A same-year embedding may be considered only for a retrospective mapping task where the target date occurs after the complete embedding period, not for genuine within-year forecasting. Do not mix these tasks.

## 4. Proposed controlled experiment

The AlphaEarth test is an extension of the existing baseline ladder, not a replacement for it.

| ID | Feature group | Purpose |
|---|---|---|
| E0 | Naive / seasonal-naive groundwater forecast | Minimum benchmark |
| E1 | Groundwater lags + available hydro-climatic predictors | Conventional baseline |
| E2 | E1 + rolling/cumulative temporal summaries | Temporal context |
| E3 | E2 + verified static hydrogeological/spatial attributes | Domain context |
| E4 | E3 + previous-completed-year AlphaEarth 64-D vector | Test added satellite embedding value |
| E5 | Best eligible baseline + causally constructed wavelet features | Separate wavelet ablation |

Use the same wells, target observations, forecast horizon and chronological test period for E3 versus E4 wherever possible. If AlphaEarth extraction changes the eligible sample due to missing pixels, report both the common-row comparison and coverage difference. Keep model/tuning budget comparable. Begin with a regularized/simple tree-based model; do not add more model families until data support the experiment.

Minimum metrics: MAE and RMSE. Report results by well and season if sample sizes allow. Add held-out-well testing only if enough wells and spatial coverage exist.

## 5. Extraction and data preparation plan

1. Obtain a groundwater table with stable well IDs, coordinates, observation dates, target values and units.
2. Audit direct measurements versus imputed/reconstructed values, frequency, missingness, coordinate quality and licence.
3. Convert well coordinates to a point feature collection; retain source CRS and coordinate provenance.
4. In Earth Engine, filter the annual embedding collection to the required years and sample the 64 bands at each well point.
5. Export a table keyed by well ID and embedding year. Preserve all 64 dimensions and the year field.
6. Join to groundwater observations using the prior-completed-year rule.
7. Verify sample counts, nulls, duplicate well-year rows, spatial coverage and year availability.
8. Freeze the resulting table/version and record retrieval date, script version and data lineage before modelling.

Do not average embeddings over arbitrary buffers without a reasoned spatial scale. A point sample is the initial reproducible baseline; a buffer sensitivity analysis can be added later if well-coordinate uncertainty and spatial support are understood.

## 6. Current execution status — important

**Research/documentation run completed:** official AlphaEarth documentation was checked and the experimental design was added to the repository.

**Not executed:** no Earth Engine extraction, no well-point sampling, no join to groundwater observations, no training, no prediction, no metric calculation and no SHAP analysis. The project still has no verified groundwater dataset audited in this workspace. Therefore there are no AlphaEarth model results to report.

## 7. Immediate next actions

1. Obtain and audit CGWB/NWDP groundwater observations with well coordinates and dates for a feasible study area.
2. Confirm whether Earth Engine access is available under the user's academic account/project and inspect actual annual collection years for Gujarat.
3. Extract prior-year AlphaEarth vectors only after the groundwater data audit.
4. Establish E0–E3 before E4 so the added value of AlphaEarth can be isolated.
5. Discuss with the supervisor whether annual spatial context is scientifically appropriate for the chosen observation frequency and forecast horizon.

## 8. Research integrity

This update does not claim AlphaEarth improves groundwater forecasts. Embeddings are predictive covariates, not direct physical measurements. SHAP is model attribution, not causal proof. Annual embeddings must not introduce post-observation information. No real-data model has been trained in this update.


## 11. Dataset audit update — uploaded files inspected (30 November 2026)

Four files were uploaded and structurally audited: three Gujarat CGWB quarterly CSVs and one India monthly groundwater ZIP. Full findings are in [Dataset Audit — Uploaded CGWB Gujarat and India Monthly Files](../research/dataset-audit-2026-11-30.md).

Key results:
- The nominal 1991–2020 CSV has 75,201 rows and 1,617 station names, but actual observations start 5 January 1996 and end 30 November 2020.
- The nominal 2021–2025 CSV has 6,704 rows and 1,069 station names, but actual observations end 30 August 2023; 37 target values are missing.
- The nominal 2026–2030 CSV is empty (header only).
- Across the two populated files, Vadodara has 4,470 records, 79 station names and 70 unique coordinate pairs, with observations from January 1996 to May 2023.
- Duplicate station-date records require resolution: 440 duplicate rows in the older file and 35 in the newer file; many groups contain conflicting target values.
- The India monthly ZIP contains 4,514 well-level monthly files with 311 rows each (1996–2021). The README documents gap-filling and Chow–Lin disaggregation; the mean gap-filled fraction is about 70.9%. It is derived data, not direct monthly monitoring at every month.

**Decision:** CGWB quarterly observations are the primary target candidate; Vadodara is promising but needs station identity, duplicate and continuity audits. The monthly ZIP is supplementary/sensitivity-only until a reliable station crosswalk and provenance checks are established. No model was trained.
