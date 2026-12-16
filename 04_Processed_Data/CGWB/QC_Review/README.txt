AQUAVISTA CGWB Vadodara audit package v1

Files:
- AQUAVISTA_CGWB_Vadodara_clean_candidate.csv: 799 rows after removing only 3 exact full-row duplicate copies. Conflicting coordinate/date records and missing station names are retained.
- AQUAVISTA_coordinate_date_duplicate_review.csv: every row in a repeated coordinate + observation-date group.
- AQUAVISTA_conflicting_readings_group_summary.csv: groups with different levels for same coordinate/date.
- AQUAVISTA_exact_duplicate_rows_review.csv: exact duplicates removed from clean candidate, for audit.
- AQUAVISTA_missing_station_names_review.csv: rows missing block and village.
- AQUAVISTA_geographic_extent_review.csv: row outside broad screening bbox; verify, do not auto-delete.
- AQUAVISTA_source_summary.csv: counts/date ranges by source PDF.
- AQUAVISTA_CGWB_Data_Quality_Report_v1.txt: audit findings and usage cautions.

Important: this is not a PDF-verified or station-registry-verified dataset. Never average conflicting values or identify a station solely by rounded coordinates.
