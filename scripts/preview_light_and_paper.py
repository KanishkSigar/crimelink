import subprocess
import tempfile
import pymupdf
from pathlib import Path

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
with tempfile.TemporaryDirectory() as td:
    subprocess.run([
        chrome, "--headless=new", "--disable-gpu",
        f"--user-data-dir={td}", "--window-size=1440,900",
        "--virtual-time-budget=5000",
        "--screenshot=z:/Codes/github/crimelink/assets/ui_light_check.png",
        "http://localhost:4321/crimelink/"
    ], check=False)

pdf_p = Path("z:/Codes/github/crimelink/assets/paper_word_preview.pdf")
if pdf_p.exists():
    doc = pymupdf.open(str(pdf_p))
    out_d = Path("z:/Codes/github/crimelink/assets/paper_word_pages")
    out_d.mkdir(parents=True, exist_ok=True)
    for i, page in enumerate(doc):
        page.get_pixmap(dpi=130).save(str(out_d / f"page_{i+1}.png"))
    print(f"Rendered {len(doc)} pages of Word paper")
