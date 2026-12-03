def reciprocal_rank_fusion(
    semantic_results,
    keyword_results,
    k=60
):

    scores = {}
    chunks = {}

    for rank, result in enumerate(
        semantic_results,
        start=1
    ):

        chunk_id = result["chunk"]["id"]

        scores[chunk_id] = (
            scores.get(chunk_id, 0)
            + 1 / (k + rank)
        )

        chunks[chunk_id] = result["chunk"]

    for rank, result in enumerate(
        keyword_results,
        start=1
    ):

        chunk_id = result["chunk"]["id"]

        scores[chunk_id] = (
            scores.get(chunk_id, 0)
            + 1 / (k + rank)
        )

        chunks[chunk_id] = result["chunk"]

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    results = []

    for chunk_id in ranked_ids:

        results.append({
            "score": scores[chunk_id],
            "chunk": chunks[chunk_id]
        })

    return results