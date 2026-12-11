import pymupdf

doc = pymupdf.open("z:/Codes/github/crimelink/assets/report_preview.pdf")
print(f"Total pages: {len(doc)}")
for i, p in enumerate(doc):
    lines = [l.strip() for l in p.get_text("text").splitlines() if l.strip()]
    # Exclude trailing page number line
    body_lines = [l for l in lines if l != str(i + 1)]
    imgs = len(p.get_images())
    head = body_lines[0][:50] if body_lines else ""
    tail = body_lines[-1][:50] if body_lines else ""
    print(f"P{i+1:02d} | lines={len(body_lines):2d} imgs={imgs} | {head} ... {tail}")
