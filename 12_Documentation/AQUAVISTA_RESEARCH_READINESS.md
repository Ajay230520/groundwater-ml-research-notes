# AQUAVISTA Research Readiness

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"  
**Overall status:** **REQUIRES_REVIEW**. The project is suitable for carefully qualified descriptive exploration, but not yet for claims of validated station-level forecasting.

## Readiness by research objective

| Objective | Status | Assessment |
|---|---|---|
| Descriptive groundwater trend analysis | PROVISIONAL | 802 observations and 69 coordinate locations span 1994–2026. Preserve conflicts and show raw measurements; location identity and exact duplicates remain unresolved. |
| Seasonal/measurement-period behaviour | PROVISIONAL | 708 of 802 records are in May; 52 in January, 37 in August, and 5 in November. The measurement schedule is sparse and not balanced across stations or months. |
| Rainfall–groundwater relationship | PROVISIONAL | The merged join and t−N…t−1 rainfall features are verified. Interpretation remains limited by coordinate conflicts, sparse CGWB sampling, daily-date convention, and 0.25° rainfall cells up to about 17.38 km away. Correlation is descriptive, not causal. |
| Machine-learning baseline | REQUIRES_REVIEW | The 2010–2025 subset has 433 records, 40 coordinate proxies, and 94 rows in 47 conflicting coordinate/date groups. There are no confirmed well IDs. A next-observation baseline may be designed after identity and source review; a random row split is invalid. |
| Wavelet-enhanced Gradient Boosting | NOT_AVAILABLE | Sampling is irregular and sparse. Of 40 provisional coordinates, 23 pass only a low screening threshold (at least eight unambiguous single-record dates over four years); one passes a stricter regular annual cadence check and has only 13 annual points. That is insufficient for robust wavelet decomposition, training, or validation. |
| SHAP/XAI | NOT_AVAILABLE | No validated baseline or defensible validation design exists yet. SHAP may later describe model attribution, but it cannot establish causal hydrogeological effects. |

## Temporal adequacy and identity

The 2010–2025 interval contains duplicate coordinate/date rows with conflicting readings. Across provisional locations, observation gaps range from duplicate same-day readings to multi-year gaps; the median positive and zero-inclusive interval summaries are available in `AQUAVISTA_location_coverage_and_series_screen.csv`. The observations are not a daily groundwater series, and daily interpolation would create fabricated labels.

The 23-location candidate screen is explicit but permissive: at least eight single-record coordinate dates across four or more years. The strict regular-annual screen additionally requires all dates in one month and every gap between 330 and 400 days. Neither threshold establishes a CGWB well identity or is a sufficient training sample-size rule.

## Recommended validation design (after review)

1. Define the forecast target as the next actual observation at a verified well, or explicitly as a coordinate-proxy target if station identity remains unavailable. Do not synthesize daily target values.
2. Keep all records from one coordinate proxy together for spatial generalization tests. For temporal evaluation, use chronological forward/rolling-origin splits within eligible series; fit preprocessing and feature selection inside each training fold.
3. Report separate temporal and spatial holdouts. Do not randomly split individual rows, because observations share wells/coordinates, dates, and rainfall cells.
4. If wavelets are later evaluated, split first. Fit any decomposition only on the training segment or use a causal/one-sided transform that cannot use future observations. Do not decompose the full series before the split.
5. Compare against simple persistence/last-observation and seasonal/mean baselines before gradient boosting. Report sample counts, station coverage, and uncertainty.
6. Treat SHAP values and all feature importance as model explanations/associations, not causal evidence.

## Additional evidence needed

- Official CGWB station/well identifiers, exact station metadata, observation schedule, and source PDF page numbers.
- Review of all coordinate/date conflicts and the three exact duplicate row copies against source pages.
- Verification of the 77.63 mbgl reading and the one broad-boundary screening outlier.
- Confirmation of the IMD daily accumulation/date convention; ideally local gauge data for point-scale validation.
- If hydrogeological drivers are central, documented well construction/aquifer interval, pumping/abstraction, and other open, temporally aligned explanatory datasets.

No advanced model training was performed as part of this audit.
