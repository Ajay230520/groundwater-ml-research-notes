# Evidence Synthesis for the Groundwater ML Project

**Updated:** 16 October 2026  
**Purpose:** Durable synthesis across the learning notes, proposal, dataset reconnaissance and literature scans. This is a living working document, not a systematic review.

## Project status

- Foundational study completed so far: groundwater depth vs elevation; descriptive statistics; probability and conditional probability; random variables/distributions; covariance/correlation; basic pandas summaries.
- Literature reconnaissance: groundwater prediction, wavelet/ML ablation, Indian groundwater datasets, recharge mapping, spatial explainability, integrated hydrogeology and sustainable groundwater context.
- **Not completed:** verification/download and audit of a project dataset; training or evaluation of a model on verified real groundwater observations; confirmed research gap.
- Repository evidence: [learning progress](../learning/progress-tracker.md), [data inventory](data-inventory.md), [experiment protocol](experiment-protocol.md), [annotated literature](../literature/annotated-reading-notes.md), [16 Oct scan](../literature/daily-update-2026-10-16.md), [scan index](../literature/scan-index-2026-10-16.md).

## Cross-cutting findings

### 1. Do not assume wavelets improve performance

The 2026 study “Performance and Limitations of Machine Learning Models for Groundwater Level Prediction Using Hydro-Climatic Variables” reports that wavelet variants did not consistently outperform their non-wavelet counterparts across 11 UK observation wells. A decomposition + LSTM study is also an existing line of work.

**Project implication:** Wavelets are a hypothesis to test through ablation, not a promised contribution. Compare the same baseline/model with and without wavelet features on the same eligible rows and the same chronological split. If they do not help, report that result honestly.

### 2. Existing Indian studies overlap with the proposed ingredients

The Hiran Basin study (2026) already investigates seasonal groundwater-level prediction in India using rainfall, temperature, lagged groundwater observations, tree ensembles/ANN/SVR, chronological validation and SHAP.

**Project implication:** Wavelet + Gradient Boosting + SHAP alone is not enough to establish novelty. A possible contribution is a rigorous, leakage-safe comparison of causally generated multiscale features and verified hydrogeological attributes, with spatial generalization where data permit. This is provisional until a systematic paper comparison verifies the gap.

### 3. Observation frequency and data provenance constrain the target

The 2026 Indian monthly groundwater dataset paper describes 4,514 wells and a monthly series constructed from quarterly observations, with imputation and temporal disaggregation.

**Project implication:** Monthly reconstructed values are not equivalent to direct monthly measurements. Audit source fields and provenance. If reliable direct observations are quarterly, a quarterly forecasting target may be more defensible than claiming monthly prediction. Reconstructed data may be considered separately for exploratory/sensitivity analysis.

### 4. Spatial potential/recharge maps are not temporal groundwater-level forecasts

Recent GIS/AHP/infiltration/VES papers map groundwater potential or recharge suitability; separate studies investigate nitrate or coastal water quality. Their targets, measurements and validation differ from forecasting groundwater level.

**Project implication:** Use them to motivate hydrogeological features and understand processes, not to inflate the project's scope. Keep water quality and recharge-potential mapping outside the core objective unless the supervisor explicitly changes the scope and suitable data exist.

### 5. Spatial and seasonal heterogeneity matters

Recent studies report substantial variation in model performance across wells and seasons, and spatial coordinates can alter model explanations in groundwater-quality prediction.

**Project implication:** Report MAE/RMSE overall and by well/season when possible. If there are enough wells, reserve entire wells for a held-out spatial test. Avoid relying on random row splits alone for a future forecasting claim.

### 6. Explanations are not causal proof

Correlation describes association; SHAP attributes contributions to a fitted model. Neither alone establishes physical causation. Correlated inputs can change feature rankings and explanations.

**Project implication:** Describe results as model-attributed importance. Interpret them against hydrogeological knowledge and state uncertainty; do not claim that rainfall or any other feature causes a level change solely from SHAP.

### 7. Uncertainty and reproducibility should be visible

A 2026 recharge-mapping paper explicitly perturbs input layers and reports map stability decreasing as perturbation increases. This is a different task, but it illustrates that maps and model outputs depend on input uncertainty.

**Project implication:** At minimum, report data limitations, split sensitivity and per-well errors. If feasible, add simple sensitivity checks; do not adopt complex uncertainty tooling before a valid baseline.

### 8. Zero-budget and deadline constraints favour a simple ladder

LLM-driven hyper-heuristic optimization is a new research direction but may add API cost, latency and complexity. It is not a priority for this project.

**Project implication:** Prioritize open data, a naive/seasonal-naive baseline, lagged features, chronological evaluation and one tree-based model. Add wavelets, SHAP and static spatial features only after data feasibility and baseline checks.

## Recommended experiment ladder

1. **E0:** naive or seasonal-naive baseline.
2. **E1:** lagged groundwater and available hydro-climatic variables.
3. **E2:** rolling/cumulative summaries.
4. **E3:** E2 + causal/rolling wavelet features; compare against the same split and eligible rows.
5. **E4:** E2 + verified hydrogeological/spatial attributes.
6. **E5:** justified combined feature set.
7. **E6:** held-out-well test if the well count and coverage support it.

Keep all preprocessing, imputation, feature selection and tuning within training data. Full-series wavelet transforms can leak future information. Do not use future target values to create features.

## Data feasibility checklist

Before modelling, document:
- source URL, retrieval date, licence/terms and file hash;
- well/station identifiers, coordinates, district and count;
- dates, actual frequency, target definition, units and datum;
- missingness and duplicates by well/time;
- whether values are measured, imputed, interpolated or temporally disaggregated;
- predictor availability and alignment with target observations.

Priority candidates: official CGWB/NWDP Gujarat quarterly resources; the 2026 Indian monthly dataset only after checking licence, coverage and observed-vs-reconstructed provenance.

## Immediate priority

**Obtain and audit one suitable dataset.** Until this is done, do not claim model results or finalize the title/novelty statement. Discuss target frequency, study area and minimum validation plan with the supervisor after the audit.

## Core sources to track

- Zeydalinejad et al. (2026), wavelet ML limitations: https://doi.org/10.1007/s41748-026-01281-6
- Solanki et al. (2026), Indian monthly groundwater dataset: https://doi.org/10.1038/s41597-026-08089-z; https://zenodo.org/records/19806950
- Ali et al. (2026), Hiran Basin groundwater prediction: https://doi.org/10.1007/s43621-026-04584-w
- Warsi et al. (2026), Deccan basalt groundwater potential/recharge mapping: https://doi.org/10.1007/s44288-026-00756-3
- Shehab et al. (2026), uncertainty in recharge mapping: https://doi.org/10.1038/s41598-026-64353-7
- Mogaraju (2026), spatial explainability for nitrate prediction: https://doi.org/10.1007/s44288-026-00404-w
- Kumari et al. (2026), coastal aquifer and seasonal water quality: https://doi.org/10.1038/s41598-026-58151-4
- Li et al. (2026), LLM-assisted groundwater prediction optimization: https://doi.org/10.1038/s41598-026-52801-3
- CGWB monitoring: https://www.cgwb.gov.in/ground-water-level-monitoring
- NWDP manual quarterly groundwater data: https://nwdp.nwic.gov.in/dataset/gwl-manual-quarterly-central-ground-water-board-department

## Source quality note

Paper summaries should be upgraded from publisher abstracts to full-text review before final thesis citation. The latest scan did not establish that the actual PDFs had been downloaded and uploaded. Only upload full text where access and redistribution are permitted and the tooling supports binary files.


## 9. AlphaEarth Foundations as an optional spatial feature group (30 November 2026)

Google's annual Satellite Embedding collection provides 10 m pixels represented by 64 learned dimensions. These dimensions summarize multi-source Earth-observation context and are not individually interpretable physical measurements. This may offer spatial context around wells, but it is not a groundwater measurement and does not directly measure pumping or recharge. The Earth Engine catalogue and GCS documentation should both be checked at extraction time because their displayed year coverage differs; GCS documentation states 2017–2025 inclusive, while the catalogue summary describes 2017–2024. The GCS bucket is provider-pays as of July 2026, so Earth Engine is the first access route to investigate.

The main temporal risk is post-outcome leakage: an annual composite for year Y can include satellite observations acquired after a groundwater observation earlier in Y. Use the previous fully completed annual embedding (normally Y−1) for a target in year Y. Compare the same baseline with and without all 64 dimensions on identical observations and chronological splits; report missing-pixel coverage changes. SHAP on latent dimensions is model attribution and cannot identify physical drivers by itself.

**Status:** official documentation reviewed; no well dataset audit, Earth Engine extraction, model training or empirical evaluation has been performed. AlphaEarth remains an optional hypothesis to test after groundwater data feasibility.

Sources: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL ; https://developers.google.com/earth-engine/guides/aef_on_gcs_readme ; https://arxiv.org/abs/2507.22291


## 10. Uploaded dataset evidence (30 November 2026)

The uploaded Gujarat CGWB files provide a stronger path to a real-data study than the previous catalogue-only reconnaissance. The populated quarterly files contain 81,905 rows in total, with actual date coverage 1996-01-05 to 2023-08-30. The nominal 2026–2030 CSV is empty. The Vadodara district subset has 4,470 rows across 79 station names and 70 distinct coordinate pairs, ending 2023-05-30. This makes Vadodara a plausible candidate, but not yet a confirmed modelling cohort: station identity, duplicate/conflicting station-date rows, and per-well temporal continuity require QC.

The India monthly ZIP includes 4,514 monthly well files from 1996–2021. Its README explicitly documents gap-filling and Chow–Lin temporal disaggregation from quarterly CGWB observations. Each file has 311 months; the average fraction marked gap-filled is about 70.9%. Therefore this is a derived monthly product and must not be described as 311 months of direct monthly field measurements. A verified crosswalk to the separate Gujarat CGWB station names has not been established.

**Decision:** use the raw quarterly Gujarat CGWB records as the primary target candidate, after duplicate and station identity resolution. Consider the monthly product only as a supplementary sensitivity dataset with explicit reconstructed-data labelling. Do not claim 1991–2025 coverage from the filenames: actual uploaded observations are 1996–2023. Full audit: [dataset-audit-2026-11-30.md](dataset-audit-2026-11-30.md).
