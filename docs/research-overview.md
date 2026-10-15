# Research Overview and Decisions

**Updated:** 2026-10-15  
**Status:** Proposal and feasibility stage

## Problem

Groundwater levels vary across time and locations. Potential influences include rainfall, seasonality, extraction, aquifer properties, lithology, terrain and land use. Machine learning may forecast future observations and inspect which inputs contribute to predictions. Feasibility depends on accessible, consistent observations and matching predictor data.

## Research question

Does combining lagged groundwater and hydro-climatic features with hydrogeologically relevant spatial variables and causally generated multiscale features improve seasonal groundwater-level forecasting beyond simple baselines, especially on future observations and, where data permit, unseen wells?

This is a working question, not a confirmed novelty claim.

## Objectives

1. Verify free/open groundwater observations and relevant predictor data for a defensible study area.
2. Build a reproducible baseline with chronological splits.
3. Evaluate lagged groundwater and hydro-climatic predictors.
4. Test rolling/cumulative and optional wavelet features through controlled ablation.
5. If data support it, evaluate generalization to held-out wells.
6. Use SHAP cautiously to inspect model-attributed contributions.
7. Document uncertainty, limitations and reproducibility.

## Scope

**Core:** groundwater-level/depth forecasting, time-series and hydro-climatic features, model comparison, leakage-safe validation and cautious explanation.

**Optional if data/time permit:** static spatial attributes, held-out-well evaluation, wavelet ablation, small GIS visualization.

**Out of scope for the initial month:** a second groundwater-quality objective, treating recharge-potential suitability as measured recharge, full MODFLOW integration, complex deep learning before a baseline, and dashboard/mobile development before feasibility.

## Method cautions

Confirm depth below ground level versus water-level elevation, units, datum and frequency. Monthly reconstructed values are not direct observations. Use chronological evaluation and fit preprocessing on training data only. Full-series wavelet transforms can leak future information. Correlation and SHAP are not causal proof. Report MAE/RMSE and inspect per-well or seasonal results where possible.

## Decisions for supervisor

Confirm study area and horizon after the data audit; agree on minimum baseline and validation; decide whether held-out-well evaluation is required; prioritize methodological versus application contribution; confirm scope for the deadline.
