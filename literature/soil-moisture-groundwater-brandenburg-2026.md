# Soil Moisture and Groundwater Levels — Brandenburg (2026)

**Citation:** Eckert, M.-C., & Rudolph, A. (2026), “Soil moisture as a key predictor for regional groundwater levels: a deep learning study from Brandenburg, Germany,” *Environmental Research: Water* 2, 015007. Published 20 February 2026. [Publisher/DOI](https://doi.org/10.1088/3033-4942/ae4266). Open access, CC BY 4.0.

**Problem/area:** Tests whether soil moisture helps a regional model predict groundwater levels in Brandenburg, Germany, by representing vadose-zone storage and delayed recharge.

**Data:** 217 filtered wells in the uppermost unconfined aquifer. Weekly groundwater-level series start between 1991 and 2004 and end 31 December 2024; target is elevation above mean sea level. Daily temperature, rainfall and relative humidity are available on a 1 km grid; daily soil moisture at 0–30, 0–60 and 0–90 cm is also gridded at 1 km. Remaining groundwater gaps were filled with PCHIP interpolation.

**Methods/split:** 1D-CNN-LSTM ensemble vs ANN and 1D-CNN; 58-week windows. Chronological test period: 2019–2024; 2018 included in training. Across wells: 204,686 training, 17,600 validation, 17,596 optimisation and 70,525 test samples.

**Reported median results (10 ensemble members):** with soil moisture, R² 0.72, RMSE 0.11 m, rRMSE 11.67%, NSE 0.59; without soil moisture, R² 0.62, RMSE 0.12 m, rRMSE 12.88%, NSE 0.49. Soil moisture at 0–90 and 0–30 cm ranked highly in SHAP. Four wells had R² below 0.1; extreme low levels were sometimes overestimated.

**Data/code:** [Author code](https://github.com/marie202/GWL_and_Soil_Moisture); [processed data, Zenodo](https://zenodo.org/records/17233232). These are paper-reported results, not Ajay’s results.

**Project implication:** Consider soil moisture as an optional ablation only if a free Gujarat product is available and aligned with verified groundwater observations. Do not assume German weekly results transfer to Gujarat quarterly data. SHAP does not prove causality.