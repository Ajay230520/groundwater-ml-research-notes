# AQUAVISTA Next Steps

**Official research title:** "SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)"

Follow these steps in order. Preserve existing source files and do not start advanced model training yet.

1. **Verify CGWB row provenance.** Add a verified PDF page number for each curated master row, and compare the 802 records to the nine source PDFs. The current master has source filenames and raw row text but no page references. The 35 January 2026 rows are present in the curated master; the heuristic extractor's zero-row result is not a valid extraction.
2. **Resolve duplicate/conflict cases.** Review the three exact duplicate row copies, six same-value coordinate/date groups, and 77 conflicting coordinate/date groups against page evidence. Do not average readings. Keep separate source observations unless CGWB station evidence proves otherwise.
3. **Confirm station identity.** Obtain official CGWB well IDs and station coordinates. Until then retain coordinate-based `COORD-*` keys as provisional only. Review the 18 missing block/village fields and existing spatial suggestions without overwriting original values.
4. **Review spatial/depth flags.** Check the 77.63 mbgl observation and Padra / Chokari coordinate against original pages and a trustworthy Vadodara boundary. Review 13 selected grid-cell days above 200 mm against the NetCDF and metadata.
5. **Lock the observation and rainfall conventions.** Document what date each CGWB measurement represents and what 24-hour interval each IMD daily value represents. Preserve the strict prior rainfall windows t−N through t−1; never use the inclusive `rainfall_Nd_mm` series for same-date forecasting.
6. **Create a decision log and rerun QC.** Record each source-reviewed resolution, the reviewer, evidence, and row identifiers; rerun `py scripts\aquavista_complete_data_audit.py` after any approved source change. Keep raw source files immutable.
7. **Reassess data adequacy.** Build station-specific observation calendars after identity resolution. Identify eligible series and forecast horizons from actual sampling, not interpolation. If there are insufficient observations, narrow the research claim or obtain more frequent historical measurements.
8. **Run only baseline experiments first.** Use chronological forward/rolling-origin tests and station-grouped spatial holdouts; no random row split. Compare to persistence and simple seasonal/mean baselines before boosting. Report each split's number of stations and samples.
9. **Reconsider wavelets only with adequate regular series.** Decompose only after the train/test split, using training-only or causal transforms. Do not apply a full-series wavelet transform before splitting. The present data do not support claiming wavelet feasibility.
10. **Add explainability last.** If a stable baseline is validated, use SHAP as model attribution with explicit limitations. Do not describe feature importance as causal evidence.

## Open-source/zero-budget inputs to prioritize

Prioritize CGWB source documents and public station metadata, the existing IMD files, available public rainfall gauges, and already available public hydrogeology/land-use records. Track source, license/terms, spatial and temporal resolution, and transformation for each addition. Do not add a new dependency or paid data service to complete the current audit.
