# AQUAVISTA — Vadodara Groundwater Research

This repository now includes an interactive explainer at the repository root (index.html).

## Current pilot results (from the uploaded research package)
- 546 May readings across 45 coordinate-proxy locations (1994–2025).
- 222 forecasting samples: 160 training samples (target years through 2020), 62 test samples (2021–2025) across 18 locations.
- Best tested model: Ridge regression using temporal features only.
- Test RMSE: 2.888 m; NSE: 0.875.
- Persistence baseline RMSE: 3.635 m.
- The location-clustered bootstrap interval for the RMSE difference includes zero, so the improvement over persistence is not statistically established.
- Adding rainfall or location features did not improve the best result.
- Wavelet stage was not run.

## Important limitations
Coordinate-derived locations are not confirmed official well identities. CGWB PDF extraction still requires visual verification. The current pilot is not an operational groundwater decision tool. Do not use it to choose drilling locations or pumping quantities.

## Results files
- research-results/metrics.csv
- research-results/summary.json

## Interactive explainer
The site is served from index.html. Model values and historical readings are the values supplied in the uploaded explainer, and should be interpreted with the research report's limitations.
