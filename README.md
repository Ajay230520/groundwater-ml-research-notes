# Groundwater ML Research Notes

A structured learning and research workspace for an M.E. Software Engineering project on groundwater-level forecasting and explainable AI.

**Owner:** Ajay Muniya  
**Institution:** L.D. College of Engineering, Ahmedabad, Gujarat, India  
**Programme:** M.E. Software Engineering  
**Academic year:** 2026–2027  
**Status:** Learning and feasibility stage; no validated modelling study yet.

## Working research direction

The proposal title is **Spatio-Temporal Groundwater Level Forecasting Using Wavelet-Enhanced Gradient Boosting and Explainable Artificial Intelligence (XAI)**. A more descriptive title under consideration is **Hydrogeologically Informed Spatiotemporal Groundwater-Level Forecasting Using Causal Wavelet Features, Gradient Boosting and Explainable AI**. The latter remains provisional until data feasibility and the research gap are verified.

## Supervisor progress package

- [Research progress report (15 October 2026)](docs/research-progress-report-2026-10-15.md)
- [Annotated research-paper reading notes](literature/annotated-reading-notes.md)

## Start here

- docs/research-overview.md — scope and decisions
- learning/progress-tracker.md — learning progress and next steps
- learning/notes/statistics-probability.md — beginner notes
- learning/notes/correlation-covariance.md — latest statistics lesson
- research/data-inventory.md — dataset feasibility checklist
- research/experiment-protocol.md — proposed evaluation design
- research/evidence-synthesis.md — cross-paper findings and implications
- literature/literature-matrix.csv — candidate literature leads

## Research integrity

- Fictional teaching data are not real observations.
- Do not claim model performance before reproducible evaluation.
- Do not claim novelty just from combining familiar algorithms.
- SHAP and correlation do not prove causality.
- Separate directly observed measurements from reconstructed or imputed estimates.
- Prevent temporal leakage in feature generation, preprocessing and validation.

## Current status (2026-10-15)

Learning has covered groundwater basics, descriptive statistics, probability, random variables/distributions, covariance, correlation and a basic pandas example. No verified project dataset is documented and no model has been trained or evaluated on verified real observations. Wavelets and SHAP remain future learning/implementation topics.


## Latest research update (30 November 2026)

- [Research progress report — AlphaEarth feasibility and experiment plan](docs/research-progress-report-2026-11-30.md)
- [AlphaEarth groundwater feasibility note](literature/alphaearth-groundwater-feasibility-2026-11-30.md)

AlphaEarth is an optional 64-dimensional annual satellite-embedding feature group. Its usefulness for groundwater forecasting is untested. No groundwater dataset has yet been audited and no model results are available.


## AQUAVISTA interactive explainer

The interactive Vadodara groundwater explainer is published as [index.html](./index.html). It includes location/year exploration, a well-depth illustration, model comparison, a guessing activity and a quiz.

Pilot results and limitations: [AQUAVISTA_FINAL_SUBMISSION.md](./AQUAVISTA_FINAL_SUBMISSION.md). The model results CSV and run summary are in [research-results](./research-results/).

**Research caveats:** coordinate locations are proxies rather than confirmed CGWB well identities; PDF extraction needs visual verification; the wavelet stage was not run; the reported pilot advantage over persistence is not established by the location-clustered bootstrap interval. This explainer is educational, not an operational groundwater decision tool.
