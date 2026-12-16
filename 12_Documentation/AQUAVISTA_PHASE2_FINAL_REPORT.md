# AQUAVISTA Phase 2 — Final Report

**Research title:** “SPATIO-TEMPORAL GROUNDWATER LEVEL FORECASTING USING WAVELET-ENHANCED GRADIENT BOOSTING AND EXPLAINABLE ARTIFICIAL INTELLIGENCE (XAI)”  
**Study area:** Vadodara District, Gujarat, India  
**Investigation date:** 2026-12-09  
**Overall status:** **REQUIRES_REVIEW**

## 1. Executive summary

Phase 2 did not establish any confirmed CGWB monitoring-well IDs. The 802-row curated master has 69 coordinate pairs, but coordinates and village labels do not establish well identity. Existing groundwater dates are irregular and overwhelmingly concentrated in May. No public Vadodara monthly/daily groundwater time series with stable well identifiers was verified from the official sources accessible in this investigation.

The CGWB publications repository and one direct national yearbook download page were verified. India-WRIS loads as a public portal, but a Vadodara data file/API was not confirmed. data.gov.in search was blocked (HTTP 403) and a candidate Gujarat WRD site could not be reached; neither result proves that no relevant data exist.

One 2010–2025 coordinate series passes the regular annual screen, with 13 readings. That is not adequate evidence for wavelet-enhanced machine learning or robust model validation. **No model training was performed.**

## 2. Groundwater source investigation

The project contains nine CGWB source PDFs and a curated master covering 1994-05-01 to 2026-01-10. The master has source PDF basenames and raw extracted row strings, but lacks PDF page numbers and station identifiers. Per-PDF text exports are grouped from the curated CSV and are not independent PDF transcriptions.

Official pages checked:

- [CGWB groundwater-level monitoring page](https://cgwb.gov.in/en/ground-water-level-monitoring/)
- [CGWB Publications and Media Warehouse](https://cgwb.gov.in/cgwbpnm/)
- [CGWB Ground Water Year Book - India 2023-2024](https://cgwb.gov.in/cgwbpnm/publication-detail/1384), with a public [download link](https://cgwb.gov.in/cgwbpnm/download/1384)
- [India-WRIS](https://indiawris.gov.in/wris/)
- [data.gov.in](https://www.data.gov.in/) — search returned HTTP 403
- [Candidate Gujarat NWRWS portal](https://guj-nwrws.gujarat.gov.in/) — URL unavailable during this check

The yearbook landing page verifies a report and download link, not a Vadodara station dataset or its sampling frequency. No public API or structured monthly/daily Vadodara dataset was confirmed. Source-by-source evidence and limitations are recorded in [AQUAVISTA_DATA_SOURCE_REGISTER.csv](AQUAVISTA_DATA_SOURCE_REGISTER.csv).

## 3. Well identity and PDF page findings

- **Confirmed wells: 0.** There is no stable well/station ID in the curated master.
- **Coordinate proxies:** 69 full-period coordinate pairs and 40 pairs in 2010–2025. These are not confirmed wells.
- **Names:** 42 non-missing village strings; repeated village names occur at multiple coordinates. `Segwa Choukii` → `Segwa Chowki` is a preserved spelling normalization, not an identity decision.
- **Conflicts:** 77 full-period coordinate-date groups/154 rows and 47 in 2010–2025/94 rows. No conflicting readings were averaged or dropped.
- **Conflict page candidates:** all 154 conflicting rows have a PDF page candidate; all 94 conflicting rows in 2010–2025 are included. In the full-period conflicts, 84 rows match the normalized raw source line on a unique page, 68 match coordinate/date/depth tokens on a unique page, and 2 have multiple page candidates. These are text-layer candidates, not visual verification.
- **January 2026 page location:** all 35 curated Vadodara row strings were found in the PDF text on pages 108–109 (3 on page 108; 32 on page 109). This is a text-layer match, not a visual source transcription.

The 69-row coordinate review is [AQUAVISTA_COORDINATE_IDENTITY_REVIEW.csv](../04_Processed_Data/CGWB/QC_Review/AQUAVISTA_COORDINATE_IDENTITY_REVIEW.csv); row-level page evidence and unresolved cases are in [AQUAVISTA_PDF_PAGE_VERIFICATION_LOG.csv](../04_Processed_Data/CGWB/QC_Review/AQUAVISTA_PDF_PAGE_VERIFICATION_LOG.csv). For example, the 2013 Segwa spelling/value conflict maps to page 730 of the 2004–2013 PDF, while 2019 readings 50/49 map to pages 1105/1106 of the 2014–2024 PDF. Page candidates must not be called visually verified; the log explicitly marks manual page review as not performed.

## 4. Temporal coverage and feasibility

The 2010–2025 table contains 433 readings over 40 coordinate proxies: January 17, May 374, August 37, and November 5. There are 339 single-record coordinate-date rows; 94 rows are in conflicting date groups.

Using distinct coordinates and single-record dates, pooled interval median is 365 days, 90th percentile 730 days, and maximum 3,378 days. These describe coordinate-proxy dates, not confirmed well series. The reproducible per-location table is [AQUAVISTA_TEMPORAL_COVERAGE.csv](../06_Exploratory_Analysis/audit_outputs/AQUAVISTA_TEMPORAL_COVERAGE.csv).

With the declared screening rules (at least 8 single-record dates across at least 4 years; regular annual additionally requires one month and every gap 330–400 days), 23 coordinate proxies pass the permissive screen and one passes the regular-annual screen with 13 readings. This one series is too short for robust wavelet modelling and validation.

**Wavelet verdict: NOT JUSTIFIED / NOT AVAILABLE.** Groundwater observations are sparse, annual-dominant, irregular, and identity-uncertain. Monthly/daily rainfall does not fill the missing groundwater labels. A seasonal or irregular next-observation analysis is more defensible than a wavelet forecasting claim, and only after source/identity review.

## 5. Free-data availability

An official CGWB yearbook PDF direct download was available without a login or payment prompt in the inspected route; no price was displayed, and formal reuse terms were not verified. This is evidence of public report access, not confirmation of a free, machine-readable Vadodara well history. No free higher-frequency groundwater dataset/API was verified. The state and national portal failures are recorded as unresolved access checks, not evidence that the agencies lack data.

## 6. Recommended research direction

Prioritize official record linkage and a narrowly scoped descriptive/measurement-period analysis using raw values. If forecasting remains the objective, request a station-ID crosswalk and full Vadodara measurement history in CSV/Excel from CGWB and Gujarat WRD, including observation cadence, well construction/aquifer interval, measurement method, and source-page links. Reassess feasibility after those data are received. Do not train models or claim wavelet feasibility before then.

## 7. Unresolved limitations and exact next steps

1. Request confirmed CGWB well IDs, coordinates, and station history from the CGWB regional/state office.
2. Request Gujarat WRD groundwater observation datasets and documented access/reuse conditions.
3. Manually compare every conflicting and exact-duplicate master row against the PDF page image; record reviewer, page, decision, and evidence without averaging.
4. Complete page verification for every master row; retain the current row-level log as a candidate/evidence tracker.
5. Reconcile original village spelling, administrative labels, and missing-name rows only when supported by source evidence.
6. Recompute the temporal coverage and eligibility table after any approved source corrections.
7. If regular higher-frequency observations are unavailable, revise the research design to descriptive or low-frequency exploratory analysis rather than claiming daily/monthly forecasting.
8. Reconsider forecasting only after confirming chronology and an adequate temporal holdout; consider wavelets only if a sufficiently long, regular, confirmed-well series is obtained.

## Reproducibility assertions

The Phase 2 script writes [AQUAVISTA_PHASE2_REPRODUCIBILITY_CHECKS.json](../06_Exploratory_Analysis/audit_outputs/AQUAVISTA_PHASE2_REPRODUCIBILITY_CHECKS.json). Assertions cover the 802-row master, nine source PDFs, absence of an ID field, 77/154 full-period conflicts, 433/40 2010–2025 subset, 47/94 in-range conflicts, 69 coordinate-review rows, 802 page-log rows, page candidates for all 154 conflict rows and all 94 recent conflict rows, the 35 January 2026 page matches, 69 temporal rows, zero assigned well IDs, and no overclaim of manual PDF visual verification. PDF page-match counts are also reported in the JSON.
