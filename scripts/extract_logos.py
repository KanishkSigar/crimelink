import pymupdf
from pathlib import Path

out_dir = Path("z:/Codes/github/crimelink/assets")
out_dir.mkdir(parents=True, exist_ok=True)

doc = pymupdf.open(r"C:\Users\kanis\Downloads\Major Synopsis.pdf")
for p_idx in range(min(3, len(doc))):
    for i_idx, img in enumerate(doc[p_idx].get_images(full=True)):
        xref = img[0]
        base = doc.extract_image(xref)
        ext = base["ext"]
        out = out_dir / f"gehu_p{p_idx+1}_{i_idx}.{ext}"
        out.write_bytes(base["image"])
        print(f"{out} -> {base['width']}x{base['height']}")
