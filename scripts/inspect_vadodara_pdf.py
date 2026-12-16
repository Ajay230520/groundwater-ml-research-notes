import fitz
from pathlib import Path

pdf_path = Path("03_Raw_Data/CGWB/pre-monsoon_1994-2003_CGWD.pdf")

doc = fitz.open(pdf_path)

targets = ["22.00800", "73.38300", "Segwa Choukii", "Segwa Chowki"]

print(f"Total pages: {len(doc)}")

for page_number, page in enumerate(doc):
    text = page.get_text("text")

    if any(target.casefold() in text.casefold() for target in targets):
        print("\n" + "=" * 70)
        print(f"PDF PAGE: {page_number + 1}")
        print("=" * 70)
        print(text[:6000])

doc.close()