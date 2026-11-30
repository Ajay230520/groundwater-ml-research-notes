# Data Inventory and Feasibility Checklist

**Updated:** 15 October 2026  
**Status:** Candidate sources located; data files have not yet been downloaded and inspected for this project.

## Candidate official groundwater sources

| Source | What the official page indicates | Next verification needed |
|---|---|---|
| [CGWB Ground Water Level Monitoring](https://www.cgwb.gov.in/ground-water-level-monitoring) | Monitoring-well data, state yearbooks and compiled quarterly measurements; describes depth below ground level | Obtain actual Gujarat/Vadodara files, confirm years, well identifiers, units, licence and missingness |
| [CGWB data access page](https://cgwb.gov.in/old_website/GW-data-access.html) | Links to India-WRIS and historical data extracts | Check whether direct downloads still work and record retrieval date |
| [National Water Data Portal — manual quarterly GWL](https://nwdp.nwic.gov.in/dataset/gwl-manual-quarterly-central-ground-water-board-department) | Catalogue lists Gujarat-related quarterly groundwater resources, including historic and newer period entries | Download actual relevant resource, inspect dates, schema, units, station count and provenance |
| [Solanki et al. (2026) monthly India dataset](https://doi.org/10.1038/s41597-026-08089-z), [Zenodo record](https://zenodo.org/records/19806950) | Monthly dataset for 1996–2021 based on quarterly observations from 4,514 wells; missing values imputed and quarterly data disaggregated | Check state/district coverage, exact files, licence, observed vs estimated fields, and whether the dataset is suitable for primary or sensitivity use |

## Important frequency decision

Do not assume that monthly values reconstructed from quarterly observations are equivalent to monthly field measurements. If the main data are quarterly, the honest primary task may be forecasting the next quarterly observation. Monthly reconstructed data could be used for exploratory/sensitivity analysis only if their construction is clearly documented.

## Data audit template

For every candidate file, record:
- Exact title, URL, provider and access date.
- Licence/terms of use and redistribution conditions.
- File name, file format, version/checksum and download method.
- State, district, coordinates and number of unique wells.
- Start/end dates and actual observation frequency.
- Target variable definition, units and datum (depth below ground level vs elevation).
- Missing values, duplicate records, impossible values and gaps by well.
- Whether records are observed, imputed, interpolated or temporally disaggregated.
- Decision: primary candidate, sensitivity-only, or rejected, with reason.

## Feasibility gate

No model training should begin until at least one dataset has been obtained and its contents, provenance, units, coverage and temporal structure have been verified.


## Optional spatial covariate: AlphaEarth Foundations (checked 30 November 2026)

- Official Earth Engine collection: https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL
- 10 m annual satellite embedding; each pixel has 64 learned dimensions (A00–A63). These dimensions are joint latent features, not individually interpretable physical variables and not direct groundwater observations.
- Google GCS documentation: https://developers.google.com/earth-engine/guides/aef_on_gcs_readme. It states CC BY 4.0 and required attribution (“The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind.”); the GCS bucket is provider-pays as of July 2026. Prefer Earth Engine and verify account access/quotas.
- Year availability differs between the current catalogue summary and GCS documentation; inspect the actual Earth Engine collection years at extraction time.
- Feasibility requirements: verified well coordinates, stable IDs, observation dates, an Earth Engine point sampling workflow, and a temporal join using the prior fully completed calendar year's embedding.
- Do not join same-year annual embeddings to within-year target observations: annual composites can include satellite observations acquired after the groundwater measurement.
- Status: documentation checked; no AEF pixels extracted and no model experiment run. This is an optional feature candidate, not yet a validated data source for the project.


## Uploaded data audit (30 November 2026)

See [full audit](dataset-audit-2026-11-30.md). Three CGWB Gujarat files and one India monthly ZIP were inspected.

- 1991–2020-labelled CSV: 75,201 rows; actual dates 1996-01-05 to 2020-11-30; 1,617 station names; 440 duplicate rows under station-name + timestamp key; all RL_MSL values empty.
- 2021–2025-labelled CSV: 6,704 rows; actual dates 2021-01-10 to 2023-08-30; 1,069 station names; 37 target values missing; 35 duplicate rows; all RL_MSL values empty.
- 2026–2030-labelled CSV: zero observations (header only).
- Vadodara across populated files: 4,470 rows, 79 station names, 70 distinct coordinate pairs; 1996-01-05 to 2023-05-30.
- Monthly ZIP: 4,514 monthly well files, each 311 months from 1996–2021; mean `is_gapfilled` fraction ~70.9%, as described in the ZIP README's gap-filling and Chow–Lin disaggregation workflow.

**Data decision:** raw quarterly CGWB observations are the primary target candidate; the reconstructed monthly series is not direct monthly observation data. Duplicate/conflicting station-date groups and station identity must be resolved before modelling. No model has been trained.
