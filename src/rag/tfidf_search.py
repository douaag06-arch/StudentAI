
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def search_with_tfidf(query, chunks, top_k=3):

    # Transformer les chunks en vecteurs TF-IDF
    vectorizer = TfidfVectorizer()

    chunk_vectors = vectorizer.fit_transform(chunks)

    # Transformer la question
    query_vector = vectorizer.transform([query])

    # Calculer la similarité
    similarities = cosine_similarity(
        query_vector,
        chunk_vectors
    )[0]

    # Trier les chunks selon leur pertinence
    results = similarities.argsort()[::-1][:top_k]

    return [
    {
        "chunk": chunks[i],
        "chunk_index": int(i),
        "score": float(similarities[i])
    }
    for i in results
    if similarities[i] > 0
]
