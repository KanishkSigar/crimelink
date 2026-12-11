import pymupdf
from pathlib import Path

doc = pymupdf.open("z:/Codes/github/crimelink/assets/report_preview.pdf")
print(f"Total PDF pages: {len(doc)}")
targets = ["Table of Contents", "Abstract", "Chapter 1", "Chapter 2", "Chapter 3", "Chapter 4", "Chapter 5", "Chapter 6", "References"]
found = {}
for idx, page in enumerate(doc):
    txt = page.get_text("text")
    first_lines = " | ".join([l.strip() for l in txt.splitlines() if l.strip()][:3])
    print(f"P{idx+1}: {first_lines[:100]}")
    for t in targets:
        if idx >= 3 and t not in found and txt.lstrip().startswith(t):
            found[t] = str(idx + 1)
print("Detected starts:", found)

out_dir = Path("z:/Codes/github/crimelink/assets/report_pages")
out_dir.mkdir(parents=True, exist_ok=True)
for i in range(min(5, len(doc))):
    doc[i].get_pixmap(dpi=130).save(str(out_dir / f"page_{i+1}.png"))
for i in range(max(0, len(doc) - 5), len(doc)):
    doc[i].get_pixmap(dpi=130).save(str(out_dir / f"page_{i+1}.png"))
