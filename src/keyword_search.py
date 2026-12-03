from rank_bm25 import BM25Okapi
import re


def tokenize(text):
    return re.findall(
        r"\b\w+\b",
        text.lower()
    )


def create_bm25_index(chunks):

    tokenized_chunks = [
        tokenize(chunk["text"])
        for chunk in chunks
    ]

    bm25 = BM25Okapi(tokenized_chunks)

    return bm25


def search_bm25(
    bm25,
    query,
    chunks,
    top_k=5
):

    query_tokens = tokenize(query)

    scores = bm25.get_scores(query_tokens)

    top_indices = scores.argsort()[-top_k:][::-1]

    results = []

    for index in top_indices:

        results.append({
            "score": float(scores[index]),
            "chunk": chunks[index]
        })

    return results