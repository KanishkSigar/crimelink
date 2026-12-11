# CrimeLink

**A Graph-Based Cross-Complaint Correlation System for Cybercrime Fraud Detection**

**Live Web App:** [https://kanishksigar.me/crimelink/](https://kanishksigar.me/crimelink/)  
**Portfolio Index:** [https://kanishksigar.me/tech](https://kanishksigar.me/tech)

---

## Why CrimeLink Is Being Built

Digital instant payment systems such as UPI and IMPS have transformed retail transactions across India, but they have also enabled high-velocity organized cyber financial fraud (digital arrest coercion, fake institutional investment apps, prepaid task scams, KYC phishing, and illegal loan-app extortion).

In current law enforcement workflows, grievances lodged on platforms such as the National Cybercrime Reporting Portal (NCRP 1930) are reviewed as isolated, single-docket records across local police stations. Fraud syndicates exploit this fragmentation by reusing the same mule bank accounts, forged UPI handles (VPAs), burner phone numbers, phishing domains, and templated social engineering scripts across dozens of victims in multiple states.

Existing tools fall short for three reasons:
1. **Single-Field Lookup Limits:** Relational portal tables only match exact single identifiers and miss multi-hop chains (e.g., Complaint A shares a phone with Complaint B, which shares a mule bank account with Complaint C).
2. **Burner Rotation:** Fraudsters frequently rotate phone numbers and UPI IDs while reusing the exact same scam script.
3. **Lack of Legal Explainability:** Black-box neural network risk scores do not provide transparent, multi-hop evidence chains needed by investigators for timely asset-freezing orders.

**CrimeLink** solves this by transforming unstructured victim complaint narratives and portal metadata into an explainable bipartite network that automatically discovers, ranks, and visualizes organized fraud rings.

---

## How CrimeLink Works

CrimeLink operates as a five-stage pipeline:

![CrimeLink Architecture Overview](assets/fig1_overview.png)

1. **Synthetic Ground-Truth Benchmark (`crimelink/generator.py`):** Because real police complaint dockets contain legally restricted PII, CrimeLink includes a domain-grounded synthetic NCRP generator covering 5 Indian scam typologies with planted multi-hop fraud rings, rotated-burner cases, and noisy cross-ring bridges.
2. **Hybrid Entity Extraction & Normalization (`crimelink/extractor.py`):** Deterministic regex parsers extract and normalize Indian mobile numbers (`PHONE:+91XXXXXXXXXX`), UPI VPAs, 9 to 18-digit bank account numbers, 11-character IFSC codes (retained as metadata with projection weight `0.0` to avoid false branch merges), suspicious domains, INR amounts, and modus operandi cues.
3. **Identifier-Masked Script Similarity (`crimelink/similarity.py`):** Concrete identifiers are masked with placeholder tokens before computing unigram-bigram TF-IDF cosine similarity (`threshold = 0.72`) across same-typology complaints, linking rotated-burner cases that reuse identical scam scripts.
4. **Bipartite Graph & Louvain Community Detection (`crimelink/graph_engine.py`):** Complaints and entities form a weighted bipartite graph in NetworkX (`BANK_ACCOUNT`/`UPI`: `1.0`, `PHONE`: `0.90`, `DOMAIN`: `0.85`, masked script similarity: `0.45 * sim`). Louvain modularity optimization partitions the complaint projection into cohesive fraud rings while separating weak noisy bridges.
5. **Explainability, FRSS Ranking & Web Workbench (`crimelink/api.py`, `kanishksigar.me/crimelink/`):** Computes Degree and Betweenness Centrality to flag central money-mule hubs, ranks rings with a 0-100 Fraud Ring Severity Score (`FRSS`), generates human-readable multi-hop evidence chains, and serves an interactive Cytoscape.js dashboard with a real-time browser Complaint Analyzer.

![CrimeLink Light UI Preview](assets/ui_light_check.png)

---

## Measured Benchmark & Ablation Results

Evaluated on 105 synthetic NCRP complaints (8 planted multi-hop rings totaling 71 complaints + 34 isolated singletons, cumulative loss Rs. 4.25 Cr):

| System Variant | Precision | Recall | Pairwise F1 | ARI | NMI | Rings Found | Runtime |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Phone-Only Exact Match (SQL Baseline) | 100.00% | 49.47% | 66.19% | 0.6499 | 0.9248 | 14 | 23.26 ms |
| Regex Identifiers + Connected Components | 73.09% | 77.74% | 75.34% | 0.7395 | 0.9449 | 7 | 40.47 ms |
| Bipartite Louvain (Entities Only) | 100.00% | 77.74% | 87.48% | 0.8688 | 0.9639 | 8 | 45.44 ms |
| **Full CrimeLink (Entities + Script Sim. + Louvain)** | **99.65%** | **100.00%** | **99.82%** | **0.9981** | **0.9979** | **9** | **69.06 ms** |

---

## Repository Structure

```text
crimelink/
├── crimelink/
│   ├── __init__.py
│   ├── generator.py       # Synthetic NCRP complaint & planted fraud-ring generator
│   ├── extractor.py       # Regex + contextual entity parser & canonicalization
│   ├── similarity.py      # Identifier-masked TF-IDF cosine script similarity
│   ├── graph_engine.py    # Bipartite graph, Louvain clustering, centrality, FRSS, explainability
│   ├── evaluator.py       # Ground-truth metrics, 4-way ablation & web bundle exporter
│   └── api.py             # FastAPI REST endpoints (/api/health, /api/rings, /api/graph, /api/analyze)
├── tests/
│   └── test_crimelink.py  # Unit & FastAPI integration tests
├── scripts/               # Benchmark, diagram, screenshot, and document generation utilities
├── paper/                 # LaTeX source for IEEE manuscript
├── assets/                # Architecture diagrams and exported benchmark JSONs
├── pyproject.toml
└── requirements.txt
```

---

## Local Setup & Running

### 1. Run Tests & Benchmark Exporter
```bash
pip install -r requirements.txt
pytest -v
python -m crimelink.evaluator
```

### 2. Run the FastAPI Backend Locally
```bash
uvicorn crimelink.api:app --reload --port 8000
```
Interactive API docs will be available at `http://localhost:8000/docs`.

### 3. Live Portfolio Web App
The interactive browser frontend (Cytoscape.js bipartite explorer, Live Complaint Analyzer, and Ablation Dashboard) runs live at:  
**[https://kanishksigar.me/crimelink/](https://kanishksigar.me/crimelink/)**

---

## Project Team (CSE27-408)

* **Kanishk Sigar** (2318940), Department of Computer Science & Engineering, Graphic Era Hill University
* **Devanshi Rawat** (2318724), Department of Computer Science & Engineering, Graphic Era Hill University
* **Guided by:** Ms. Shraddha Kaparwan, Asst. Professor, Dept. of CSE, Graphic Era Hill University, Dehradun
