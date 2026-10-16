# Spatial effects in groundwater-quality modelling

Mogaraju (2026), Discover Geoscience. DOI: https://doi.org/10.1007/s44288-026-00404-w.

The paper compares 19 regression models on CGWB 2019 and 2023 groundwater-quality data, with and without latitude/longitude. The authors report moderate prediction R² (about 0.44–0.51) and changes in explanation metrics and feature rankings when spatial coordinates are included. This is adjacent to our groundwater-level task, not direct evidence about groundwater-level forecasting.

Practical lesson: spatial autocorrelation can affect generalization and feature attribution. Keep independent test metrics separate from SHAP explanations, consider held-out-well/spatial-block validation where feasible, and do not interpret SHAP as causal proof. The authors' custom diagnostic should be critically assessed rather than adopted automatically.

Full text: https://link.springer.com/article/10.1007/s44288-026-00404-w
