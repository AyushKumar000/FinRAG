from sentence_transformers import CrossEncoder


model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank(query, results, top_k=5):

    pairs = []

    for result in results:

        pairs.append([
            query,
            result["chunk"]["text"]
        ])

    scores = model.predict(pairs)

    reranked = []

    for result, score in zip(results, scores):

        reranked.append({
            "score": float(score),
            "chunk": result["chunk"]
        })

    reranked.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return reranked[:top_k]