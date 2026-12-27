
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


# Charger le modèle multilingue
model = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)


# Calculer les embeddings des chunks une seule fois
def encode_chunks(chunks):
    return model.encode(chunks)


def search_with_embeddings(query, chunks, top_k=3, chunk_embeddings=None):

    # Calculer les embeddings uniquement s'ils ne sont pas fournis
    if chunk_embeddings is None:
        chunk_embeddings = encode_chunks(chunks)

    # Transformer la question en embedding
    query_embedding = model.encode([query])

    # Calculer les similarités
    similarities = cosine_similarity(
        query_embedding,
        chunk_embeddings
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
