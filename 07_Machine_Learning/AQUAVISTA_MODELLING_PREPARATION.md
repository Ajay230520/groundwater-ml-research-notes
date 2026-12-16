# AQUAVISTA Modelling Preparation

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"

**Status: REQUIRES_REVIEW. No model has been trained.**

The 2010–2025 merged data contain 433 observed groundwater readings at 40 coordinate pairs. There are 47 coordinate/date groups with conflicting readings (94 rows); coordinates are not confirmed well IDs. The audit's 23 provisional baseline candidates use a permissive screen of at least eight single-record coordinate/date observations over at least four years. This is a screening list, not an approved training set or a claim that those coordinates are individual wells.

The machine-readable candidate table is `AQUAVISTA_provisional_baseline_location_candidates.csv` in this folder. Full coverage, conflicts, and interval diagnostics are in `06_Exploratory_Analysis/audit_outputs/AQUAVISTA_location_coverage_and_series_screen.csv`.

## Do not train yet

- Resolve station identity, source pages, exact duplicates, and conflicting coordinate/date values first.
- Keep conflicting observations in the source/QC tables; do not average them.
- Do not interpolate daily CGWB groundwater targets.
- Do not use random row splits.
- Do not use the rainfall CSV's inclusive same-day rolling sums as antecedent predictors. Use only merged `rainfall_Nd_prior_mm`, which ends at t−1.
- Do not run full-series wavelet decomposition before temporal splitting.

Only one of the 40 provisional coordinate series passes the strict screen of at least eight unambiguous observations, one measurement month, and every interval between 330 and 400 days. It has 13 annual readings and no confirmed well identity; that is not enough to justify the proposed wavelet-enhanced model.

## First experiments after QC closure

1. Define target timing as the next actual reading at a confirmed well.
2. Use persistence and simple seasonal/mean baselines.
3. Evaluate with forward chronological/rolling-origin splits; separately hold out stations for spatial generalization.
4. Keep each station's observations in one spatial group and report per-fold stations, records, and conflicts.
5. Consider boosted-tree baselines only if the resulting sample size supports them.
6. Consider wavelets only if sufficiently long, regular station series become available; fit transforms within training folds or use a causal transform.
7. Use SHAP only after model validation and describe it as attribution, not causality.
