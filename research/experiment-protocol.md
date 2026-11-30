# Proposed Experiment Protocol

**Status:** Draft; revise after data audit and supervisor discussion.

## Target

Define target as groundwater depth below ground level or water-level elevation, units/datum, observation frequency, forecast horizon, eligible wells and dates. Do not claim monthly performance if primary observations are quarterly.

## Experiment ladder

| ID | Inputs/model | Question |
|---|---|---|
| E0 | Naive or seasonal-naive | Minimum benchmark |
| E1 | Lagged groundwater + rainfall/meteo; regression or tree | Do historical values help? |
| E2 | E1 + rolling/cumulative summaries | Do temporal summaries help? |
| E3 | E2 + causal/rolling wavelet features | Do wavelets add value? |
| E4 | E2 + static spatial/hydrogeological attributes | Do spatial attributes help? |
| E5 | E2 + optional feature groups | Are gains additive or redundant? |
| E6 | Best feasible model on held-out wells | Does it generalize spatially? |

Use the same eligible rows and splits where possible; report when features change the eligible dataset.

## Splitting and leakage

Keep final test data later in time than training. Use validation or rolling-origin/blocked validation for settings. Do not randomly shuffle time-series rows for the primary future test. If enough wells exist, hold out entire wells for spatial generalization. Fit imputers, scalers, feature selection and tuning only on training data. Feature creation must not use future target observations. Full-series wavelet transforms may leak future information; document and test causal/rolling/expanding-window construction.

## Metrics

Report MAE and RMSE at minimum, plus R² and NSE when suitable. R² can be negative or unstable on held-out data. Report by well/season where possible and inspect residuals and missingness. Interpret metrics alongside the baseline and split.

## Ablation

Fix split and target; train baseline; add one feature group at a time; keep tuning budgets comparable; compare on identical test observations; report gains, no gains or degradation honestly.

## Explainability and run log

SHAP explains model predictions, not physical causality. Check correlated features and stability, compare explanations with hydrogeological context and note disagreements. Record data version/hash, eligible wells/dates, target/horizon, splits, feature transformations, seeds/package versions, settings, metrics, predictions and limitations.

## Stop conditions

Do not add advanced architectures, full MODFLOW or a dashboard until data access, units/frequency, a working naive baseline and leakage checks are established.


## Optional extension: AlphaEarth annual embeddings (added 30 November 2026)

Treat AlphaEarth as a separate optional spatial feature ablation, not a replacement for observed groundwater or hydro-climatic predictors.

- Earth Engine collection: `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`; 64 learned dimensions per 10 m pixel (`A00`–`A63`). The dimensions form a joint latent vector and are not individually interpretable physical measurements.
- For a target observation in calendar year Y, use the most recent fully completed annual embedding, normally Y−1. Do not use year Y's annual composite for an observation earlier in Y because it may contain post-observation satellite data.
- Compare E3 (baseline plus verified hydrogeological/spatial attributes) with E4 (E3 plus all 64 AEF dimensions) on the same wells, rows, target horizon and chronological split. Report sample-coverage differences if rows are lost during extraction.
- Keep the initial extraction simple: sample the 64 bands at verified well coordinates; preserve well ID, embedding year, CRS and retrieval metadata. Buffer aggregation is a later sensitivity experiment, not the default.
- Report MAE/RMSE and per-well/season errors where feasible. If the well count is small, use feature reduction/regularization only within training folds and avoid overfitting.
- AEF is not groundwater depth, pumping, recharge or soil moisture measurement. SHAP on an embedding dimension is not a physical causal explanation.
- Check current collection years and Earth Engine access at run time. GCS documentation reports provider-pays; do not assume direct GCS access is zero-cost.

**Execution status:** documentation/design only. No AEF pixels have been sampled and no model has been trained or evaluated.

Official documentation: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL ; https://developers.google.com/earth-engine/guides/aef_on_gcs_readme
