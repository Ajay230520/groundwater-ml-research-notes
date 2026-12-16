"""
AQUAVISTA — CGWB groundwater PDF extractor
-------------------------------------------
Scans all PDF files in 03_Raw_Data/CGWB with a heuristic visual-column
parser and writes supplemental extraction candidates:
  1) cgwb_vadodara_raw.csv          (all extracted matching rows)
  2) cgwb_vadodara_deduplicated.csv (exact duplicate rows collapsed)
  3) cgwb_extraction_audit.csv      (file/page counts and parsing issues)

Install once:
    py -m pip install pymupdf pandas

Run from the Groundwater-Vadodara project root:
    py .\\12_Documentation\\extract_cgwb_vadodara.py

The script uses approximate PDF word-coordinate bands. It is not the
canonical 802-row curated master and must be checked against the source
PDFs. The January 2026 PDF layout is not supported by these bands; zero
Vadodara rows from that file are reported as REQUIRES_REVIEW, not as a
successful empty extraction.
"""

from pathlib import Path
from collections import defaultdict
import re
import sys

import fitz  # PyMuPDF
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
INPUT_DIR = ROOT / "03_Raw_Data" / "CGWB"
OUTPUT_DIR = ROOT / "04_Processed_Data" / "CGWB"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_RAW = OUTPUT_DIR / "cgwb_vadodara_raw.csv"
OUTPUT_DEDUP = OUTPUT_DIR / "cgwb_vadodara_deduplicated.csv"
OUTPUT_AUDIT = OUTPUT_DIR / "cgwb_extraction_audit.csv"

# Approximate x-coordinate bands observed in the CGWB table layout.
# Multiple words within a cell are joined in their original left-to-right order.
COLUMNS = {
    "state": (0, 125),
    "district": (125, 250),
    "block": (250, 355),
    "village": (355, 495),
    "latitude": (495, 575),
    "longitude": (575, 635),
    "date": (635, 700),
    "water_level_mbgl": (700, 900),
}

DATE_RE = re.compile(r"^\d{2}[-/]\d{2}[-/]\d{2,4}$")
NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?$")


def clean_cell(value):
    return re.sub(r"\s+", " ", value).strip()


def group_words_into_rows(words, y_tolerance=2.2):
    """Group PyMuPDF words by visual text row."""
    words = sorted(words, key=lambda w: (w[1], w[0]))
    rows = []
    for word in words:
        x0, y0, x1, y1, token = word[:5]
        if not token.strip():
            continue
        cy = (y0 + y1) / 2
        if not rows or abs(cy - rows[-1]["cy"]) > y_tolerance:
            rows.append({"cy": cy, "words": [word]})
        else:
            rows[-1]["words"].append(word)
            # Update row centre to reduce small baseline variations.
            ys = [(w[1] + w[3]) / 2 for w in rows[-1]["words"]]
            rows[-1]["cy"] = sum(ys) / len(ys)
    return rows


def parse_visual_row(row_words):
    cells = {name: [] for name in COLUMNS}
    for word in sorted(row_words, key=lambda w: w[0]):
        x0, y0, x1, y1, token = word[:5]
        xc = (x0 + x1) / 2
        for name, (left, right) in COLUMNS.items():
            if left <= xc < right:
                cells[name].append((x0, token))
                break

    result = {}
    for name, pieces in cells.items():
        result[name] = clean_cell(" ".join(t for _, t in sorted(pieces)))
    return result


def normalize_date(value):
    value = value.replace("/", "-")
    # CGWB files commonly use dd-mm-yy; pandas handles this explicitly.
    dt = pd.to_datetime(value, dayfirst=True, errors="coerce")
    if pd.isna(dt):
        return None
    return dt.strftime("%Y-%m-%d")


def extract_pdf(pdf_path):
    rows = []
    audit = {
        "source_file": pdf_path.name,
        "pages": 0,
        "vadodara_rows": 0,
        "candidate_rows": 0,
        "parse_issues": 0,
        "status": "OK",
        "error": "",
    }

    try:
        doc = fitz.open(pdf_path)
        audit["pages"] = len(doc)

        for page_index, page in enumerate(doc):
            words = page.get_text("words")
            if not words:
                continue

            visual_rows = group_words_into_rows(words)
            for visual_row in visual_rows:
                parsed = parse_visual_row(visual_row["words"])

                # A valid data row must have numeric coordinates, a date,
                # and a numeric groundwater depth.
                if not (
                    NUM_RE.match(parsed["latitude"])
                    and NUM_RE.match(parsed["longitude"])
                    and DATE_RE.match(parsed["date"])
                    and NUM_RE.match(parsed["water_level_mbgl"])
                ):
                    continue

                audit["candidate_rows"] += 1

                state = parsed["state"].strip().casefold()
                district = parsed["district"].strip().casefold()

                if state != "gujarat" or district not in {
                    "vadodara", "baroda"
                }:
                    continue

                date_iso = normalize_date(parsed["date"])
                if not date_iso:
                    audit["parse_issues"] += 1
                    continue

                try:
                    lat = float(parsed["latitude"])
                    lon = float(parsed["longitude"])
                    wl = float(parsed["water_level_mbgl"])
                except ValueError:
                    audit["parse_issues"] += 1
                    continue

                # Broad geographic sanity check only; not a district-boundary
                # test. Exact district membership comes from the PDF fields.
                if not (20.5 <= lat <= 23.5 and 72.0 <= lon <= 74.5):
                    audit["parse_issues"] += 1
                    continue

                rows.append({
                    "state": parsed["state"],
                    "district": parsed["district"],
                    "block": parsed["block"],
                    "village": parsed["village"],
                    "latitude": lat,
                    "longitude": lon,
                    "observation_date": date_iso,
                    "water_level_mbgl": wl,
                    "source_file": pdf_path.name,
                    "source_page": page_index + 1,
                    "source_pdf_title": "CGWB Depth to Water Level — Unconfined Aquifer",
                })

        audit["vadodara_rows"] = len(rows)
        if pdf_path.name == "January_2026_CGWD.pdf" and not rows:
            audit["status"] = "REQUIRES_REVIEW"
            audit["error"] = (
                "No Vadodara rows extracted; this PDF layout is unsupported "
                "by the approximate visual-column bands."
            )
        doc.close()

    except Exception as exc:
        audit["status"] = "ERROR"
        audit["error"] = str(exc)

    return rows, audit


def main():
    if not INPUT_DIR.exists():
        print(f"ERROR: CGWB folder not found: {INPUT_DIR}")
        sys.exit(1)

    pdf_files = sorted(INPUT_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in: {INPUT_DIR}")
        sys.exit(1)

    all_rows = []
    audit_rows = []

    print(f"Found {len(pdf_files)} PDF files.")
    for i, pdf_path in enumerate(pdf_files, start=1):
        print(f"[{i}/{len(pdf_files)}] Scanning: {pdf_path.name}")
        rows, audit = extract_pdf(pdf_path)
        all_rows.extend(rows)
        audit_rows.append(audit)
        print(
            f"    pages={audit['pages']}, "
            f"Vadodara rows={audit['vadodara_rows']}, "
            f"status={audit['status']}"
        )

    columns = [
        "state", "district", "block", "village", "latitude", "longitude",
        "observation_date", "water_level_mbgl", "source_file",
        "source_page", "source_pdf_title"
    ]
    raw = pd.DataFrame(all_rows, columns=columns)

    if not raw.empty:
        raw = raw.sort_values(
            ["observation_date", "latitude", "longitude", "source_file", "source_page"]
        )
        # Exact duplicates only. Do not merge nearby coordinates or different
        # well names automatically: that requires a separate station-identity audit.
        dedup = raw.drop_duplicates(
            subset=[
                "state", "district", "block", "village", "latitude",
                "longitude", "observation_date", "water_level_mbgl"
            ],
            keep="first"
        ).copy()
        duplicate_count = len(raw) - len(dedup)
    else:
        dedup = raw.copy()
        duplicate_count = 0

    raw.to_csv(OUTPUT_RAW, index=False, encoding="utf-8-sig")
    dedup.to_csv(OUTPUT_DEDUP, index=False, encoding="utf-8-sig")

    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(OUTPUT_AUDIT, index=False, encoding="utf-8-sig")

    print("\n========== EXTRACTION SUMMARY ==========")
    print(f"PDF files scanned : {len(pdf_files)}")
    print(f"Raw Vadodara rows : {len(raw)}")
    print(f"Exact duplicates  : {duplicate_count}")
    print(f"Deduplicated rows : {len(dedup)}")
    if not raw.empty:
        print(f"Date range        : {raw['observation_date'].min()} to {raw['observation_date'].max()}")
        print("\nRows by year:")
        print(raw.assign(year=pd.to_datetime(raw["observation_date"]).dt.year)
                   .groupby("year").size().to_string())
    print("\nOutput files:")
    print(f"  {OUTPUT_RAW}")
    print(f"  {OUTPUT_DEDUP}")
    print(f"  {OUTPUT_AUDIT}")
    print("\nIMPORTANT: Review station identity, date coverage, and conflicts before ML.")
    print("Do not interpolate missing CGWB groundwater observations into daily labels.")


if __name__ == "__main__":
    main()
