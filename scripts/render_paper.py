import pymupdf
from pathlib import Path

doc = pymupdf.open("z:/Codes/github/CrimeLink_IEEE_Paper.pdf")
out_dir = Path("z:/Codes/github/crimelink/assets/paper_pages")
out_dir.mkdir(parents=True, exist_ok=True)
for i, page in enumerate(doc):
    pix = page.get_pixmap(dpi=150)
    pix.save(str(out_dir / f"page_{i+1}.png"))
print(f"Rendered {len(doc)} pages")
