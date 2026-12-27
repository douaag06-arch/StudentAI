def precision_at_k(retrieved_results, relevant_chunk_ids, k=3):

    retrieved_ids = [
        result["chunk_index"]
        for result in retrieved_results[:k]
    ]

    relevant_count = sum(
        1 for chunk_id in retrieved_ids
        if chunk_id in relevant_chunk_ids
    )

    return relevant_count / k if k > 0 else 0


def recall_at_k(retrieved_results, relevant_chunk_ids, k=3):

    retrieved_ids = [
        result["chunk_index"]
        for result in retrieved_results[:k]
    ]

    relevant_count = sum(
        1 for chunk_id in retrieved_ids
        if chunk_id in relevant_chunk_ids
    )

    return (
        relevant_count / len(relevant_chunk_ids)
        if relevant_chunk_ids else 0
    )