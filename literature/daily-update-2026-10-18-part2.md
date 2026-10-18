# Evidence Notes — 18 October 2026 (continued)

## What changed

- **New to the matrix:** Eckert & Rudolph (2026), DOI 10.1088/3033-4942/ae4266. In 217 Brandenburg wells, the authors report median R2 0.72 with soil moisture vs 0.62 without; median RMSE 0.11 m vs 0.12 m. Test period 2019-2024; weekly groundwater data; some gaps PCHIP-imputed. Full notes: [soil moisture paper](soil-moisture-groundwater-brandenburg-2026.md).
- **New to the matrix:** Boomika et al. (2026), DOI 10.3389/frai.2026.1958933. The Chennai RF-LSTM paper reports RMSE 0.38 m, MAE 0.29 m and R2 0.96. Its methods describe IoT sensing while its data statement points to quarterly CGWB data; sample counts and sampling details remain unclear. Full notes: [Chennai paper](chennai-rf-lstm-groundwater-2026.md).
- **Existing lead, full text reviewed:** Doll et al. (2026), DOI 10.5194/gmd-19-2657-2026. In 100 Brandenburg series using meteorological-only inputs, blocked CV was most representative and single out-of-sample validation most uncertain in that setup. Not a universal rule.
- **Existing lead, abstract verified:** Jeong et al. (2026), DOI 10.1016/j.watres.2026.126321. Transfer learning was tested across 62 South Korean wells with leave-one-well-out evaluation and 1/2/3-year target-well data scenarios. Exact metrics and code availability were not in the accessible abstract.

## Project implication

No title change yet. Wavelet + ML + SHAP alone is insufficient novelty. Keep baseline-first experiments, chronological testing, leakage checks and per-well/season reporting. Distinguish observed readings from imputed/reconstructed data; SHAP/correlation do not prove causality. Next action remains to obtain and audit one official Gujarat/Vadodara groundwater file before choosing optional soil-moisture or AlphaEarth features.

**AlphaEarth:** annual 64-band embeddings (2017-2025) are optional learned spatial context, not direct groundwater or soil-moisture measurements. If tested, use the previous completed year and compare as an ablation. Official documentation: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL.

No project model has been trained on verified data. PDF downloads were attempted but failed in this runtime; the connected GitHub tools support text writes only, so no PDF was uploaded.