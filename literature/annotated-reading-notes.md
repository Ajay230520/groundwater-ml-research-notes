# Annotated Reading Notes — Groundwater Forecasting and Data

**Checked:** 15 October 2026  
**Purpose:** Extract practical lessons for the project. This is an initial targeted review, not yet a systematic literature review. Verify the full paper and metadata before citing in a final thesis.

## 1. Zeydalinejad et al. (2026) — performance and limitations of ML models

**Citation:** Zeydalinejad, N. et al. (2026). “Performance and Limitations of Machine Learning Models for Groundwater Level Prediction Using Hydro-Climatic Variables.” *Earth Systems and Environment*. https://doi.org/10.1007/s41748-026-01281-6  
**Access:** Open-access article and publisher PDF link on the publisher page: https://link.springer.com/article/10.1007/s41748-026-01281-6

### What the source reports
- Compares ANN, LSTM, SVR and Random Forest with wavelet-enhanced versions.
- Uses monthly hydro-climatic data from 11 observation wells in the Lower Otter Catchment, UK, covering 2011–2023.
- Holds out the final four years for validation.
- Reports highly site-specific validation performance; the abstract gives validation R² values ranging from below 0.1 to above 0.9.
- Reports that wavelet transforms did not consistently improve results.
- Reports seasonal differences and reduced reliability around some lithological boundaries.

### Relevance to our project
- Wavelet-enhanced Gradient Boosting must be compared with the same model without wavelets.
- Keep a chronological holdout and report per-well/season performance where feasible.
- Avoid a novelty claim based only on using wavelets and ML together.
- Consider a held-out-well test if the Gujarat data contain enough wells.
- A two-month lag in the UK study is site-specific; do not copy it as a Gujarat assumption.

### Limitations for transfer
The study area is a UK catchment with particular geology and hydrology. Its best lag and seasonal behaviour cannot be assumed to hold in Gujarat. The paper states data may be made available on request, so do not assume its raw data are downloadable.

## 2. Solanki et al. (2026) — Indian monthly groundwater dataset

**Citation:** Solanki, H. et al. (2026). “Development of a monthly groundwater well observation dataset in India.” *Scientific Data*. https://doi.org/10.1038/s41597-026-08089-z  
**Data record:** https://zenodo.org/records/19806950  
**Access:** Open access.

### What the source reports
- Covers 1996–2021.
- Combines quarterly groundwater observations from 4,514 wells.
- Uses imputation for missing quarterly observations and Chow–Lin temporal disaggregation to produce monthly values.
- The source explains that monthly values were developed from quarterly records with substantial gaps.

### Relevance to our project
- A potentially valuable zero-cost national dataset candidate.
- Could support exploratory coverage checks and possibly a sensitivity analysis.
- Need to verify whether the files cover the intended district/wells, the licence, and the meaning of each variable.
- The primary evaluation should preferably distinguish directly observed measurements from imputed/disaggregated estimates. Do not describe all monthly values as directly measured.

## 3. Nazari et al. (2025) — EMD and wavelet LSTM

**Citation:** “Groundwater level forecasting using empirical mode decomposition and wavelet-based long short-term memory (LSTM) neural networks.” *Groundwater for Sustainable Development*, 28, article 101397 (February 2025). https://doi.org/10.1016/j.gsd.2024.101397  
**Access:** Publisher search record identifies the article as open access.

### What the available publisher summary reports
- Evaluates EMD and wavelet-based LSTM variants on groundwater time series.
- Reports EMD-LSTM outperforming WL-LSTM and a single LSTM in its studied wells, with reductions in forecasting error reported for two wells.

### Relevance and caution
This supports studying decomposition methods as existing approaches, not claiming that wavelet-enhanced ML is itself new. The reported improvements are specific to that paper's data and design; we must not transfer its percentages to our study. Read the full paper for split design, leakage safeguards and metrics before relying on more detailed claims.

## 4. “Groundwater level forecasting with machine learning models: A review” (2024)

**Citation:** *Water Research*, 252, 121249. https://doi.org/10.1016/j.watres.2024.121249

### What the available publisher summary reports
- A review of 142 Web of Science articles from 2017–2023.
- Covers ANN, ANFIS, SVR, evolutionary methods, deep learning, ensembles and hybrid models.
- Discusses best practices and potential research opportunities.

### Relevance
This is a starting point for broadening the search and checking what has already been tried. The full review should be read and its inclusion/search methods recorded before treating it as a systematic evidence base for our specific research gap.

## 5. Official Indian data sources

### Central Ground Water Board (CGWB)
- Monitoring and yearbooks: https://www.cgwb.gov.in/ground-water-level-monitoring
- Data access page: https://cgwb.gov.in/old_website/GW-data-access.html

The official monitoring page describes groundwater depth as depth below ground level and lists annual/state yearbooks and quarterly data extracts. It also links India-WRIS. Actual files still need to be inspected and provenance/terms recorded.

### National Water Data Portal / NWIC
- Manual quarterly groundwater data: https://nwdp.nwic.gov.in/dataset/gwl-manual-quarterly-central-ground-water-board-department
- Hourly telemetry catalogue: https://www.nwdp.nwic.gov.in/en/dataset/ground-water-level-telemetry-hourly-central-ground-water-board-cgwb

The manual-quarterly page lists Gujarat-related resources and describes groundwater level in metres. The portal's catalogue may list resources across different time periods; check the actual file dates and metadata instead of inferring coverage from the page title.

## Cross-paper synthesis

1. Wavelets are an optional hypothesis to test, not a guaranteed improvement.
2. Baselines and time-aware validation matter more than algorithm complexity.
3. Groundwater behaviour and model performance can vary by well and season.
4. Data provenance and observation frequency are central methodological choices.
5. Reconstructed monthly data should be labelled as such.
6. Explanations from correlation or SHAP are not causal proof.
7. The project’s specific gap must be grounded in comparisons of prior data, features, splits, target, metrics and limitations—not merely a new combination of method names.

## Reading status

This note is based on publisher abstracts/pages and official data portal descriptions checked for this progress update. It is **not** a claim that all full texts or supplementary data have been downloaded and examined. The PDF download attempts in the current environment failed, so no paper PDF is being redistributed in this repository at present.
