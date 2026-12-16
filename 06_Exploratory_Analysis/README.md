# AQUAVISTA Exploratory Analysis

Run the reproducible audit and exploratory summaries from the project root or another working directory:

```powershell
py scripts\aquavista_complete_data_audit.py
```

This script preserves source datasets and writes:

- CSV audit/QC tables and `AQUAVISTA_QC_status.json` under `audit_outputs/`
- labeled PNG charts under `charts/`
- a provisional coordinate-series screen under `audit_outputs/`
- a provisional model candidate list under `07_Machine_Learning/`
- per-source text extracts from the curated master under `04_Processed_Data/CGWB/by_pdf/`

The per-PDF `.txt` files group existing curated CSV rows by `source_pdf`; they are not page-level PDF transcriptions. Coordinate IDs are not confirmed CGWB well IDs. Conflicting readings remain preserved. See `12_Documentation/AQUAVISTA_COMPLETE_DATA_AUDIT.md` for limits and interpretation.
