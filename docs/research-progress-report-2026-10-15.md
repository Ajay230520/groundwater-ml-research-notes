# Research Progress Report for Supervisor

**Date:** 15 October 2026  
**Student:** Ajay Muniya  
**Programme:** M.E. Software Engineering, L.D. College of Engineering, Ahmedabad  
**Course context:** Machine Learning  
**Guide:** Prof. Tushar Champaneria  
**Hydrogeology consultation:** Akash Singh, M.Sc. Geology, Senior Geologist  
**Project status:** Literature-informed planning and foundational learning; dataset feasibility and empirical modelling remain pending.

## 1. Working title

**Current proposal title:** *Spatio-Temporal Groundwater Level Forecasting Using Wavelet-Enhanced Gradient Boosting and Explainable Artificial Intelligence (XAI).*

**Refined working title under consideration:** *Hydrogeologically Informed Spatiotemporal Groundwater-Level Forecasting Using Causal Wavelet Features, Gradient Boosting and Explainable AI.*

The refined title is provisional. It should be finalized only after checking the availability, temporal frequency and spatial coverage of suitable groundwater observations and completing a defensible literature-gap analysis.

## 2. Problem understanding

Groundwater level varies over time and between wells. Potential drivers include rainfall and other hydro-climatic variables, seasonal effects, abstraction/pumping, aquifer conditions, lithology and connections with surface water. Machine-learning models can learn empirical relationships, but predictive performance may vary considerably by well, season and hydrogeological setting.

The project's intended contribution is therefore not merely to combine Wavelets, Gradient Boosting and SHAP. It is to test, under leakage-safe validation, whether additional temporal/multiscale and hydrogeologically informed features improve predictions beyond a transparent baseline—and to report where the model does not work well.

## 3. Work completed so far

### A. Foundational learning

The following concepts have been introduced and practised using small, explicitly fictional examples:

- Groundwater basics, including depth below ground level versus water-level elevation.
- Descriptive statistics: mean, median, range, variance and standard deviation.
- Basic probability, complements, conditional probability and independence.
- Random variables and probability distributions.
- Covariance and Pearson correlation.
- Basic pandas DataFrame use, including mean, covariance and correlation methods.

A fictional four-row example used rainfall values [0, 10, 20, 30] mm and groundwater depth [8, 7, 6, 5] m. It gives population covariance −12.5 and Pearson correlation −1. This was a teaching example designed to show the arithmetic; **it is not real groundwater evidence and must not be cited as a research finding**.

### B. Research planning

- Defined the core scope as groundwater-level forecasting and cautious driver analysis.
- Proposed an experiment ladder beginning with naive/seasonal-naive baselines, followed by lagged groundwater and hydro-climatic predictors, rolling/cumulative features, optional wavelet features and optional static spatial/hydrogeological attributes.
- Identified chronological evaluation as the primary approach, with held-out-well evaluation if the number and coverage of wells permit.
- Identified data leakage, imputation, inconsistent observation frequency, reconstructed data and overclaiming causal explanations as key risks.
- Created repository notes for data inventory, experimental protocol, reproducibility, research gap and learning progress.

### C. Literature and data-source reconnaissance

Initial web-based source verification identified:
- An open-access 2026 study comparing models with and without wavelet transforms across 11 UK observation wells.
- An open-access 2026 Indian monthly groundwater dataset paper describing data from 4,514 wells, with missing quarterly values imputed and quarterly records disaggregated to monthly values.
- Official CGWB and National Water Data Portal pages that list groundwater monitoring data, including Gujarat quarterly resources.
- A 2024 review of groundwater-level forecasting ML research based on 142 articles.

These sources are summarized in the annotated reading notes and literature matrix in this repository.

## 4. Key literature-derived insights

1. **Wavelet gains are not guaranteed.** Zeydalinejad et al. (2026) found that wavelet-enhanced variants did not consistently outperform their non-wavelet counterparts. This directly supports treating wavelets as an ablation experiment rather than assuming they improve accuracy.
2. **Performance is site- and season-dependent.** The same study reports substantial variation in validation performance across 11 wells and seasonal differences. Reporting only an overall metric could hide failure at particular wells or times of year.
3. **Use time-aware validation.** The 2026 study trained on the first eight years and evaluated on the subsequent four years. Our project should similarly keep future observations unseen during model development.
4. **Distinguish observed from reconstructed data.** Solanki et al. (2026) describe an Indian monthly dataset built from quarterly observations at 4,514 wells, with missing quarterly values imputed and values disaggregated to monthly frequency. This is a useful candidate, but the resulting monthly values are not equivalent to independently measured monthly observations.
5. **Official data are a practical starting point.** CGWB and the National Water Data Portal list quarterly groundwater-level resources and Gujarat-related entries. The actual files still need to be downloaded or accessed, inspected, and checked for licence, well coverage, date span, units and missingness.

## 5. Working research question

Does adding causally constructed multiscale features and hydrogeologically relevant spatial/environmental predictors improve groundwater-level forecasting beyond naive and conventional temporal/hydro-climatic baselines, when evaluated on future observations and, where feasible, wells excluded from training?

This remains a hypothesis to test, not a result.

## 6. Proposed experiment sequence

| Stage | Experiment | Purpose |
|---|---|---|
| E0 | Naive / seasonal-naive baseline | Establish the minimum benchmark |
| E1 | Lagged groundwater and available hydro-climatic inputs | Test conventional time-series predictors |
| E2 | Rolling and cumulative summaries | Test additional temporal context |
| E3 | E2 plus causally generated wavelet features | Test whether wavelets add value |
| E4 | E2 plus verified static spatial/hydrogeological features | Test added value of contextual attributes |
| E5 | Best justified combined feature set | Test combined value without assuming improvement |
| E6 | Held-out-well test, if data permit | Assess spatial transferability |

Use a chronological train/validation/test design. All imputation, scaling, feature selection and tuning must be learned from training data only. Features must not use future observations. Full-series wavelet decomposition can leak future information, so causal/rolling or expanding-window construction must be designed and documented.

## 7. Data feasibility: current status

**Not yet completed:** actual dataset download, file inspection, state/district/well coverage audit, unit/datum confirmation, missingness analysis and licence confirmation.

Candidate first source: [CGWB groundwater-level monitoring and yearbooks](https://www.cgwb.gov.in/ground-water-level-monitoring). The [National Water Data Portal manual quarterly groundwater dataset](https://nwdp.nwic.gov.in/dataset/gwl-manual-quarterly-central-ground-water-board-department) lists Gujarat-related quarterly resources. These listings are leads, not proof that a suitable Vadodara/Ahmedabad dataset has been successfully obtained.

Secondary candidate: [Solanki et al. (2026), Indian monthly groundwater well dataset](https://doi.org/10.1038/s41597-026-08089-z), with a [Zenodo record](https://zenodo.org/records/19806950). Check geographic coverage, licence, provenance and the distinction between measured, imputed and disaggregated values before use.

## 8. Current limitations and risks

- No verified project dataset is recorded yet.
- No real-data model has been trained or evaluated.
- No empirical results, accuracy claims or groundwater-driver findings are available.
- The research gap is provisional; prior studies already combine wavelets and ML, and recent work explicitly reports inconsistent wavelet gains.
- SHAP describes model-attributed contributions; it does not establish physical causation.
- A monthly target must not be claimed solely by interpolating/disaggregating quarterly data without explicitly acknowledging that construction.
- Spatial/hydrogeological attributes should only be included if reliable, aligned data are available and there is sufficient time to evaluate them.

## 9. Immediate next steps

1. Download/access the official Gujarat quarterly groundwater data and inspect actual file contents.
2. Record source URL, retrieval date, licence/terms, wells, dates, frequency, units, datum, missingness and observed-versus-estimated status.
3. Decide with the supervisor whether the defensible target is quarterly or monthly and whether the study area should be Gujarat, Vadodara, Ahmedabad or a smaller data-supported region.
4. Establish a naive baseline before implementing advanced methods.
5. Complete a verified literature matrix with full metadata, validation design, data source, findings and limitations.
6. Run controlled ablations only after data and baseline checks.

## 10. Questions for supervisor discussion

- Which study area is acceptable if data coverage is insufficient for Vadodara alone?
- Should the primary task use directly observed quarterly data, with the reconstructed monthly dataset used only for sensitivity analysis?
- Is the primary contribution expected to be methodological (leakage-safe feature ablation) or applied (a data-supported regional case study)?
- What minimum set of experiments is appropriate for the available time?
- Can the domain expert help validate aquifer/well context and the physical interpretation of model behaviour?

## References

1. Zeydalinejad, N. et al. (2026). “Performance and Limitations of Machine Learning Models for Groundwater Level Prediction Using Hydro-Climatic Variables.” *Earth Systems and Environment*. https://doi.org/10.1007/s41748-026-01281-6. Open access.
2. Solanki, H. et al. (2026). “Development of a monthly groundwater well observation dataset in India.” *Scientific Data*. https://doi.org/10.1038/s41597-026-08089-z. Open access; data record: https://zenodo.org/records/19806950.
3. “Groundwater level forecasting using empirical mode decomposition and wavelet-based long short-term memory (LSTM) neural networks.” *Groundwater for Sustainable Development* (2025), article 101397. https://doi.org/10.1016/j.gsd.2024.101397. Open access.
4. “Groundwater level forecasting with machine learning models: A review.” *Water Research* (2024), 252, 121249. https://doi.org/10.1016/j.watres.2024.121249. Review of 142 articles.
5. Central Ground Water Board. “Ground Water Level Monitoring.” https://www.cgwb.gov.in/ground-water-level-monitoring.
6. National Water Data Portal / NWIC. “Ground Water Level (Manual - Quarterly), Central Ground Water Board.” https://nwdp.nwic.gov.in/dataset/gwl-manual-quarterly-central-ground-water-board-department.

**Integrity statement:** This document reports learning, planning and literature reconnaissance. It does not claim completion of dataset validation, model training, empirical evaluation or a confirmed research novelty.
