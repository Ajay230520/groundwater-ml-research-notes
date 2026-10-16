# Groundwater Research Scan — 16 October 2026 (Part 2)

This note summarizes additional groundwater recharge and groundwater-quality papers identified during the 16 October literature scan. It records research questions, datasets, methods, findings, limitations and possible lessons for the forecasting project.

## Paper 3 — Recharge mapping with uncertainty analysis

Shehab, Z. N., Faisal, R. M., & Jamil, N. R. (2026), *Scientific Reports*, published 17 August. DOI: https://doi.org/10.1038/s41598-026-64353-7. [Article](https://www.nature.com/articles/s41598-026-64353-7) · [PDF](https://www.nature.com/articles/s41598-026-64353-7_reference.pdf).

**Problem/method:** Map recharge suitability in the Al-Khazer watershed, Iraq, and test stability under uncertain inputs. Uses groundwater depth from 88 wells (2024), twelve conditioning factors, ALOS PALSAR DEM, Sentinel-2 LULC, Landsat lineaments and station data. Forest-based Classification and Regression in ArcGIS Pro; perturbations of ±5%, ±10%, ±20%, 100 simulations each.

**Findings:** Test AUC 0.907; training AUC 0.912; reported R² about 0.88, RMSE about 3.4, MAE about 2.75. Stable map area decreased from 88.80% at ±5% perturbation to 70.21% at ±20%.

**Limitations/reuse:** One basin and 88 wells; input perturbation does not capture every uncertainty; no external-basin validation reported in the abstract. ArcGIS Pro is proprietary. Reusable lesson: report stability/uncertainty, not only a single score. For our project, per-well/season errors and split sensitivity are more feasible.
