"""Generate high-DPI architecture and workflow diagrams for CrimeLink IEEE paper & Phase-I report."""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path

OUT = Path("z:/Codes/github/crimelink/assets")
OUT.mkdir(parents=True, exist_ok=True)


def draw_box(ax, x, y, w, h, title, lines, fc="#F8FAFC", ec="#334155", header_fc=None, title_color="#0F172A", fontsize_title=9.5, fontsize_body=7.8):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.01,rounding_size=0.015",
        facecolor=fc, edgecolor=ec, linewidth=1.4
    )
    ax.add_patch(box)
    if header_fc:
        hh = min(0.085, h * 0.28)
        hdr = patches.FancyBboxPatch(
            (x, y + h - hh), w, hh,
            boxstyle="round,pad=0.01,rounding_size=0.015",
            facecolor=header_fc, edgecolor=ec, linewidth=1.2
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hh / 2, title, ha="center", va="center",
                fontsize=fontsize_title, fontweight="bold", color=title_color, fontfamily="DejaVu Sans")
        y_curr = y + h - hh - 0.045
    else:
        ax.text(x + w / 2, y + h - 0.035, title, ha="center", va="top",
                fontsize=fontsize_title, fontweight="bold", color=title_color, fontfamily="DejaVu Sans")
        y_curr = y + h - 0.085

    step = (h - 0.11) / max(len(lines), 1)
    for line in lines:
        ax.text(x + w / 2, y_curr, line, ha="center", va="top",
                fontsize=fontsize_body, color="#1E293B", fontfamily="DejaVu Sans")
        y_curr -= min(step, 0.055)


def make_fig1_overview():
    fig, ax = plt.subplots(figsize=(10, 4.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Input Column
    draw_box(ax, 0.02, 0.56, 0.19, 0.36, "NCRP Complaint Feed",
             ["Unstructured Victim Text", "Portal Metadata (City, Amt)", "Mixed Phone/UPI Formats"],
             fc="#EFF6FF", ec="#2563EB", header_fc="#DBEAFE", title_color="#1E3A8A")
    draw_box(ax, 0.02, 0.10, 0.19, 0.36, "Synthetic Generator",
             ["5 Indian Scam Typologies", "Planted Multi-Hop Rings", "Ground-Truth Ring IDs"],
             fc="#F0FDF4", ec="#16A34A", header_fc="#DCFCE7", title_color="#14532D")

    # Core Server Container
    core = patches.FancyBboxPatch((0.26, 0.08), 0.48, 0.86,
                                  boxstyle="round,pad=0.01,rounding_size=0.02",
                                  facecolor="#F8FAFC", edgecolor="#0F172A", linewidth=1.6, linestyle="--")
    ax.add_patch(core)
    ax.text(0.50, 0.91, "CrimeLink Correlation Engine (FastAPI + NetworkX)",
            ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A")

    draw_box(ax, 0.28, 0.52, 0.20, 0.32, "1. Hybrid NLP Extractor",
             ["Regex: Phone, UPI, IFSC", "Bank A/C & Domain Parser", "Canonical Normalization"],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F")
    draw_box(ax, 0.52, 0.52, 0.20, 0.32, "2. Script Similarity",
             ["Identifier Masking", "TF-IDF N-gram Vectors", "Cosine Sim (>= 0.72)"],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F")
    draw_box(ax, 0.28, 0.12, 0.20, 0.32, "3. Bipartite Louvain",
             ["Complaint-Entity Graph", "Weighted 1-Mode Projection", "Louvain Modularity Q"],
             fc="#FEF2F2", ec="#DC2626", header_fc="#FEE2E2", title_color="#7F1D1D")
    draw_box(ax, 0.52, 0.12, 0.20, 0.32, "4. Explainability & FRSS",
             ["Degree & Betweenness Hubs", "Severity Score (0-100)", "Multi-Hop Evidence Chains"],
             fc="#FEF2F2", ec="#DC2626", header_fc="#FEE2E2", title_color="#7F1D1D")

    # Output Column
    draw_box(ax, 0.79, 0.54, 0.19, 0.38, "Investigator Web UI",
             ["Cytoscape Bipartite View", "Ranked Fraud Rings", "Live Complaint Analyzer"],
             fc="#F5F3FF", ec="#7C3AED", header_fc="#EDE9FE", title_color="#4C1D95")
    draw_box(ax, 0.79, 0.10, 0.19, 0.36, "Forensic Exports",
             ["Evidence Dossier (JSON)", "Ablation & F1 Metrics", "Mule Hub Priority List"],
             fc="#ECFEFF", ec="#0891B2", header_fc="#CFFAFE", title_color="#164E63")

    # Arrows
    arrow_kw = dict(arrowstyle="-|>", mutation_scale=13, lw=1.6, color="#334155")
    ax.annotate("", xy=(0.275, 0.70), xytext=(0.215, 0.74), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.275, 0.64), xytext=(0.215, 0.28), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.515, 0.68), xytext=(0.485, 0.68), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.38, 0.445), xytext=(0.38, 0.515), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.48, 0.445), xytext=(0.62, 0.515), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.515, 0.28), xytext=(0.485, 0.28), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.785, 0.72), xytext=(0.725, 0.30), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.785, 0.28), xytext=(0.725, 0.26), arrowprops=arrow_kw)

    plt.tight_layout(pad=0.2)
    plt.savefig(OUT / "fig1_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig2_architecture():
    fig, ax = plt.subplots(figsize=(10.5, 4.8), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    layers = [
        (0.02, "Layer 1: Ingestion", "#EFF6FF", "#2563EB", "#DBEAFE", [
            ("Raw Dockets", ["Unstructured Narratives", "City, State, Timestamp", "Loss Amount (INR)"]),
            ("Ground Truth Engine", ["I4C Scam Typologies", "Injected Ring Pools", "Rotated Burner Cases"]),
        ]),
        (0.215, "Layer 2: NLP & Sim.", "#F0FDF4", "#16A34A", "#DCFCE7", [
            ("Entity Extraction", ["Regex Phone/UPI/IFSC", "Contextual Bank A/C", "Domain & Modus Cues"]),
            ("Script Similarity", ["Identifier Masking", "Word+Bigram TF-IDF", "Cosine Matrix"]),
        ]),
        (0.41, "Layer 3: Graph Core", "#FFFBEB", "#D97706", "#FEF3C7", [
            ("Bipartite Network", ["Complaint Nodes (Vc)", "Entity Nodes (Ve)", "Weighted Edges (Er)"]),
            ("Community Engine", ["1-Mode Projection", "Louvain Modularity Q", "Hub Centrality"]),
        ]),
        (0.605, "Layer 4: Intelligence", "#FEF2F2", "#DC2626", "#FEE2E2", [
            ("FRSS Scorer", ["Loss & Victim Count", "State Dispersion", "Max Mule Hub Degree"]),
            ("Explainability", ["Multi-Hop Link Paths", "Shared Entity Summaries", "Similarity Evidence"]),
        ]),
        (0.80, "Layer 5: Presentation", "#F5F3FF", "#7C3AED", "#EDE9FE", [
            ("REST & Bundle API", ["FastAPI Endpoints", "/api/rings, /api/analyze", "Static JSON Bundle"]),
            ("Portfolio Web App", ["Cytoscape.js Canvas", "Live Analyzer Tab", "Ablation Dashboard"]),
        ]),
    ]

    for lx, ltitle, lfc, lec, lhfc, boxes in layers:
        outer = patches.FancyBboxPatch((lx, 0.08), 0.178, 0.86,
                                       boxstyle="round,pad=0.008,rounding_size=0.015",
                                       facecolor=lfc, edgecolor=lec, linewidth=1.5)
        ax.add_patch(outer)
        ax.text(lx + 0.089, 0.905, ltitle, ha="center", va="center",
                fontsize=8.8, fontweight="bold", color="#0F172A")
        for b_idx, (btitle, blines) in enumerate(boxes):
            by = 0.50 if b_idx == 0 else 0.12
            draw_box(ax, lx + 0.012, by, 0.154, 0.34, btitle, blines,
                     fc="#FFFFFF", ec=lec, header_fc=lhfc, fontsize_title=8.2, fontsize_body=7.0)

    arrow_kw = dict(arrowstyle="-|>", mutation_scale=13, lw=1.6, color="#334155")
    for x in [0.198, 0.393, 0.588, 0.783]:
        ax.annotate("", xy=(x + 0.017, 0.50), xytext=(x, 0.50), arrowprops=arrow_kw)

    plt.tight_layout(pad=0.2)
    plt.savefig(OUT / "fig2_architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_fig3_correlation_workflow():
    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # Left: Bipartite Multi-Hop Example
    p_left = patches.FancyBboxPatch((0.02, 0.08), 0.54, 0.86,
                                    boxstyle="round,pad=0.01,rounding_size=0.015",
                                    facecolor="#F8FAFC", edgecolor="#334155", linewidth=1.4)
    ax.add_patch(p_left)
    ax.text(0.29, 0.90, "Multi-Hop Bipartite Linkage & Louvain Disambiguation",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0F172A")

    # Ring 1 Cluster region
    r1_bg = patches.FancyBboxPatch((0.04, 0.14), 0.33, 0.70,
                                   boxstyle="round,pad=0.01,rounding_size=0.02",
                                   facecolor="#EFF6FF", edgecolor="#2563EB", linewidth=1.2, linestyle="--")
    ax.add_patch(r1_bg)
    ax.text(0.205, 0.81, "Detected Cluster: CL-RING-01", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color="#1E3A8A")

    # Ring 2 Cluster region
    r2_bg = patches.FancyBboxPatch((0.40, 0.14), 0.14, 0.70,
                                   boxstyle="round,pad=0.01,rounding_size=0.02",
                                   facecolor="#FEF2F2", edgecolor="#DC2626", linewidth=1.2, linestyle="--")
    ax.add_patch(r2_bg)
    ax.text(0.47, 0.81, "CL-RING-02", ha="center", va="center",
            fontsize=8.2, fontweight="bold", color="#7F1D1D")

    def node(x, y, label, fc, ec, shape="o"):
        if shape == "s":
            p = patches.FancyBboxPatch((x - 0.035, y - 0.032), 0.07, 0.064,
                                       boxstyle="round,pad=0.004,rounding_size=0.01",
                                       facecolor=fc, edgecolor=ec, linewidth=1.3)
            ax.add_patch(p)
        else:
            c = patches.Circle((x, y), 0.034, facecolor=fc, edgecolor=ec, linewidth=1.3)
            ax.add_patch(c)
        ax.text(x, y, label, ha="center", va="center", fontsize=7.0, fontweight="bold", color="#0F172A")

    # Edges first
    def link(x1, y1, x2, y2, col="#475569", ls="-", lw=1.4):
        ax.plot([x1, x2], [y1, y2], color=col, linestyle=ls, linewidth=lw, zorder=1)

    # Ring 1 nodes: C1, C2, C3, C4 (rotated) + Phone, UPI, Bank
    link(0.09, 0.68, 0.21, 0.68)  # C1 - Phone1
    link(0.09, 0.68, 0.21, 0.50)  # C1 - UPI1
    link(0.09, 0.42, 0.21, 0.50)  # C2 - UPI1
    link(0.09, 0.42, 0.21, 0.30)  # C2 - Bank1
    link(0.32, 0.36, 0.21, 0.30)  # C3 - Bank1
    link(0.32, 0.36, 0.32, 0.60, col="#D97706", ls="--", lw=1.8)  # C3 ~ C4 script similarity!
    # Weak noisy bridge between Ring 1 C3 and Ring 2 C5 via shared domain
    link(0.32, 0.36, 0.385, 0.22, col="#94A3B8", ls=":", lw=1.4)
    link(0.47, 0.36, 0.385, 0.22, col="#94A3B8", ls=":", lw=1.4)
    link(0.47, 0.36, 0.47, 0.58)  # C5 - UPI2
    link(0.47, 0.68, 0.47, 0.58)  # C6 - UPI2

    node(0.09, 0.68, "C-01", "#BFDBFE", "#1D4ED8", "s")
    node(0.09, 0.42, "C-02", "#BFDBFE", "#1D4ED8", "s")
    node(0.32, 0.36, "C-03", "#BFDBFE", "#1D4ED8", "s")
    node(0.32, 0.60, "C-04\n(Rotated)", "#DBEAFE", "#D97706", "s")

    node(0.21, 0.68, "Phone", "#99F6E4", "#0F766E", "o")
    node(0.21, 0.50, "UPI-1", "#FDE68A", "#B45309", "o")
    node(0.21, 0.30, "Bank A/C", "#FECDD3", "#BE123C", "o")

    node(0.385, 0.22, "Bridge\nDomain", "#E9D5FF", "#7E22CE", "o")
    node(0.47, 0.36, "C-05", "#FECACA", "#B91C1C", "s")
    node(0.47, 0.58, "UPI-2", "#FDE68A", "#B45309", "o")
    node(0.47, 0.68, "C-06", "#FECACA", "#B91C1C", "s")

    ax.text(0.29, 0.11, "Solid: Shared Entity  |  Dashed: Script Similarity  |  Dotted: Weak Bridge Cut by Louvain",
            ha="center", va="center", fontsize=7.0, color="#334155")

    # Right: Output Evidence Chain
    draw_box(ax, 0.60, 0.52, 0.38, 0.42, "Automated Evidence Synthesis",
             [
                 "1. C-01 & C-02 share UPI-1 (weight 1.0)",
                 "2. C-02 & C-03 share Bank A/C (weight 1.0)",
                 "3. C-03 & C-04 linked via Script Sim (0.84)",
                 "4. Louvain cuts weak Bridge Domain (Q=0.864)",
                 "5. Ranks Bank A/C & UPI-1 as Mule Hubs",
             ],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F", fontsize_body=7.4)

    draw_box(ax, 0.60, 0.08, 0.38, 0.38, "Ablation Impact Summary",
             [
                 "Phone-Only SQL: 66.2% F1 (misses UPI/Bank)",
                 "Connected Comp.: 75.3% F1 (merges bridge)",
                 "Louvain (Entities): 87.5% F1 (misses C-04)",
                 "Full CrimeLink: 99.8% F1 (recovers all)",
             ],
             fc="#F0FDF4", ec="#16A34A", header_fc="#DCFCE7", title_color="#14532D", fontsize_body=7.4)

    arrow_kw = dict(arrowstyle="-|>", mutation_scale=13, lw=1.6, color="#334155")
    ax.annotate("", xy=(0.595, 0.72), xytext=(0.562, 0.72), arrowprops=arrow_kw)
    ax.annotate("", xy=(0.595, 0.27), xytext=(0.562, 0.27), arrowprops=arrow_kw)

    plt.tight_layout(pad=0.2)
    plt.savefig(OUT / "fig3_correlation_workflow.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_fig1_overview()
    make_fig2_architecture()
    make_fig3_correlation_workflow()
    print("Generated all 3 diagrams successfully!")
