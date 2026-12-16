# AQUAVISTA Model Feasibility Reassessment

**Investigation date:** 2026-12-09  
**Status:** **REQUIRES_REVIEW** for forecasting; **NOT_AVAILABLE** for wavelet-enhanced station-level modelling at present.

## Verified temporal coverage

The curated master has 802 observations, 69 exact coordinate pairs, and dates from 1994-05-01 to 2026-01-10. It does not contain confirmed well identifiers. In 2010–2025 there are 433 rows over 40 coordinate pairs, including 47 conflicting coordinate-date groups affecting 94 rows. The remaining 339 rows are single-record coordinate-date entries; that does not make the locations confirmed wells.

| Actual groundwater date month | 2010–2025 rows |
|---|---:|
| January | 17 |
| May | 374 |
| August | 37 |
| November | 5 |

May accounts for 374/433 observations. No monthly or daily groundwater time series was established. The daily frequency of the separate IMD rainfall dataset is not groundwater sampling frequency.

For intervals, the review treats each distinct coordinate/date as a date event and retains every source observation separately. The single-record coordinate-date events in 2010–2025 have 339 observations. Across coordinate proxies, the pooled median gap is 365 days; the 90th percentile is 730 days and the maximum is 3,378 days. These pooled statistics conceal sparse locations and do not imply a regular annual panel. The distribution and per-coordinate interval fields are in [AQUAVISTA_TEMPORAL_COVERAGE.csv](../06_Exploratory_Analysis/audit_outputs/AQUAVISTA_TEMPORAL_COVERAGE.csv).

## Series screening

The screen is deliberately explicit and provisional:

- **Permissive candidate:** at least 8 single-record coordinate-date observations over at least 4 calendar years.
- **Regular annual candidate:** the permissive screen plus one measurement month and every gap between 330 and 400 days.

Under these rules, 23 of the 40 coordinate proxies pass the permissive screen. Only one passes the regular-annual screen; it has 13 annual observations. It remains a coordinate proxy, not a confirmed well. The thresholds are screening rules—not guarantees of adequate training/validation data.

## Feasibility

| Objective | Assessment |
|---|---|
| Descriptive groundwater summaries | **PROVISIONAL** — possible if raw readings and conflicts remain visible and results are labelled by coordinate proxy. |
| Seasonal/measurement-period comparison | **PROVISIONAL** — strongly imbalanced toward May; not a balanced monthly seasonal record. |
| Rainfall association | **PROVISIONAL** — antecedent rainfall join was verified in Phase 1, but groundwater timing is sparse, identities unresolved, and IMD grid cells are coarse proxies. Do not claim causation. |
| Forecasting baseline | **REQUIRES_REVIEW** — first obtain identity crosswalk and page-review conflicts; then only consider next-observation prediction on any series with a defensible chronology and enough holdout events. |
| Wavelet-enhanced Gradient Boosting | **NOT_AVAILABLE / NOT JUSTIFIED** — one annual coordinate series with 13 observations is insufficient for robust decomposition, model fitting, and independent temporal validation. Most locations are much sparser or conflict-affected. |
| SHAP/XAI | **NOT_AVAILABLE** — no validated model or defensible station-level validation set exists. Explanations would not be causal evidence. |

## Scientific safeguards and validation direction

Do not interpolate groundwater labels or treat daily rainfall records as daily groundwater targets. Do not average conflicting readings. Keep repeated/conflicting source rows until station identity and PDF evidence clarify them. Never use a random row split.

If sufficient data are later obtained, use chronological forward/rolling-origin validation within confirmed wells and separate spatial holdouts by well. Compare persistence/last-observation and simple seasonal baselines before gradient boosting. Fit all preprocessing and decomposition using training-only information; do not decompose the complete series before the split. Report per-fold well/event counts and uncertainty. Apply SHAP only after model validation and describe it as model attribution, not hydrogeological causation.

## Data required before reconsidering wavelets

Obtain confirmed station IDs and coordinates, unambiguous observation dates/values, page-level source links, a regular and sufficiently long cadence per well, and a documented measurement convention. To support subannual dynamics, request actual monthly or higher-frequency groundwater measurements from the responsible official agency; do not manufacture those values from seasonal observations.
