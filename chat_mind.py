import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def _title(chunk):
    return chunk.split(":", 1)[0].lower().replace(" introduction", "").strip()


def find_similar_paragraphs(query, ls, embeddings, model,
                            top_k=3, threshold=0.5, boost=0.1):
    query_embedding = model.encode([query])
    similarities = cosine_similarity(query_embedding, embeddings)[0].copy()

    q = query.lower()
    titles = [_title(c) for c in ls]
    matched = [t for t in set(titles) if t and t in q]
    if matched:
        longest = max(len(t) for t in matched)
        matched = [t for t in matched if len(t) == longest]  # INSAT-3DR beats INSAT-3D
        for i, t in enumerate(titles):
            if t in matched:
                similarities[i] += boost

    top_indices = np.argsort(similarities)[-top_k:][::-1]
    return [(similarities[i], ls[i]) for i in top_indices
            if similarities[i] >= threshold]