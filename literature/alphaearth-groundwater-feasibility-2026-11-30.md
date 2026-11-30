# AlphaEarth Foundations — Groundwater Research Feasibility Note

**Checked:** 30 November 2026  
**Decision:** Promising optional spatial feature group; do not treat as a groundwater measurement or assume predictive gain.

## What it is

Google DeepMind's AlphaEarth Foundations produces annual Satellite Embedding images. Earth Engine collection: `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`. The catalogue describes 10 m pixels, each represented by 64 learned dimensions (`A00`–`A63`). The vector jointly represents multi-source Earth-observation context. Individual dimensions are not named physical variables and should not be interpreted as rainfall, soil moisture, lithology or groundwater.

Google's GCS documentation says annual files for 2017–2025 inclusive; the Earth Engine catalogue summary currently describes 2017–2024. Confirm actual collection availability in the extraction script and record the query date. GCS is marked provider-pays as of July 2026, so prefer Earth Engine and check account access/quotas.

## Why it may matter

A well's surroundings may differ in land-surface and landscape characteristics that influence the observed groundwater response. AEF may offer a compact learned representation of some of that context. Test it as an optional feature group after a groundwater-only/hydro-climatic baseline exists.

## Risks

- No direct groundwater level, pumping or well construction measurements.
- Latent dimensions are not individually interpretable.
- Annual composite contains information across the whole calendar year. Using year Y's embedding for a target observation earlier in year Y can leak future satellite information.
- 64 extra features can overfit when well count is small.
- Spatial resolution does not mean groundwater response is truly local to a single 10 m pixel; aquifer processes and well capture areas may be much larger.

## Proposed temporal rule

For a groundwater observation in calendar year Y, use the embedding for the most recent fully completed year, normally Y−1. This is conservative and avoids using post-observation imagery from the same annual composite. Document any alternative timing rule before modelling.

## Controlled ablation

Compare E3 (existing temporal features plus verified hydrogeological/spatial features) with E4 (E3 plus all 64 prior-year AEF dimensions) on identical wells, observations, forecast horizon and chronological test period. Report coverage changes if embedding pixels are missing. Use MAE/RMSE, per-well and seasonal errors where feasible. Hold out entire wells if there are enough wells.

## Reproducible extraction checklist

- Verify point coordinates, CRS, well IDs and coordinate quality.
- Query the annual collection and print available years.
- Sample A00–A63 at well locations; retain well ID and embedding year.
- Export a table and inspect missing values, duplicate well-year records and coverage.
- Join using prior-completed-year logic.
- Record Earth Engine script, retrieval date, data version, licence/attribution and export metadata.

## Official sources

- Earth Engine data catalogue: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL
- GCS dataset details and CC BY 4.0 attribution: https://developers.google.com/earth-engine/guides/aef_on_gcs_readme
- Introduction/tutorial: https://developers.google.com/earth-engine/tutorials/community/satellite-embedding-01-introduction
- Brown et al., *AlphaEarth Foundations: An embedding field model for accurate and efficient global mapping from sparse label data*: https://arxiv.org/abs/2507.22291

## Attribution

“The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind.”

## Status

Documentation reviewed and experiment design prepared. No Gujarat extraction, groundwater join, model training or evaluation has been performed. No predictive benefit is established.
