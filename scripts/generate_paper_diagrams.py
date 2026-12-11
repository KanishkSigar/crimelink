"""Generate clean, non-mathy architecture & workflow diagrams for the Phase-I Word Research Paper."""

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


def make_paper_fig1():
    fig, ax = plt.subplots(figsize=(10, 4.3), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    draw_box(ax, 0.02, 0.56, 0.19, 0.36, "Cyber Complaint Input",
             ["Victim Text Narratives", "City, Amount & Date", "Phone & UPI Details"],
             fc="#EFF6FF", ec="#2563EB", header_fc="#DBEAFE", title_color="#1E3A8A")
    draw_box(ax, 0.02, 0.10, 0.19, 0.36, "Synthetic Test Data",
             ["Indian Scam Typologies", "Simulated Fraud Rings", "Controlled Test Cases"],
             fc="#F0FDF4", ec="#16A34A", header_fc="#DCFCE7", title_color="#14532D")

    core = patches.FancyBboxPatch((0.26, 0.08), 0.48, 0.86,
                                  boxstyle="round,pad=0.01,rounding_size=0.02",
                                  facecolor="#F8FAFC", edgecolor="#0F172A", linewidth=1.6, linestyle="--")
    ax.add_patch(core)
    ax.text(0.50, 0.91, "CrimeLink Processing Pipeline",
            ha="center", va="center", fontsize=10, fontweight="bold", color="#0F172A")

    draw_box(ax, 0.28, 0.52, 0.20, 0.32, "1. Entity Extraction",
             ["Regex: Phone, UPI, IFSC", "Bank Account & URLs", "Format Normalization"],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F")
    draw_box(ax, 0.52, 0.52, 0.20, 0.32, "2. Script Matching",
             ["Remove Exact Numbers", "Compare Scam Wording", "Find Duplicate Scripts"],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F")
    draw_box(ax, 0.28, 0.12, 0.20, 0.32, "3. Graph Clustering",
             ["Complaint-Entity Graph", "Multi-Hop Connections", "Louvain Ring Grouping"],
             fc="#FEF2F2", ec="#DC2626", header_fc="#FEE2E2", title_color="#7F1D1D")
    draw_box(ax, 0.52, 0.12, 0.20, 0.32, "4. Explainability Layer",
             ["Flag Shared Mule Hubs", "Priority Risk Ranking", "Clear Evidence Summary"],
             fc="#FEF2F2", ec="#DC2626", header_fc="#FEE2E2", title_color="#7F1D1D")

    draw_box(ax, 0.79, 0.54, 0.19, 0.38, "Investigator Web UI",
             ["Interactive Network Map", "Ranked Fraud Rings", "Live Complaint Checker"],
             fc="#F5F3FF", ec="#7C3AED", header_fc="#EDE9FE", title_color="#4C1D95")
    draw_box(ax, 0.79, 0.10, 0.19, 0.36, "Case Reports",
             ["Shared Entity Lists", "Evidence Dossier (JSON)", "Jurisdiction Summary"],
             fc="#ECFEFF", ec="#0891B2", header_fc="#CFFAFE", title_color="#164E63")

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
    plt.savefig(OUT / "paper_fig1_overview.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_paper_fig2():
    fig, ax = plt.subplots(figsize=(10.5, 4.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    layers = [
        (0.02, "1. Data Layer", "#EFF6FF", "#2563EB", "#DBEAFE", [
            ("Complaint Input", ["Unstructured Text", "City & State Info", "Loss Amount (INR)"]),
            ("Synthetic Generator", ["Scam Templates", "Shared Entity Pools", "Test Ground Truth"]),
        ]),
        (0.215, "2. NLP Layer", "#F0FDF4", "#16A34A", "#DCFCE7", [
            ("Entity Parser", ["Phone & UPI Handles", "Bank A/C & IFSC", "Phishing Domains"]),
            ("Script Matcher", ["Mask Identifiers", "Compare Wording", "Detect Similar Scams"]),
        ]),
        (0.41, "3. Graph Layer", "#FFFBEB", "#D97706", "#FEF3C7", [
            ("Bipartite Graph", ["Complaint Nodes", "Entity Nodes", "Mention Links"]),
            ("Ring Clustering", ["Complaint Links", "Louvain Grouping", "Hub Detection"]),
        ]),
        (0.605, "4. Analysis Layer", "#FEF2F2", "#DC2626", "#FEE2E2", [
            ("Priority Scoring", ["Total Ring Loss", "Victim Count", "State Spread"]),
            ("Evidence Builder", ["Shared Mule List", "Multi-Hop Paths", "Readable Summary"]),
        ]),
        (0.80, "5. Web UI Layer", "#F5F3FF", "#7C3AED", "#EDE9FE", [
            ("Backend API", ["FastAPI Service", "JSON Data Export", "Live Check Route"]),
            ("Web Dashboard", ["Graph Visualization", "Ring Inspector", "Live Analyzer Form"]),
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
                     fc="#FFFFFF", ec=lec, header_fc=lhfc, fontsize_title=8.2, fontsize_body=7.2)

    arrow_kw = dict(arrowstyle="-|>", mutation_scale=13, lw=1.6, color="#334155")
    for x in [0.198, 0.393, 0.588, 0.783]:
        ax.annotate("", xy=(x + 0.017, 0.50), xytext=(x, 0.50), arrowprops=arrow_kw)

    plt.tight_layout(pad=0.2)
    plt.savefig(OUT / "paper_fig2_architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_paper_fig3():
    fig, ax = plt.subplots(figsize=(10, 4.3), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    p_left = patches.FancyBboxPatch((0.02, 0.08), 0.56, 0.86,
                                    boxstyle="round,pad=0.01,rounding_size=0.015",
                                    facecolor="#F8FAFC", edgecolor="#334155", linewidth=1.4)
    ax.add_patch(p_left)
    ax.text(0.30, 0.90, "Cross-Complaint Multi-Hop Graph Correlation",
            ha="center", va="center", fontsize=9.5, fontweight="bold", color="#0F172A")

    r1_bg = patches.FancyBboxPatch((0.04, 0.14), 0.52, 0.70,
                                   boxstyle="round,pad=0.01,rounding_size=0.02",
                                   facecolor="#EFF6FF", edgecolor="#2563EB", linewidth=1.2, linestyle="--")
    ax.add_patch(r1_bg)
    ax.text(0.30, 0.81, "Grouped Fraud Syndicate (Cluster 1)", ha="center", va="center",
            fontsize=8.5, fontweight="bold", color="#1E3A8A")

    def node(x, y, label, fc, ec, shape="o"):
        if shape == "s":
            p = patches.FancyBboxPatch((x - 0.045, y - 0.036), 0.09, 0.072,
                                       boxstyle="round,pad=0.004,rounding_size=0.01",
                                       facecolor=fc, edgecolor=ec, linewidth=1.3)
            ax.add_patch(p)
        else:
            c = patches.Circle((x, y), 0.038, facecolor=fc, edgecolor=ec, linewidth=1.3)
            ax.add_patch(c)
        ax.text(x, y, label, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#0F172A")

    def link(x1, y1, x2, y2, col="#475569", ls="-", lw=1.5):
        ax.plot([x1, x2], [y1, y2], color=col, linestyle=ls, linewidth=lw, zorder=1)

    link(0.11, 0.68, 0.26, 0.68)  # C1 - Phone
    link(0.11, 0.68, 0.26, 0.50)  # C1 - UPI
    link(0.11, 0.36, 0.26, 0.50)  # C2 - UPI
    link(0.11, 0.36, 0.26, 0.24)  # C2 - Bank A/C
    link(0.45, 0.30, 0.26, 0.24)  # C3 - Bank A/C
    link(0.45, 0.30, 0.45, 0.62, col="#D97706", ls="--", lw=1.9)  # C3 ~ C4 script

    node(0.11, 0.68, "Complaint 1", "#BFDBFE", "#1D4ED8", "s")
    node(0.11, 0.36, "Complaint 2", "#BFDBFE", "#1D4ED8", "s")
    node(0.45, 0.30, "Complaint 3", "#BFDBFE", "#1D4ED8", "s")
    node(0.45, 0.62, "Complaint 4\n(New Phone)", "#DBEAFE", "#D97706", "s")

    node(0.26, 0.68, "Phone", "#99F6E4", "#0F766E", "o")
    node(0.26, 0.50, "UPI ID", "#FDE68A", "#B45309", "o")
    node(0.26, 0.24, "Bank A/C", "#FECDD3", "#BE123C", "o")

    ax.text(0.30, 0.11, "Solid Line: Shared Extracted Identifier   |   Dashed Line: Similar Scam Wording",
            ha="center", va="center", fontsize=7.2, color="#334155")

    draw_box(ax, 0.62, 0.20, 0.36, 0.64, "Investigator Evidence Summary",
             [
                 "1. C1 & C2 share the same UPI ID.",
                 "2. C2 & C3 share the same Bank A/C.",
                 "3. C3 & C4 share the same scam script.",
                 "4. Louvain groups C1 to C4 into 1 Ring.",
                 "5. Flags Bank A/C & UPI as Mule Hubs.",
             ],
             fc="#FFFBEB", ec="#D97706", header_fc="#FEF3C7", title_color="#78350F", fontsize_body=7.8)

    arrow_kw = dict(arrowstyle="-|>", mutation_scale=14, lw=1.8, color="#334155")
    ax.annotate("", xy=(0.615, 0.52), xytext=(0.585, 0.52), arrowprops=arrow_kw)

    plt.tight_layout(pad=0.2)
    plt.savefig(OUT / "paper_fig3_workflow.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_paper_fig1()
    make_paper_fig2()
    make_paper_fig3()
    print("Paper diagrams generated!")
