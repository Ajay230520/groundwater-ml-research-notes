AQUAVISTA CGWB Vadodara CSV package

Files:
- One *_Vadodara.csv per source PDF section in the supplied pasted text.
- AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv: all parsed records combined, preserving source.
- AQUAVISTA_CGWB_QC_review.csv: candidate duplicate-coordinate/date/value rows, uncertain names, invalid dates, or unusual depths.
- AQUAVISTA_CGWB_file_summary.csv: row counts and date ranges by source.

Important:
1. These CSVs were parsed from the user's text export, not re-extracted from the original PDFs.
2. No records have been silently deleted, averaged, interpolated, or deduplicated.
3. Rows with blank block/village or unusual formatting need review.
4. Multiple readings at the same coordinates/date are retained.
5. The supplied pasted text may itself be incomplete; compare counts against the user's source extracts.
6. Depth is metres below ground level (mbgl); higher values mean deeper water table.

CANONICAL DATA AND SUPPLEMENTAL EXTRACTS
- AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv is the curated 802-row analysis master.
- cgwb_vadodara_raw.csv and cgwb_vadodara_deduplicated.csv are separate heuristic PDF-parser outputs. They have different counts and do not replace the curated master.
- The visual-column parser did not extract Vadodara rows from January_2026_CGWD.pdf. Its zero-row result is a layout limitation, not evidence that the PDF has no Vadodara records.
- The curated master attributes 35 rows to January_2026_CGWD.pdf, including 18 rows with missing block/village. Per-PDF text exports under by_pdf are grouped from that master and are not page-level PDF transcriptions.
- Source PDF page references are not present in the curated master. Verify rows against original PDF pages before treating transcription as confirmed.
- For the full audit, machine-readable QC results, and reproducible plots, see 06_Exploratory_Analysis/audit_outputs and 06_Exploratory_Analysis/charts.
