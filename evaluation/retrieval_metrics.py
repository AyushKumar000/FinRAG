def recall_at_k(
    retrieved_ids,
    relevant_ids,
    k
):

    retrieved_top_k = set(
        retrieved_ids[:k]
    )

    relevant_ids = set(
        relevant_ids
    )

    if not relevant_ids:
        return 0.0

    found = (
        retrieved_top_k
        & relevant_ids
    )

    return len(found) / len(relevant_ids)


def precision_at_k(
    retrieved_ids,
    relevant_ids,
    k
):

    retrieved_top_k = set(
        retrieved_ids[:k]
    )

    relevant_ids = set(
        relevant_ids
    )

    if k == 0:
        return 0.0

    relevant_retrieved = (
        retrieved_top_k
        & relevant_ids
    )

    return (
        len(relevant_retrieved) / k
    )