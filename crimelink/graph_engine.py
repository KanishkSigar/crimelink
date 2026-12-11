"""Bipartite Graph Construction, Louvain Ring Detection, Hub Scoring & Explainability."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Any, Tuple
import networkx as nx

from .extractor import extract_entities
from .similarity import compute_narrative_similarity_pairs


ENTITY_LINK_WEIGHTS = {
    "BANK_ACCOUNT": 1.0,
    "UPI": 1.0,
    "PHONE": 0.9,
    "DOMAIN": 0.85,
    "IFSC": 0.0,  # Retained as metadata entity node; excluded from linkage projection to avoid bank-branch false positives
}


class CrimeLinkEngine:
    """End-to-end graph correlation and fraud ring discovery engine."""

    def __init__(
        self,
        similarity_threshold: float = 0.72,
        similarity_weight_factor: float = 0.45,
        louvain_resolution: float = 1.0,
        seed: int = 42,
    ) -> None:
        self.similarity_threshold = similarity_threshold
        self.similarity_weight_factor = similarity_weight_factor
        self.louvain_resolution = louvain_resolution
        self.seed = seed

    def run(
        self,
        complaints: List[Dict[str, Any]],
        use_entities: bool = True,
        use_similarity: bool = True,
        allowed_entity_kinds: set[str] | None = None,
        use_louvain: bool = True,
    ) -> Dict[str, Any]:
        """Run full pipeline and return graph, detected rings, evidence chains, and node map."""
        extracted_map: Dict[str, Dict[str, Any]] = {}
        complaint_map: Dict[str, Dict[str, Any]] = {c["complaint_id"]: c for c in complaints}

        bipartite = nx.Graph()
        entity_meta: Dict[str, Dict[str, Any]] = {}

        for comp in complaints:
            cid = comp["complaint_id"]
            ext = extract_entities(comp)
            extracted_map[cid] = ext

            bipartite.add_node(
                cid,
                node_type="complaint",
                label=cid,
                city=comp.get("city", ""),
                state=comp.get("state", ""),
                typology=comp.get("typology", ""),
                amount_inr=ext["amount_inr"],
                filed_at=comp.get("filed_at", ""),
            )

            if use_entities:
                for ent in ext["entities"]:
                    kind = ent["kind"]
                    if allowed_entity_kinds is not None and kind not in allowed_entity_kinds:
                        continue
                    eid = ent["canonical_id"]
                    if eid not in entity_meta:
                        entity_meta[eid] = {"kind": kind, "value": ent["value"], "canonical_id": eid}
                        bipartite.add_node(
                            eid,
                            node_type="entity",
                            entity_kind=kind,
                            label=ent["value"],
                        )
                    bipartite.add_edge(cid, eid, weight=ENTITY_LINK_WEIGHTS.get(kind, 0.5), relation="MENTIONS")

        # 1. One-mode complaint projection
        complaint_graph = nx.Graph()
        for comp in complaints:
            complaint_graph.add_node(comp["complaint_id"])

        if use_entities:
            for eid, meta in entity_meta.items():
                w = ENTITY_LINK_WEIGHTS.get(meta["kind"], 0.0)
                if w <= 0:
                    continue
                linked_complaints = [
                    n for n in bipartite.neighbors(eid) if bipartite.nodes[n].get("node_type") == "complaint"
                ]
                for i in range(len(linked_complaints)):
                    for j in range(i + 1, len(linked_complaints)):
                        u, v = linked_complaints[i], linked_complaints[j]
                        if complaint_graph.has_edge(u, v):
                            complaint_graph[u][v]["weight"] += w
                            complaint_graph[u][v]["shared_entities"].append(eid)
                        else:
                            complaint_graph.add_edge(u, v, weight=w, shared_entities=[eid], sim_score=0.0)

        # 2. Narrative similarity edges
        sim_pairs: List[Tuple[str, str, float]] = []
        if use_similarity:
            sim_pairs = compute_narrative_similarity_pairs(complaints, threshold=self.similarity_threshold)
            for u, v, score in sim_pairs:
                # Only link by script similarity if typology matches (prevents cross-category noise)
                if complaint_map[u].get("typology") != complaint_map[v].get("typology"):
                    continue
                w_sim = round(score * self.similarity_weight_factor, 4)
                if complaint_graph.has_edge(u, v):
                    complaint_graph[u][v]["weight"] += w_sim
                    complaint_graph[u][v]["sim_score"] = score
                else:
                    complaint_graph.add_edge(u, v, weight=w_sim, shared_entities=[], sim_score=score)

        # 3. Community Detection (Louvain vs Connected Components)
        if use_louvain and complaint_graph.number_of_edges() > 0:
            communities = nx.community.louvain_communities(
                complaint_graph,
                weight="weight",
                resolution=self.louvain_resolution,
                seed=self.seed,
            )
            modularity_q = float(
                nx.community.modularity(complaint_graph, communities, weight="weight")
            )
        else:
            communities = list(nx.connected_components(complaint_graph))
            modularity_q = 0.0

        # 4. Compute entity centrality across full bipartite graph
        deg_centrality = nx.degree_centrality(bipartite) if bipartite.number_of_nodes() > 1 else {}
        bet_centrality = nx.betweenness_centrality(bipartite) if bipartite.number_of_nodes() > 2 else {}

        # Map each complaint to predicted cluster id
        cid_to_cluster: Dict[str, str] = {}
        detected_rings: List[Dict[str, Any]] = []
        singleton_idx = 1
        ring_counter = 1

        # Sort communities deterministically by size desc then lowest complaint id
        sorted_comms = sorted(
            [sorted(list(c)) for c in communities],
            key=lambda c: (-len(c), c[0]),
        )

        # First pass to build raw ring summaries before normalizing FRSS
        raw_rings = []
        for members in sorted_comms:
            if len(members) < 2:
                cid_to_cluster[members[0]] = f"SINGLE-{singleton_idx:03d}"
                singleton_idx += 1
                continue

            # Collect connected entities inside this ring
            ring_entities: Dict[str, Dict[str, Any]] = {}
            total_loss = 0
            cities = set()
            states = set()
            typology_counts: Dict[str, int] = defaultdict(int)

            for cid in members:
                comp = complaint_map[cid]
                total_loss += extracted_map[cid]["amount_inr"]
                if comp.get("city"):
                    cities.add(comp["city"])
                if comp.get("state"):
                    states.add(comp["state"])
                typology_counts[comp.get("typology", "Unknown")] += 1

                for nbr in bipartite.neighbors(cid):
                    if bipartite.nodes[nbr].get("node_type") == "entity":
                        if nbr not in ring_entities:
                            meta = entity_meta[nbr]
                            # Count how many ring members link to this entity
                            ring_deg = sum(1 for m in members if bipartite.has_edge(m, nbr))
                            ring_entities[nbr] = {
                                "canonical_id": nbr,
                                "kind": meta["kind"],
                                "value": meta["value"],
                                "ring_degree": ring_deg,
                                "degree_centrality": round(float(deg_centrality.get(nbr, 0.0)), 4),
                                "betweenness_centrality": round(float(bet_centrality.get(nbr, 0.0)), 4),
                            }

            dominant_typology = max(typology_counts.items(), key=lambda x: x[1])[0]
            shared_entities = sorted(
                [e for e in ring_entities.values() if e["ring_degree"] >= 2],
                key=lambda x: (-x["ring_degree"], -x["degree_centrality"], x["canonical_id"]),
            )
            max_hub_deg = max((e["ring_degree"] for e in ring_entities.values()), default=1)

            # Build multi-hop evidence chains and script similarity links inside ring
            sub_cg = complaint_graph.subgraph(members)
            sim_links = []
            for u, v, edata in sub_cg.edges(data=True):
                if edata.get("sim_score", 0.0) > 0:
                    sim_links.append(
                        {"complaint_a": u, "complaint_b": v, "similarity": edata["sim_score"]}
                    )

            evidence_chains = []
            for ent in shared_entities[:5]:
                linked_cids = sorted([m for m in members if bipartite.has_edge(m, ent["canonical_id"])])
                evidence_chains.append(
                    f"{ent['kind']} '{ent['value']}' links {len(linked_cids)} complaints ({', '.join(linked_cids[:4])}"
                    + (f", +{len(linked_cids) - 4} more" if len(linked_cids) > 4 else "")
                    + ")."
                )
            for sl in sorted(sim_links, key=lambda x: -x["similarity"])[:2]:
                evidence_chains.append(
                    f"Narrative similarity ({sl['similarity']:.2f}) connects {sl['complaint_a']} and {sl['complaint_b']} via matching {dominant_typology} script."
                )

            # Composite Fraud Ring Severity Score (FRSS 0-100)
            loss_score = min(total_loss / 5_000_000.0, 1.0) * 40.0
            size_score = min(len(members) / 12.0, 1.0) * 25.0
            geo_score = min(len(states) / 6.0, 1.0) * 15.0
            hub_score = min(max_hub_deg / 6.0, 1.0) * 20.0
            frss = round(loss_score + size_score + geo_score + hub_score, 1)

            raw_rings.append(
                {
                    "temp_members": members,
                    "typology": dominant_typology,
                    "complaint_count": len(members),
                    "total_loss_inr": total_loss,
                    "cities": sorted(cities),
                    "states": sorted(states),
                    "frss_score": frss,
                    "shared_entities": shared_entities,
                    "all_entities_count": len(ring_entities),
                    "similarity_links": sim_links,
                    "evidence_chains": evidence_chains,
                    "complaints": members,
                }
            )

        # Rank rings by FRSS descending and assign final IDs (CRIMELINK-R01...)
        raw_rings.sort(key=lambda r: (-r["frss_score"], -r["total_loss_inr"]))
        for r_item in raw_rings:
            ring_label = f"CL-RING-{ring_counter:02d}"
            ring_counter += 1
            for cid in r_item["temp_members"]:
                cid_to_cluster[cid] = ring_label
            del r_item["temp_members"]
            r_item["ring_id"] = ring_label
            detected_rings.append(r_item)

        # Global top mule hubs
        mule_hubs = []
        for eid, meta in entity_meta.items():
            if meta["kind"] == "IFSC":
                continue
            deg = bipartite.degree(eid)
            if deg >= 2:
                mule_hubs.append(
                    {
                        "canonical_id": eid,
                        "kind": meta["kind"],
                        "value": meta["value"],
                        "linked_complaints": deg,
                        "degree_centrality": round(float(deg_centrality.get(eid, 0.0)), 4),
                        "betweenness_centrality": round(float(bet_centrality.get(eid, 0.0)), 4),
                    }
                )
        mule_hubs.sort(key=lambda x: (-x["linked_complaints"], -x["betweenness_centrality"]))

        # Export serializable graph nodes & edges for Cytoscape / UI
        graph_nodes = []
        for n, ndata in bipartite.nodes(data=True):
            if ndata.get("node_type") == "complaint":
                graph_nodes.append(
                    {
                        "id": n,
                        "node_type": "complaint",
                        "label": n,
                        "ring_id": cid_to_cluster.get(n, "SINGLETON"),
                        "typology": ndata.get("typology", ""),
                        "city": ndata.get("city", ""),
                        "state": ndata.get("state", ""),
                        "amount_inr": ndata.get("amount_inr", 0),
                    }
                )
            else:
                if ndata.get("entity_kind") == "IFSC":
                    continue
                deg = bipartite.degree(n)
                graph_nodes.append(
                    {
                        "id": n,
                        "node_type": "entity",
                        "entity_kind": ndata.get("entity_kind", ""),
                        "label": ndata.get("label", n),
                        "degree": deg,
                        "is_hub": deg >= 2,
                    }
                )

        valid_node_ids = {gn["id"] for gn in graph_nodes}
        graph_edges = []
        for u, v, edata in bipartite.edges(data=True):
            if u in valid_node_ids and v in valid_node_ids:
                graph_edges.append(
                    {
                        "source": u,
                        "target": v,
                        "relation": "MENTIONS",
                        "weight": edata.get("weight", 1.0),
                    }
                )
        for u, v, score in sim_pairs:
            if complaint_map[u].get("typology") == complaint_map[v].get("typology"):
                graph_edges.append(
                    {
                        "source": u,
                        "target": v,
                        "relation": "SCRIPT_SIMILARITY",
                        "weight": score,
                    }
                )

        return {
            "cid_to_cluster": cid_to_cluster,
            "detected_rings": detected_rings,
            "mule_hubs": mule_hubs[:25],
            "modularity_q": round(modularity_q, 4),
            "graph": {"nodes": graph_nodes, "edges": graph_edges},
            "extracted": extracted_map,
        }
