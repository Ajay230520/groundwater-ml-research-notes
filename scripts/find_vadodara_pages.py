
from pathlib import Path
import fitz
import re
import csv

ROOT = Path(__file__).resolve().parent.parent
PDF_DIR = ROOT / "03_Raw_Data" / "CGWB"
OUT_DIR = ROOT / "04_Processed_Data" / "CGWB"
OUT_DIR.mkdir(parents=True, exist_ok=True)

results = []

for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
    print(f"\nScanning {pdf_path.name}")
    doc = fitz.open(pdf_path)

    matching_pages = []

    for page_index, page in enumerate(doc):
        text = page.get_text("text", sort=True)

        # Look for Gujarat and Vadodara on the same page.
        if re.search(r"\bGujarat\b", text, re.I) and re.search(
            r"\bVadodara\b|\bBaroda\b", text, re.I
        ):
            matching_pages.append(page_index + 1)

    results.append({
        "source_file": pdf_path.name,
        "total_pages": len(doc),
        "vadodara_candidate_pages": len(matching_pages),
        "page_numbers": ";".join(map(str, matching_pages))
    })

    print(f"Vadodara candidate pages: {len(matching_pages)}")
    print("Pages:", matching_pages[:30])

    doc.close()

output = OUT_DIR / "vadodara_page_index.csv"

with output.open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print(f"\nSaved page index: {output}")
