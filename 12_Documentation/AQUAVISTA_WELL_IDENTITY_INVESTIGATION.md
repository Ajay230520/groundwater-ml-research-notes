# AQUAVISTA Well Identity Investigation

**Study area:** Vadodara District, Gujarat  
**Investigation date:** 2026-12-09  
**Status:** **REQUIRES_REVIEW**

## Result

**Confirmed CGWB monitoring-well identities: 0.** The curated 802-row master has no station ID, well ID, monitoring code, or equivalent identifier field. Its fields include state, district, block, village, coordinates, observation date, depth, source PDF name, and source row text. Therefore the 69 coordinate pairs in the full-period table are provisional coordinate locations, not 69 confirmed wells.

The source PDF table headers inspected for Vadodara use geographic labels and coordinates (state/district/block/village/latitude/longitude) plus date and water level; they do not supply a structured identifier in the Vadodara rows inspected. Incidental phrases such as “Tube Well No. 2” elsewhere in nationwide documents are not station identifiers for these Vadodara records.

## Identity interpretation

- **Confirmed:** none. No stable identifier or CGWB station crosswalk was found in the curated master.
- **Probable recorded-location continuity:** some repeated exact coordinate groups have consistent block/village labels over time. This supports a probable match to the same *recorded location*, not a confirmed well.
- **Unknown:** well identity remains unknown for all coordinate groups. Rounded coordinates and village names cannot distinguish nearby wells, separate structures at one site, or copied/transcribed records.

The machine-readable review is [AQUAVISTA_COORDINATE_IDENTITY_REVIEW.csv](../04_Processed_Data/CGWB/QC_Review/AQUAVISTA_COORDINATE_IDENTITY_REVIEW.csv). It provides one row per coordinate pair, keeps the well identity status unknown, and separately describes provisional location-label continuity. `COORD-*` identifiers in the file are generated coordinate keys only.

## Names and conflicting observations

There are 42 distinct non-missing village strings in the master. Some village names occur at multiple coordinate pairs (for example, `Vadodara` occurs at three). At one coordinate, multiple village labels are recorded. The standardization script maps 22 occurrences of `Segwa Choukii` to `Segwa Chowki` while retaining the original spelling in the standardized table. This is a spelling alias decision, not proof that all matching names identify one well.

The master contains 77 conflicting coordinate-date groups (154 rows) over the full period; 47 groups (94 rows) are in 2010–2025. No conflict was averaged or removed. For example, on 2013-05-30 at 22.008°N, 73.383°E, the pre-monsoon 2004–2013 source is represented by two records, labelled `Segwa Choukii` and `Segwa Chowki`, with 39.2 and 39.1 mbgl. The same source PDF and rounded coordinates leave open whether these are separate monitoring wells or duplicate/transcription issues.

The existing QC reports establish that conflicting values and source PDF names are available, but a group summary is not proof of separate monitoring wells. The page log records text-matched page candidates where available; every row remains marked for visual review. See [AQUAVISTA_PDF_PAGE_VERIFICATION_LOG.csv](../04_Processed_Data/CGWB/QC_Review/AQUAVISTA_PDF_PAGE_VERIFICATION_LOG.csv).

## PDF traceability

The master preserves `source_pdf`, `raw_extracted_line`, original date text, original village text, coordinates, and depth. It does not preserve a page number. Existing per-PDF `.txt` files are grouped exports from the master, not independent transcriptions.

The row-by-row page log identifies text-layer page candidates for all 154 rows in the 77 full-period conflicting coordinate-date groups, including all 94 conflicting rows dated 2010–2025. Of those 154 conflict rows, 84 match the normalized raw source line on a unique page, 68 match the coordinate/date/depth token set on a unique page, and 2 have multiple page candidates. All 77 groups therefore have page candidates for their source rows, but those candidates remain **REQUIRES_REVIEW** pending visual confirmation.

Examples show why page-level traceability matters but does not settle well identity:

- In `pre-monsoon_2004-2013_CGWD.pdf`, the 2013-05-30 `Segwa Choukii` / `Segwa Chowki` readings (39.2 / 39.1 mbgl) both text-match physical page 730.
- In `pre-monsoon_2014-2024_CGWD.pdf`, the 2019-05-30 readings 50 / 49 mbgl at this coordinate text-match separate physical pages 1105 / 1106.

Targeted text review of [January_2026_CGWD.pdf](../03_Raw_Data/CGWB/January_2026_CGWD.pdf) located all 35 curated Vadodara rows on physical PDF pages 108–109: three exact raw-row text matches on page 108 and 32 on page 109. These are PDF text-layer matches, **not independent visual transcriptions**. No row in the log is marked as manually visually reviewed; confirm the page image, row boundaries, and source values before treating any page as final verification.

## Required identity evidence

Request a station/well ID crosswalk from CGWB that links each identifier to coordinates, village/block, aquifer/well type, observation dates, and the original source record. Resolve the 77 coordinate-date conflicts against those station IDs and source pages before assigning observations to well-level series. Until then, retain raw rows, use coordinate keys only for descriptive grouping, and report well-level results as unavailable.
