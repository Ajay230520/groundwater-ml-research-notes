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
