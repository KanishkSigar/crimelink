import subprocess
import tempfile
from pathlib import Path

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
jobs = [
    ("http://localhost:4321/crimelink/", r"z:\Codes\github\crimelink\assets\ui_workbench.png", 5000),
    ("http://localhost:4321/crimelink/?scope=all", r"z:\Codes\github\crimelink\assets\ui_all_rings.png", 5000),
    ("http://localhost:4321/crimelink/?tab=analyzer&sample=0&run=1", r"z:\Codes\github\crimelink\assets\ui_analyzer.png", 4000),
]

for url, out, budget in jobs:
    with tempfile.TemporaryDirectory() as td:
        cmd = [
            chrome, "--headless=new", "--disable-gpu",
            f"--user-data-dir={td}", "--window-size=1440,900",
            f"--virtual-time-budget={budget}", f"--screenshot={out}", url,
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        size = Path(out).stat().st_size if Path(out).exists() else 0
        print(f"{out} -> rc={r.returncode}, size={size}")

Path("z:/Codes/github/crimelink/assets/ui_light_check.png").write_bytes(
    Path("z:/Codes/github/crimelink/assets/ui_workbench.png").read_bytes()
)
