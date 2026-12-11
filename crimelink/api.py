"""FastAPI REST Backend for CrimeLink Prototype."""

from __future__ import annotations

from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .generator import generate_dataset
from .graph_engine import CrimeLinkEngine


app = FastAPI(
    title="CrimeLink API",
    description="Graph-Based Cross-Complaint Correlation System for Cybercrime Fraud Detection",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store initialized with synthetic benchmark dataset
_COMPLAINTS = generate_dataset(num_rings=8, complaints_per_ring=(7, 10), noise_complaints=34, seed=42)
_ENGINE = CrimeLinkEngine()
_STATE = _ENGINE.run(_COMPLAINTS)


class NewComplaintRequest(BaseModel):
    city: str = "Dehradun"
    state: str = "Uttarakhand"
    typology: str = "Digital Arrest"
    amount_inr: Optional[int] = None
    narrative: str
    structured_phone: Optional[str] = None
    structured_upi: Optional[str] = None


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "complaints_loaded": len(_COMPLAINTS), "rings_detected": len(_STATE["detected_rings"])}


@app.get("/api/rings")
def get_rings() -> dict:
    return {"modularity_q": _STATE["modularity_q"], "rings": _STATE["detected_rings"]}


@app.get("/api/graph")
def get_graph() -> dict:
    return _STATE["graph"]


@app.post("/api/analyze")
def analyze_complaint(req: NewComplaintRequest) -> dict:
    global _STATE
    new_id = f"NCRP-LIVE-{len(_COMPLAINTS) + 1:04d}"
    record = {
        "complaint_id": new_id,
        "filed_at": "2026-12-11 16:30",
        "city": req.city,
        "state": req.state,
        "typology": req.typology,
        "amount_inr": req.amount_inr or 0,
        "narrative": req.narrative,
        "structured_phone": req.structured_phone,
        "structured_upi": req.structured_upi,
        "ground_truth_ring": "LIVE-INPUT",
    }
    _COMPLAINTS.append(record)
    _STATE = _ENGINE.run(_COMPLAINTS)
    assigned_cluster = _STATE["cid_to_cluster"][new_id]
    matched_ring = next((r for r in _STATE["detected_rings"] if r["ring_id"] == assigned_cluster), None)
    return {
        "complaint_id": new_id,
        "assigned_cluster": assigned_cluster,
        "matched_ring": matched_ring,
        "extracted": _STATE["extracted"][new_id],
    }
