"""Narrative Modus-Operandi Similarity Engine using Masked TF-IDF Cosine Similarity."""

from __future__ import annotations

from typing import List, Dict, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .extractor import mask_identifiers


def compute_narrative_similarity_pairs(
    complaints: List[Dict],
    threshold: float = 0.62,
) -> List[Tuple[str, str, float]]:
    """Return pairs (cid_a, cid_b, score) where masked narrative similarity >= threshold."""
    if len(complaints) < 2:
        return []

    masked_texts = [mask_identifiers(c.get("narrative", "")) for c in complaints]
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english", min_df=1)
    tfidf_matrix = vectorizer.fit_transform(masked_texts)
    sim_matrix = cosine_similarity(tfidf_matrix)

    pairs: List[Tuple[str, str, float]] = []
    n = len(complaints)
    for i in range(n):
        for j in range(i + 1, n):
            score = float(sim_matrix[i, j])
            if score >= threshold:
                pairs.append(
                    (
                        complaints[i]["complaint_id"],
                        complaints[j]["complaint_id"],
                        round(score, 4),
                    )
                )
    return pairs
