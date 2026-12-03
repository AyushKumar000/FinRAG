import faiss
import numpy as np


def create_faiss_index(embeddings):

    embeddings = np.array(
        embeddings
    ).astype("float32")

    dimension = embeddings.shape[1]

    faiss.normalize_L2(embeddings)

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def save_faiss_index(index, path):

    faiss.write_index(
        index,
        path
    )


def load_faiss_index(path):

    return faiss.read_index(path)


def search(
    index,
    query_embedding,
    chunks,
    top_k=5
):

    query_embedding = np.array(
        [query_embedding]
    ).astype("float32")

    faiss.normalize_L2(
        query_embedding
    )

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    results = []

    for score, index_position in zip(
        scores[0],
        indices[0]
    ):

        if index_position == -1:
            continue

        chunk = chunks[index_position]

        results.append({
            "score": float(score),
            "chunk": chunk
        })

    return results