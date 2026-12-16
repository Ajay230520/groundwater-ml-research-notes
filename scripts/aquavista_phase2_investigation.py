"""Reproducible identity, PDF traceability, and temporal coverage investigation."""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import fitz
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MASTER_PATH = ROOT / "04_Processed_Data" / "CGWB" / "AQUAVISTA_CGWB_Vadodara_MASTER_raw.csv"
PDF_DIR = ROOT / "03_Raw_Data" / "CGWB"
QC_DIR = ROOT / "04_Processed_Data" / "CGWB" / "QC_Review"
DOC_DIR = ROOT / "12_Documentation"
OUTPUT_DIR = ROOT / "06_Exploratory_Analysis" / "audit_outputs"
IDENTITY_PATH = QC_DIR / "AQUAVISTA_COORDINATE_IDENTITY_REVIEW.csv"
PAGE_LOG_PATH = QC_DIR / "AQUAVISTA_PDF_PAGE_VERIFICATION_LOG.csv"
TEMPORAL_PATH = OUTPUT_DIR / "AQUAVISTA_TEMPORAL_COVERAGE.csv"
REGISTER_PATH = DOC_DIR / "AQUAVISTA_DATA_SOURCE_REGISTER.csv"
CHECKS_PATH = OUTPUT_DIR / "AQUAVISTA_PHASE2_REPRODUCIBILITY_CHECKS.json"

CGWB_MONITORING_URL = "https://cgwb.gov.in/en/ground-water-level-monitoring/"
CGWB_PUBLICATIONS_URL = "https://cgwb.gov.in/cgwbpnm/"
CGWB_YEARBOOK_URL = "https://cgwb.gov.in/cgwbpnm/publication-detail/1384"
CGWB_YEARBOOK_DOWNLOAD_URL = "https://cgwb.gov.in/cgwbpnm/download/1384"
INDIA_WRIS_URL = "https://indiawris.gov.in/wris/"
DATA_GOV_URL = "https://www.data.gov.in/"
GUJARAT_WRD_URL = "https://guj-nwrws.gujarat.gov.in/"
REVIEW_DATE = "2026-12-09"


def provisional_id(latitude: float, longitude: float) -> str:
    return f"COORD-{latitude:.5f}_{longitude:.5f}"


def normalized_label(value: object) -> str:
    if pd.isna(value):
        return ""
    text = re.sub(r"[^a-z0-9]+", " ", str(value).casefold()).strip()
    if text == "segwa choukii":
        return "segwa chowki"
    return text


def source_numeric_tokens(row: pd.Series) -> tuple[str, str, str, str]:
    raw_tokens = str(row["raw_extracted_line"]).split()
    raw_level = raw_tokens[-1] if raw_tokens else str(row["water_level_mbgl"])
    raw_date = str(row["observation_date_raw"]).strip()
    return (
        f"{float(row['latitude']):.5f}",
        f"{float(row['longitude']):.5f}",
        raw_date,
        raw_level,
    )


def has_numeric_token(text: str, token: str) -> bool:
    return re.search(
        rf"(?<![\w.]){re.escape(token)}(?![\w.])",
        text,
        flags=re.IGNORECASE,
    ) is not None


def build_identity_review(master: pd.DataFrame) -> pd.DataFrame:
    work = master.copy()
    work["latitude"] = pd.to_numeric(work["latitude"], errors="raise")
    work["longitude"] = pd.to_numeric(work["longitude"], errors="raise")
    work["coordinate_id"] = [
        provisional_id(lat, lon) for lat, lon in zip(work.latitude, work.longitude)
    ]

    label_coordinate_counts: dict[str, int] = {}
    for label, rows in work.dropna(subset=["village"]).groupby("village"):
        label_coordinate_counts[str(label)] = rows["coordinate_id"].nunique()

    output = []
    for coordinate_id, rows in work.groupby("coordinate_id", sort=True):
        coord_dates = rows.groupby("observation_date", dropna=False)
        repeated = coord_dates.size().gt(1)
        conflicts = coord_dates["water_level_mbgl"].nunique(dropna=False).gt(1)
        labels = sorted({str(v).strip() for v in rows["village"].dropna() if str(v).strip()})
        blocks = sorted({str(v).strip() for v in rows["block"].dropna() if str(v).strip()})
        normalized_villages = sorted({normalized_label(v) for v in labels})
        normalized_blocks = sorted({normalized_label(v) for v in blocks})
        single_location_labels = (
            len(normalized_villages) <= 1 and len(normalized_blocks) <= 1
        )
        observed_dates = pd.to_datetime(rows["observation_date"], errors="coerce")
        repeated_names = [
            label for label in labels if label_coordinate_counts.get(label, 0) > 1
        ]

        output.append(
            {
                "provisional_coordinate_id": coordinate_id,
                "latitude": float(rows["latitude"].iloc[0]),
                "longitude": float(rows["longitude"].iloc[0]),
                "well_identity_status": "UNKNOWN_NO_CONFIRMED_WELL_ID",
                "location_continuity_assessment": (
                    "PROBABLE_SAME_RECORDED_LOCATION_ONLY_NOT_CONFIRMED_WELL"
                    if len(rows) > 1 and single_location_labels
                    else "UNKNOWN_OR_CONFLICTING_LOCATION_LABELS"
                ),
                "master_observation_rows": int(len(rows)),
                "distinct_observation_dates": int(rows["observation_date"].nunique()),
                "source_pdf_count": int(rows["source_pdf"].nunique()),
                "source_pdfs": "; ".join(sorted(rows["source_pdf"].dropna().unique())),
                "block_labels_as_recorded": "; ".join(blocks),
                "village_labels_as_recorded": "; ".join(labels),
                "normalized_village_labels": "; ".join(normalized_villages),
                "repeated_village_labels_at_other_coordinates": "; ".join(repeated_names),
                "coordinate_date_repeated_groups": int(repeated.sum()),
                "coordinate_date_conflicting_groups": int(conflicts.sum()),
                "coordinate_date_conflicting_rows": int(
                    coord_dates.size().loc[conflicts].sum()
                ),
                "first_observation_date": (
                    observed_dates.min().date().isoformat()
                    if observed_dates.notna().any()
                    else ""
                ),
                "last_observation_date": (
                    observed_dates.max().date().isoformat()
                    if observed_dates.notna().any()
                    else ""
                ),
                "stable_identifier_field_in_master": "NO",
                "identity_caveat": (
                    "Coordinates and place names are not confirmed CGWB well identifiers; "
                    "multiple wells may share rounded coordinates."
                ),
            }
        )
    return pd.DataFrame(output)


def build_page_log(master: pd.DataFrame, pdf_dir: Path) -> pd.DataFrame:
    master_work = master.copy()
    master_work["latitude"] = pd.to_numeric(master_work["latitude"], errors="raise")
    master_work["longitude"] = pd.to_numeric(master_work["longitude"], errors="raise")
    master_work["water_level_mbgl"] = pd.to_numeric(
        master_work["water_level_mbgl"], errors="raise"
    )
    master_work["observation_date"] = pd.to_datetime(
        master_work["observation_date"], errors="raise"
    )
    repeated = master_work.duplicated(keep=False)
    conflict_keys = (
        master_work.groupby(["latitude", "longitude", "observation_date"])
        ["water_level_mbgl"]
        .nunique()
    )
    conflict_keys = set(conflict_keys[conflict_keys.gt(1)].index)
    review_rows: dict[str, list[tuple[int, pd.Series]]] = defaultdict(list)
    conflict_row_numbers: set[int] = set()
    matches: dict[int, list[tuple[int, str]]] = defaultdict(list)
    candidate_pages_checked: set[int] = set()
    missing_sources: set[str] = set()

    for row_number, (_, row) in enumerate(master_work.iterrows(), start=2):
        key = (row["latitude"], row["longitude"], row["observation_date"])
        if key in conflict_keys:
            review_rows[str(row["source_pdf"])].append((row_number, row))
            conflict_row_numbers.add(row_number)

    def match_candidate_page(
        source_name: str,
        row_number: int,
        row: pd.Series,
        page_number: int,
        method: str,
    ) -> None:
        candidate_pages_checked.add(row_number)
        pdf_path = pdf_dir / source_name
        if not pdf_path.is_file():
            missing_sources.add(source_name)
            return
        with fitz.open(pdf_path) as document:
            if page_number < 1 or page_number > document.page_count:
                return
            page_text = document.load_page(page_number - 1).get_text("text")
        normalized_page = re.sub(r"\s+", " ", page_text).strip()
        raw_line = re.sub(r"\s+", " ", str(row["raw_extracted_line"]).strip())
        if raw_line and raw_line.casefold() in normalized_page.casefold():
            matches[row_number].append((page_number, method))
            return
        lat_token, lon_token, date_token, level_token = source_numeric_tokens(row)
        if (
            has_numeric_token(normalized_page, lat_token)
            and has_numeric_token(normalized_page, lon_token)
            and has_numeric_token(normalized_page, level_token)
            and has_numeric_token(normalized_page, date_token)
        ):
            matches[row_number].append((page_number, "COORDINATE_DATE_DEPTH_TOKEN_MATCH"))

    supplemental_path = (
        ROOT / "04_Processed_Data" / "CGWB" / "cgwb_vadodara_raw.csv"
    )
    if supplemental_path.is_file():
        supplemental = pd.read_csv(supplemental_path)
        for row_number, row in enumerate(master_work.iterrows(), start=2):
            _, master_row = row
            candidates = supplemental[
                (supplemental["source_file"] == master_row["source_pdf"])
                & (pd.to_numeric(supplemental["latitude"], errors="coerce").round(5)
                   == round(float(master_row["latitude"]), 5))
                & (pd.to_numeric(supplemental["longitude"], errors="coerce").round(5)
                   == round(float(master_row["longitude"]), 5))
                & (supplemental["observation_date"].astype(str)
                   == master_row["observation_date"].strftime("%Y-%m-%d"))
                & (pd.to_numeric(supplemental["water_level_mbgl"], errors="coerce").round(3)
                   == round(float(master_row["water_level_mbgl"]), 3))
            ]
            for page_number in sorted(set(pd.to_numeric(
                candidates["source_page"], errors="coerce"
            ).dropna().astype(int))):
                match_candidate_page(
                    str(master_row["source_pdf"]),
                    row_number,
                    master_row,
                    page_number,
                    "SUPPLEMENTAL_EXTRACTOR_PAGE_CANDIDATE",
                )

    # The January 2026 Vadodara table was located in the original PDF on pages 108-109.
    for row_number, (_, row) in enumerate(master_work.iterrows(), start=2):
        if row["source_pdf"] == "January_2026_CGWD.pdf":
            for page_number in (108, 109):
                match_candidate_page(
                    str(row["source_pdf"]),
                    row_number,
                    row,
                    page_number,
                    "TARGETED_JANUARY_2026_PAGE_REVIEW",
                )

    for source_name, source_rows in sorted(review_rows.items()):
        pdf_path = pdf_dir / source_name
        if not pdf_path.is_file():
            missing_sources.add(source_name)
            continue

        coordinate_rows: dict[tuple[str, str], list[tuple[int, pd.Series]]] = defaultdict(list)
        for row_number, row in source_rows:
            lat_token, lon_token, _, _ = source_numeric_tokens(row)
            coordinate_rows[(lat_token, lon_token)].append((row_number, row))

        document = fitz.open(pdf_path)
        try:
            for page_index in range(document.page_count):
                page_text = document.load_page(page_index).get_text("text")
                if not page_text.strip():
                    continue
                normalized_page = re.sub(r"\s+", " ", page_text).strip()

                possible_coords = [
                    pair
                    for pair in coordinate_rows
                    if has_numeric_token(normalized_page, pair[0])
                    and has_numeric_token(normalized_page, pair[1])
                ]
                for coordinate in possible_coords:
                    for row_number, row in coordinate_rows[coordinate]:
                        raw_line = re.sub(
                            r"\s+",
                            " ",
                            str(row["raw_extracted_line"]).strip(),
                        )
                        if raw_line and raw_line.casefold() in normalized_page.casefold():
                            matches[row_number].append(
                                (page_index + 1, "EXACT_NORMALIZED_SOURCE_ROW_TEXT")
                            )
                            continue

                        lat_token, lon_token, date_token, level_token = source_numeric_tokens(row)
                        date_variants = {
                            date_token,
                            pd.Timestamp(row["observation_date"]).strftime("%d-%m-%y"),
                            pd.Timestamp(row["observation_date"]).strftime("%d-%m-%Y"),
                        }
                        tokens_match = (
                            has_numeric_token(normalized_page, lat_token)
                            and has_numeric_token(normalized_page, lon_token)
                            and has_numeric_token(normalized_page, level_token)
                            and any(
                                has_numeric_token(normalized_page, date)
                                for date in date_variants
                            )
                        )
                        if tokens_match:
                            matches[row_number].append(
                                (page_index + 1, "COORDINATE_DATE_DEPTH_TOKEN_MATCH")
                            )
                if (page_index + 1) % 1000 == 0:
                    print(
                        f"Scanned {page_index + 1:,}/{document.page_count:,} pages "
                        f"for conflict rows in {source_name}",
                        flush=True,
                    )
        finally:
            document.close()
        print(
            f"Conflict-page scan complete: {source_name} "
            f"({pdf_path.stat().st_size:,} bytes)",
            flush=True,
        )

    log_rows = []
    for row_number, (_, row) in enumerate(master.iterrows(), start=2):
        candidates = sorted(set(matches.get(row_number, [])))
        page_numbers = sorted({page for page, _ in candidates})
        methods = sorted({method for _, method in candidates})
        if str(row["source_pdf"]) in missing_sources:
            status = "SOURCE_PDF_NOT_FOUND"
        elif len(page_numbers) == 1 and methods == ["EXACT_NORMALIZED_SOURCE_ROW_TEXT"]:
            status = "UNIQUE_PDF_TEXT_MATCH_REQUIRES_VISUAL_REVIEW"
        elif len(page_numbers) == 1:
            status = "UNIQUE_TOKEN_MATCH_REQUIRES_VISUAL_REVIEW"
        elif len(page_numbers) > 1:
            status = "MULTIPLE_PDF_PAGE_CANDIDATES_REQUIRES_REVIEW"
        elif row_number not in candidate_pages_checked and row_number not in conflict_row_numbers:
            status = "NOT_PAGE_SCANNED_NONCONFLICT_ROW"
        elif row_number in candidate_pages_checked:
            status = "CANDIDATE_PAGE_NOT_CONFIRMED"
        else:
            status = "NO_PDF_TEXT_MATCH_REQUIRES_MANUAL_REVIEW"

        coordinate_key = (
            float(row["latitude"]),
            float(row["longitude"]),
            pd.Timestamp(row["observation_date"]),
        )
        log_rows.append(
            {
                "master_csv_row_number": row_number,
                "source_pdf": row["source_pdf"],
                "pdf_page_number_candidate": ";".join(map(str, page_numbers)),
                "candidate_page_count": len(page_numbers),
                "pdf_text_match_status": status,
                "match_basis": ";".join(methods),
                "original_village_name": row["village"],
                "block_as_recorded": row["block"],
                "latitude": row["latitude"],
                "longitude": row["longitude"],
                "observation_date_raw": row["observation_date_raw"],
                "observation_date": row["observation_date"],
                "original_depth_value_mbgl": row["water_level_mbgl"],
                "raw_extracted_line": row["raw_extracted_line"],
                "coordinate_date_conflict": coordinate_key in conflict_keys,
                "exact_duplicate_master_row": bool(repeated.iloc[row_number - 2]),
                "manual_visual_page_review": "NOT_PERFORMED",
                "page_number_definition": "1-based physical PDF page index",
            }
        )
    return pd.DataFrame(log_rows)


def build_temporal_coverage(master: pd.DataFrame) -> pd.DataFrame:
    work = master.copy()
    work["observation_date"] = pd.to_datetime(work["observation_date"], errors="raise")
    work["latitude"] = pd.to_numeric(work["latitude"], errors="raise")
    work["longitude"] = pd.to_numeric(work["longitude"], errors="raise")
    work["water_level_mbgl"] = pd.to_numeric(work["water_level_mbgl"], errors="raise")
    work["provisional_coordinate_id"] = [
        provisional_id(lat, lon) for lat, lon in zip(work.latitude, work.longitude)
    ]
    output = []

    for coordinate_id, all_rows in work.groupby("provisional_coordinate_id", sort=True):
        recent = all_rows[all_rows["observation_date"].between("2010-01-01", "2025-12-31")]
        recent_groups = recent.groupby("observation_date", sort=True)
        singleton_dates = recent_groups.size()
        singleton_dates = singleton_dates[singleton_dates.eq(1)].index
        singleton = recent[recent["observation_date"].isin(singleton_dates)].sort_values(
            "observation_date"
        )
        conflicts = recent_groups["water_level_mbgl"].nunique(dropna=False).gt(1)

        all_dates = pd.DatetimeIndex(sorted(all_rows["observation_date"].unique()))
        all_gaps = pd.Series(all_dates).diff().dt.days.dropna()
        singleton_dates_sorted = pd.DatetimeIndex(
            sorted(singleton["observation_date"].unique())
        )
        clean_gaps = pd.Series(singleton_dates_sorted).diff().dt.days.dropna()

        singleton_years = int(singleton["observation_date"].dt.year.nunique())
        single_month = singleton["observation_date"].dt.month.nunique() == 1
        regular_gaps = bool(
            len(clean_gaps) > 0 and clean_gaps.between(330, 400, inclusive="both").all()
        )
        permissive_candidate = len(singleton) >= 8 and singleton_years >= 4
        regular_annual_candidate = (
            len(singleton) >= 8
            and singleton_years >= 4
            and single_month
            and regular_gaps
        )
        start_year = int(all_rows["observation_date"].dt.year.min())
        end_year = int(all_rows["observation_date"].dt.year.max())
        observed_years = set(all_rows["observation_date"].dt.year.astype(int))
        month_counts = (
            all_rows["observation_date"]
            .dt.month.value_counts()
            .sort_index()
            .to_dict()
        )

        output.append(
            {
                "provisional_coordinate_id": coordinate_id,
                "well_identity_status": "UNKNOWN_COORDINATE_PROXY_ONLY",
                "n_source_rows_full_period": int(len(all_rows)),
                "n_distinct_dates_full_period": int(len(all_dates)),
                "full_period_start": all_dates.min().date().isoformat(),
                "full_period_end": all_dates.max().date().isoformat(),
                "full_period_observed_calendar_years": len(observed_years),
                "full_period_intervening_calendar_years_without_observation": max(
                    0, end_year - start_year + 1 - len(observed_years)
                ),
                "full_period_median_gap_days_between_distinct_dates": (
                    float(all_gaps.median()) if len(all_gaps) else None
                ),
                "full_period_p25_gap_days": (
                    float(all_gaps.quantile(0.25)) if len(all_gaps) else None
                ),
                "full_period_p75_gap_days": (
                    float(all_gaps.quantile(0.75)) if len(all_gaps) else None
                ),
                "full_period_max_gap_days": int(all_gaps.max()) if len(all_gaps) else None,
                "full_period_gaps_over_365_days": int((all_gaps > 365).sum()),
                "full_period_month_counts": json.dumps(month_counts, sort_keys=True),
                "n_source_rows_2010_2025": int(len(recent)),
                "n_distinct_dates_2010_2025": int(recent["observation_date"].nunique()),
                "n_conflicting_coordinate_date_groups_2010_2025": int(conflicts.sum()),
                "n_rows_in_conflicting_groups_2010_2025": int(
                    recent_groups.size().loc[conflicts].sum()
                ),
                "n_single_record_coordinate_date_observations_2010_2025": int(
                    len(singleton)
                ),
                "n_years_with_single_record_observation_2010_2025": singleton_years,
                "median_interval_days_single_record_dates_2010_2025": (
                    float(clean_gaps.median()) if len(clean_gaps) else None
                ),
                "p25_interval_days_single_record_dates_2010_2025": (
                    float(clean_gaps.quantile(0.25)) if len(clean_gaps) else None
                ),
                "p75_interval_days_single_record_dates_2010_2025": (
                    float(clean_gaps.quantile(0.75)) if len(clean_gaps) else None
                ),
                "max_interval_days_single_record_dates_2010_2025": (
                    int(clean_gaps.max()) if len(clean_gaps) else None
                ),
                "permissive_series_screen_2010_2025": (
                    "PASS" if permissive_candidate else "FAIL"
                ),
                "regular_annual_screen_2010_2025": (
                    "PASS" if regular_annual_candidate else "FAIL"
                ),
                "regular_screen_rule": (
                    "At least 8 single-record coordinate-date observations across at least "
                    "4 years, one measurement month, and every inter-date gap 330-400 days."
                ),
                "interval_note": (
                    "Intervals use distinct recorded dates; conflicting same-date readings "
                    "are retained in source counts but do not create zero-day intervals."
                ),
            }
        )
    return pd.DataFrame(output)


def build_source_register() -> pd.DataFrame:
    rows = [
        {
            "source_id": "CGWB_LOCAL_SOURCE_PDFS",
            "url": CGWB_MONITORING_URL,
            "organisation": "Central Ground Water Board (CGWB), Ministry of Jal Shakti",
            "dataset_or_resource": "Vadodara rows curated from nine local CGWB source PDFs; official CGWB monitoring page",
            "geography": "Vadodara observations within India-wide CGWB report PDFs",
            "time_period": "Curated local master: 1994-05-01 to 2026-01-10",
            "sampling_frequency": "Observed dates: 708 May, 52 January, 37 August, 5 November rows; not a regular monthly series",
            "identifier_availability": "No station/well ID field in the curated master; no confirmed well identifiers",
            "access_conditions": "Nine local PDFs exist; exact per-file original download URLs and licences were not retained. CGWB public monitoring page is accessible.",
            "price": "No price verified for the local copies; exact original download terms are not recorded",
            "download_status": "LOCAL_FILES_PRESENT_9_OF_9; official source origin for each exact file not independently linked",
            "limitations": "Curated master has source filename and raw row text but no page; coordinate pairs are not confirmed wells.",
            "verified_on": REVIEW_DATE,
        },
        {
            "source_id": "CGWB_GROUND_WATER_YEAR_BOOK_INDIA_2023_2024",
            "url": CGWB_YEARBOOK_URL,
            "organisation": "Central Ground Water Board (CGWB)",
            "dataset_or_resource": "Ground Water Year Book - India 2023-2024; official detail page provides a Download link",
            "geography": "India (national publication); Vadodara-specific contents not verified",
            "time_period": "Publication title indicates 2023-2024; exact observation period not established from the landing page",
            "sampling_frequency": "Not established from the landing page; report contents not text-audited",
            "identifier_availability": "Not established from the landing page",
            "access_conditions": f"Public direct download link observed: {CGWB_YEARBOOK_DOWNLOAD_URL}; no login or payment prompt observed",
            "price": "No price displayed on the official landing/download route; a formal licence/fee statement was not verified",
            "download_status": "OFFICIAL_LANDING_PAGE_AND_DOWNLOAD_LINK_VERIFIED; PDF contents not parsed into the project",
            "limitations": "National yearbook existence does not establish a machine-readable Vadodara station series or its sampling interval.",
            "verified_on": REVIEW_DATE,
        },
        {
            "source_id": "CGWB_PUBLICATIONS_REPOSITORY",
            "url": CGWB_PUBLICATIONS_URL,
            "organisation": "Central Ground Water Board (CGWB)",
            "dataset_or_resource": "CGWB Publications and Media Warehouse / publications repository",
            "geography": "India; multiple report geographies",
            "time_period": "Multiple publication years",
            "sampling_frequency": "Varies by publication; no uniform frequency asserted",
            "identifier_availability": "Varies by publication; not established for a Vadodara station dataset",
            "access_conditions": "Public searchable catalogue and publication detail pages; a yearbook direct download link was observed",
            "price": "No price displayed for the checked publication; formal terms not verified",
            "download_status": "CATALOGUE_AND_ONE_PUBLIC_DOWNLOAD_LINK_VERIFIED",
            "limitations": "Repository is not itself proof that every Vadodara observation is downloadable as structured data.",
            "verified_on": REVIEW_DATE,
        },
        {
            "source_id": "INDIA_WRIS",
            "url": INDIA_WRIS_URL,
            "organisation": "National Water Informatics Centre / India-WRIS",
            "dataset_or_resource": "India Water Resources Information System portal",
            "geography": "India",
            "time_period": "Not determined for groundwater observations",
            "sampling_frequency": "No Vadodara observation cadence verified",
            "identifier_availability": "No Vadodara station identifier list verified",
            "access_conditions": "Public portal front-end loads; application content is JavaScript-driven",
            "price": "No fee information verified",
            "download_status": "PORTAL_LANDING_PAGE_VERIFIED; NO_VADODARA_CSV_OR_API_ENDPOINT_VERIFIED",
            "limitations": "Do not infer data availability or API access from portal existence alone.",
            "verified_on": REVIEW_DATE,
        },
        {
            "source_id": "DATA_GOV_IN_GROUNDWATER_SEARCH",
            "url": DATA_GOV_URL,
            "organisation": "National Informatics Centre / Government of India Open Government Data Platform",
            "dataset_or_resource": "Search for a CGWB/Vadodara groundwater-level dataset",
            "geography": "India",
            "time_period": "Not verified",
            "sampling_frequency": "Not verified",
            "identifier_availability": "Not verified",
            "access_conditions": "Search page requests returned HTTP 403 in this investigation",
            "price": "No resource terms or price could be checked",
            "download_status": "NOT_VERIFIED_ACCESS_BLOCKED",
            "limitations": "A blocked search is not evidence that no dataset exists.",
            "verified_on": REVIEW_DATE,
        },
        {
            "source_id": "GUJARAT_NWRWS_CANDIDATE_PORTAL",
            "url": GUJARAT_WRD_URL,
            "organisation": "Gujarat Narmada, Water Resources, Water Supply and Kalpsar Department (candidate URL)",
            "dataset_or_resource": "Potential state groundwater/water-resources data source",
            "geography": "Gujarat",
            "time_period": "Not verified",
            "sampling_frequency": "Not verified",
            "identifier_availability": "Not verified",
            "access_conditions": "URL could not be reached (transport/DNS failure); official site availability not established",
            "price": "Not verified",
            "download_status": "NOT_VERIFIED_URL_UNAVAILABLE",
            "limitations": "No dataset, API, observation cadence, terms, or price is claimed.",
            "verified_on": REVIEW_DATE,
        },
    ]
    return pd.DataFrame(rows)


def main() -> int:
    for directory in (QC_DIR, DOC_DIR, OUTPUT_DIR):
        directory.mkdir(parents=True, exist_ok=True)

    master = pd.read_csv(
        MASTER_PATH,
        dtype={
            "state": "string",
            "district": "string",
            "block": "string",
            "village": "string",
            "source_pdf": "string",
            "observation_date_raw": "string",
            "raw_extracted_line": "string",
        },
    )
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    identity = build_identity_review(master)
    page_log = build_page_log(master, PDF_DIR)
    temporal = build_temporal_coverage(master)
    register = build_source_register()
    conflict_page_rows = page_log[page_log["coordinate_date_conflict"]]
    recent_conflict_page_rows = conflict_page_rows[
        pd.to_datetime(conflict_page_rows["observation_date"]).between(
            "2010-01-01", "2025-12-31"
        )
    ]
    january_rows = page_log[page_log["source_pdf"].eq("January_2026_CGWD.pdf")]

    master_dates = pd.to_datetime(master["observation_date"], errors="coerce")
    conflicts = (
        master.assign(_date=master_dates)
        .groupby(["latitude", "longitude", "_date"], dropna=False)
        .agg(rows=("water_level_mbgl", "size"), readings=("water_level_mbgl", "nunique"))
    )
    full_conflicts = conflicts[conflicts["readings"] > 1]
    recent_mask = master_dates.between("2010-01-01", "2025-12-31")
    recent = master.loc[recent_mask].copy()
    recent_dates = master_dates.loc[recent_mask]
    recent_conflicts = (
        recent.assign(_date=recent_dates.to_numpy())
        .groupby(["latitude", "longitude", "_date"], dropna=False)
        .agg(rows=("water_level_mbgl", "size"), readings=("water_level_mbgl", "nunique"))
    )
    recent_conflicts = recent_conflicts[recent_conflicts["readings"] > 1]
    recent_series = temporal
    assertions = {
        "master_rows_802": {"expected": 802, "actual": int(len(master)), "pass": len(master) == 802},
        "source_pdfs_9": {"expected": 9, "actual": len(pdfs), "pass": len(pdfs) == 9},
        "no_stable_id_column_in_master": {
            "expected": True,
            "actual": not any(
                re.search(r"well|station|monitor|site_id|station_id", column, re.I)
                for column in master.columns
            ),
            "pass": not any(
                re.search(r"well|station|monitor|site_id|station_id", column, re.I)
                for column in master.columns
            ),
        },
        "full_period_conflicting_coordinate_date_groups_77": {
            "expected": 77,
            "actual": int(len(full_conflicts)),
            "pass": len(full_conflicts) == 77,
        },
        "full_period_conflicting_rows_154": {
            "expected": 154,
            "actual": int(full_conflicts["rows"].sum()),
            "pass": int(full_conflicts["rows"].sum()) == 154,
        },
        "2010_2025_rows_433": {
            "expected": 433,
            "actual": int(len(recent)),
            "pass": len(recent) == 433,
        },
        "2010_2025_coordinate_pairs_40": {
            "expected": 40,
            "actual": int(recent[["latitude", "longitude"]].drop_duplicates().shape[0]),
            "pass": recent[["latitude", "longitude"]].drop_duplicates().shape[0] == 40,
        },
        "2010_2025_conflicting_groups_47": {
            "expected": 47,
            "actual": int(len(recent_conflicts)),
            "pass": len(recent_conflicts) == 47,
        },
        "2010_2025_conflicting_rows_94": {
            "expected": 94,
            "actual": int(recent_conflicts["rows"].sum()),
            "pass": int(recent_conflicts["rows"].sum()) == 94,
        },
        "coordinate_identity_rows_69": {
            "expected": 69,
            "actual": int(len(identity)),
            "pass": len(identity) == 69,
        },
        "pdf_page_log_rows_802": {
            "expected": 802,
            "actual": int(len(page_log)),
            "pass": len(page_log) == 802,
        },
        "all_154_conflicting_source_rows_have_pdf_page_candidates": {
            "expected": 154,
            "actual": int(conflict_page_rows["candidate_page_count"].gt(0).sum()),
            "pass": int(conflict_page_rows["candidate_page_count"].gt(0).sum()) == 154,
        },
        "all_94_recent_conflicting_source_rows_have_pdf_page_candidates": {
            "expected": 94,
            "actual": int(recent_conflict_page_rows["candidate_page_count"].gt(0).sum()),
            "pass": int(recent_conflict_page_rows["candidate_page_count"].gt(0).sum()) == 94,
        },
        "all_35_january_2026_rows_match_pages_108_109": {
            "expected": 35,
            "actual": int(
                january_rows["pdf_page_number_candidate"]
                .astype(str)
                .isin(["108", "109"])
                .sum()
            ),
            "pass": bool(
                len(january_rows) == 35
                and january_rows["pdf_page_number_candidate"]
                .astype(str)
                .isin(["108", "109"])
                .all()
            ),
        },
        "temporal_rows_69": {
            "expected": 69,
            "actual": int(len(recent_series)),
            "pass": len(recent_series) == 69,
        },
        "no_confirmed_well_ids_assigned": {
            "expected": True,
            "actual": bool(identity["well_identity_status"].eq("UNKNOWN_NO_CONFIRMED_WELL_ID").all()),
            "pass": bool(identity["well_identity_status"].eq("UNKNOWN_NO_CONFIRMED_WELL_ID").all()),
        },
        "manual_visual_verification_not_overclaimed": {
            "expected": "all rows NOT_PERFORMED",
            "actual": sorted(page_log["manual_visual_page_review"].unique().tolist()),
            "pass": bool(page_log["manual_visual_page_review"].eq("NOT_PERFORMED").all()),
        },
    }

    identity.to_csv(IDENTITY_PATH, index=False, encoding="utf-8-sig")
    page_log.to_csv(PAGE_LOG_PATH, index=False, encoding="utf-8-sig")
    temporal.to_csv(TEMPORAL_PATH, index=False, encoding="utf-8-sig")
    register.to_csv(REGISTER_PATH, index=False, encoding="utf-8-sig")

    page_status_counts = page_log["pdf_text_match_status"].value_counts().to_dict()
    singleton_screen = int(
        temporal["permissive_series_screen_2010_2025"].eq("PASS").sum()
    )
    annual_screen = int(
        temporal["regular_annual_screen_2010_2025"].eq("PASS").sum()
    )
    checks_payload = {
        "run_date": REVIEW_DATE,
        "assertions": assertions,
        "assertions_all_pass": bool(all(item["pass"] for item in assertions.values())),
        "confirmed_well_count": 0,
        "coordinate_proxy_count_full_period": int(len(identity)),
        "candidate_series_count_2010_2025_permissive_screen": singleton_screen,
        "candidate_series_count_2010_2025_regular_annual_screen": annual_screen,
        "pdf_page_match_status_counts": page_status_counts,
        "pdf_rows_with_unique_candidate_page": int(
            page_log["candidate_page_count"].eq(1).sum()
        ),
        "conflicting_rows_with_any_page_candidate": int(
            conflict_page_rows["candidate_page_count"].gt(0).sum()
        ),
        "recent_conflicting_rows_with_any_page_candidate": int(
            recent_conflict_page_rows["candidate_page_count"].gt(0).sum()
        ),
        "pdf_rows_without_candidate_page": int(
            page_log["candidate_page_count"].eq(0).sum()
        ),
        "note": (
            "PDF matches are machine-extracted text candidates. No PDF page was manually "
            "visually verified in this run."
        ),
    }
    CHECKS_PATH.write_text(
        json.dumps(checks_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(checks_payload, indent=2, ensure_ascii=False))
    if not checks_payload["assertions_all_pass"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
