
from src.rag.embedding_search import search_with_embeddings


def retrieve_relevant_chunks(query, chunks, top_k=3, chunk_embeddings=None):

    results = search_with_embeddings(
        query,
        chunks,
        top_k,
        chunk_embeddings
    )

    return results
