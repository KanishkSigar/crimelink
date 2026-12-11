"""Unit and integration tests for CrimeLink NLP, Graph Engine, and API."""

from fastapi.testclient import TestClient

from crimelink.extractor import extract_entities, normalize_phone
from crimelink.generator import generate_dataset
from crimelink.graph_engine import CrimeLinkEngine
from crimelink.evaluator import compute_pairwise_metrics
from crimelink.api import app


def test_phone_normalization_and_entity_extraction():
    assert normalize_phone("+91 98112-34567") == "PHONE:+919811234567"
    sample = {
        "complaint_id": "CMP-TEST-1",
        "narrative": (
            "Caller from +91-98112-34567 impersonating CBI officer asked to send Rs. 1,50,000 "
            "to account 123456789012 (IFSC HDFC0001234) or UPI verify.rbi@okaxis via cbi-efile-verify.in."
        ),
    }
    res = extract_entities(sample)
    canon_ids = {e["canonical_id"] for e in res["entities"]}
    assert "PHONE:+919811234567" in canon_ids
    assert "BANK_ACCOUNT:123456789012" in canon_ids
    assert "IFSC:HDFC0001234" in canon_ids
    assert "UPI:verify.rbi@okaxis" in canon_ids
    assert "DOMAIN:cbi-efile-verify.in" in canon_ids
    assert "CBI" in res["cues"]
    assert res["amount_inr"] == 150000


def test_bipartite_louvain_recovers_planted_rings():
    complaints = generate_dataset(num_rings=5, complaints_per_ring=(6, 8), noise_complaints=15, seed=7)
    engine = CrimeLinkEngine()
    out = engine.run(complaints)
    y_true = [c["ground_truth_ring"] for c in complaints]
    y_pred = [out["cid_to_cluster"][c["complaint_id"]] for c in complaints]
    metrics = compute_pairwise_metrics(y_true, y_pred)
    assert metrics["f1"] >= 0.85
    assert len(out["detected_rings"]) >= 5
    assert all(len(r["evidence_chains"]) >= 1 for r in out["detected_rings"])


def test_fastapi_endpoints():
    client = TestClient(app)
    r_health = client.get("/api/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_rings = client.get("/api/rings")
    assert r_rings.status_code == 200
    rings = r_rings.json()["rings"]
    assert len(rings) > 0

    # Inject a new complaint sharing an existing ring entity and verify linkage
    sample_ent = rings[0]["shared_entities"][0]["value"]
    r_live = client.post(
        "/api/analyze",
        json={
            "typology": rings[0]["typology"],
            "amount_inr": 95000,
            "narrative": f"Fraudster forced transfer of Rs. 95,000 using {sample_ent}.",
        },
    )
    assert r_live.status_code == 200
    assert r_live.json()["matched_ring"] is not None
