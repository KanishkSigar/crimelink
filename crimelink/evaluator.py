"""Ground-Truth Evaluation, Ablation Study, and Portfolio Bundle Exporter."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Dict, List, Any
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from .generator import generate_dataset
from .graph_engine import CrimeLinkEngine


def compute_pairwise_metrics(
    y_true: List[str],
    y_pred: List[str],
) -> Dict[str, float]:
    """Compute pairwise precision, recall, F1, ARI, and NMI on cluster assignments."""
    n = len(y_true)
    tp = fp = fn = 0
    for i in range(n):
        for j in range(i + 1, n):
            same_true = y_true[i] == y_true[j]
            same_pred = y_pred[i] == y_pred[j]
            if same_true and same_pred:
                tp += 1
            elif not same_true and same_pred:
                fp += 1
            elif same_true and not same_pred:
                fn += 1

    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    ari = float(adjusted_rand_score(y_true, y_pred))
    nmi = float(normalized_mutual_info_score(y_true, y_pred))

    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "ari": round(ari, 4),
        "nmi": round(nmi, 4),
        "tp_pairs": tp,
        "fp_pairs": fp,
        "fn_pairs": fn,
    }


def run_benchmark_and_export(
    portfolio_bundle_path: str | Path = "z:/Codes/github/kanishksigar.github.io/public/crimelink/data/crimelink_bundle.json",
    local_metrics_path: str | Path = "z:/Codes/github/crimelink/assets/benchmark_results.json",
) -> Dict[str, Any]:
    """Generate benchmark dataset, run 4-way ablation, and export JSON bundle."""
    complaints = generate_dataset(num_rings=8, complaints_per_ring=(7, 10), noise_complaints=34, seed=42)
    cids = [c["complaint_id"] for c in complaints]
    y_true = [c["ground_truth_ring"] for c in complaints]

    engine = CrimeLinkEngine(similarity_threshold=0.72, similarity_weight_factor=0.45, louvain_resolution=1.0, seed=42)

    configs = [
        {
            "name": "Phone-Only Exact Match (SQL Baseline)",
            "use_entities": True,
            "use_similarity": False,
            "allowed_entity_kinds": {"PHONE"},
            "use_louvain": False,
        },
        {
            "name": "Regex Identifiers + Connected Components",
            "use_entities": True,
            "use_similarity": False,
            "allowed_entity_kinds": {"PHONE", "UPI", "BANK_ACCOUNT", "DOMAIN"},
            "use_louvain": False,
        },
        {
            "name": "Bipartite Louvain (Entities Only)",
            "use_entities": True,
            "use_similarity": False,
            "allowed_entity_kinds": {"PHONE", "UPI", "BANK_ACCOUNT", "DOMAIN"},
            "use_louvain": True,
        },
        {
            "name": "Full CrimeLink (Hybrid Entities + Script Similarity + Louvain)",
            "use_entities": True,
            "use_similarity": True,
            "allowed_entity_kinds": {"PHONE", "UPI", "BANK_ACCOUNT", "DOMAIN"},
            "use_louvain": True,
        },
    ]

    ablation_results = []
    full_run_output = None

    for cfg in configs:
        t0 = time.perf_counter()
        res = engine.run(
            complaints,
            use_entities=cfg["use_entities"],
            use_similarity=cfg["use_similarity"],
            allowed_entity_kinds=cfg["allowed_entity_kinds"],
            use_louvain=cfg["use_louvain"],
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        y_pred = [res["cid_to_cluster"][cid] for cid in cids]
        metrics = compute_pairwise_metrics(y_true, y_pred)
        metrics.update(
            {
                "variant": cfg["name"],
                "rings_detected": len(res["detected_rings"]),
                "modularity_q": res["modularity_q"],
                "latency_ms": elapsed_ms,
            }
        )
        ablation_results.append(metrics)
        if cfg["name"].startswith("Full CrimeLink"):
            full_run_output = res

    assert full_run_output is not None

    # Enrich complaints for UI consumption
    enriched_complaints = []
    for comp in complaints:
        cid = comp["complaint_id"]
        ext = full_run_output["extracted"][cid]
        enriched_complaints.append(
            {
                "complaint_id": cid,
                "filed_at": comp["filed_at"],
                "city": comp["city"],
                "state": comp["state"],
                "typology": comp["typology"],
                "amount_inr": ext["amount_inr"],
                "narrative": comp["narrative"],
                "predicted_ring": full_run_output["cid_to_cluster"][cid],
                "entities": ext["entities"],
                "cues": ext["cues"],
            }
        )

    total_loss = sum(c["amount_inr"] for c in enriched_complaints)
    planted_rings = len({r for r in y_true if r.startswith("RING-")})
    full_metrics = ablation_results[-1]

    bundle = {
        "summary": {
            "total_complaints": len(enriched_complaints),
            "planted_rings": planted_rings,
            "detected_rings": len(full_run_output["detected_rings"]),
            "mule_hubs_flagged": len(full_run_output["mule_hubs"]),
            "total_exposed_inr": total_loss,
            "modularity_q": full_run_output["modularity_q"],
            "precision": full_metrics["precision"],
            "recall": full_metrics["recall"],
            "f1": full_metrics["f1"],
            "ari": full_metrics["ari"],
            "nmi": full_metrics["nmi"],
            "latency_ms": full_metrics["latency_ms"],
        },
        "ablation": ablation_results,
        "rings": full_run_output["detected_rings"],
        "mule_hubs": full_run_output["mule_hubs"],
        "complaints": enriched_complaints,
        "graph": full_run_output["graph"],
    }

    for out_p in [Path(portfolio_bundle_path), Path(local_metrics_path)]:
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(bundle, indent=2), encoding="utf-8")

    return bundle


if __name__ == "__main__":
    result = run_benchmark_and_export()
    print("Summary:", json.dumps(result["summary"], indent=2))
    print("\nAblation:")
    for row in result["ablation"]:
        print(
            f"- {row['variant']}: P={row['precision']:.4f}, R={row['recall']:.4f}, "
            f"F1={row['f1']:.4f}, ARI={row['ari']:.4f}, NMI={row['nmi']:.4f}, "
            f"Rings={row['rings_detected']}, {row['latency_ms']}ms"
        )
