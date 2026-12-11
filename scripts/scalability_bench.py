import json
import time
from pathlib import Path
from crimelink.generator import generate_dataset
from crimelink.graph_engine import CrimeLinkEngine

results = []
for n_rings, noise in [(8, 34), (20, 80), (60, 220)]:
    ds = generate_dataset(num_rings=n_rings, complaints_per_ring=(7, 10), noise_complaints=noise, seed=42)
    t0 = time.perf_counter()
    res = CrimeLinkEngine().run(ds)
    dt = round((time.perf_counter() - t0) * 1000.0, 2)
    row = {
        "complaints": len(ds),
        "rings_detected": len(res["detected_rings"]),
        "modularity_q": res["modularity_q"],
        "latency_ms": dt,
    }
    results.append(row)
    print(row)

Path("z:/Codes/github/crimelink/assets/scalability.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
