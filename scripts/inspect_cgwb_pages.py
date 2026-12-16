
from pathlib import Path
import fitz

ROOT = Path(__file__).resolve().parent.parent
CGWB = ROOT / "03_Raw_Data" / "CGWB"
OUT = ROOT / "04_Processed_Data" / "CGWB" / "pdf_page_inspection.txt"

pages_to_inspect = {
    "August_WL_1994-2025_CGWD.pdf": [2148, 1567],
    "January_WL_1994-2025_CGWD.pdf": [2122, 1715],
    "post-monsoon_wl_1994-2023_compressed_CGWD.pdf": [1, 2],
    "pre-monsoon_1994-2003_CGWD.pdf": [1, 2],
    "January_2026_CGWD.pdf": [1, 2],
}

with OUT.open("w", encoding="utf-8") as f:
    for filename, pages in pages_to_inspect.items():
        pdf_path = CGWB / filename
        f.write(f"\n{'='*80}\nFILE: {filename}\n")

        if not pdf_path.exists():
            f.write("FILE NOT FOUND\n")
            continue

        doc = fitz.open(pdf_path)

        for page_number in pages:
            if page_number < 1 or page_number > len(doc):
                continue

            page = doc[page_number - 1]
            f.write(f"\n--- PDF PAGE {page_number} ---\n")
            f.write(page.get_text("text", sort=True))
            f.write("\n")

        doc.close()

print(f"Inspection saved: {OUT}")
