import docx
import pymupdf
from pathlib import Path

docx_path = Path("z:/Codes/github/CrimeLink_Phase_1_Report.docx")
d = docx.Document(str(docx_path))

em_count = 0
for i, p in enumerate(d.paragraphs):
    if "\u2014" in p.text:
        print(f"EM DASH in paragraph {i}: {p.text}")
        em_count += 1
for ti, t in enumerate(d.tables):
    for ri, row in enumerate(t.rows):
        for ci, cell in enumerate(row.cells):
            for p in cell.paragraphs:
                if "\u2014" in p.text:
                    print(f"EM DASH in table {ti} ({ri},{ci}): {p.text}")
                    em_count += 1
print(f"Em dash count: {em_count}")

# Try exporting PDF via Word COM to extract exact page numbers and render front matter
pdf_path = Path("z:/Codes/github/crimelink/assets/report_preview.pdf")
try:
    import win32com.client
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    wdoc = word.Documents.Open(str(docx_path.resolve()))
    wdoc.SaveAs(str(pdf_path.resolve()), FileFormat=17)
    wdoc.Close(False)
    word.Quit()
    print("Exported PDF via Word COM")
except Exception as e:
    print(f"Word COM unavailable: {e}")
