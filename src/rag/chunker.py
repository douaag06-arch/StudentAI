
def split_into_chunks(text, chunk_size=500, overlap=50):
    chunks = []

    # Nettoyer le texte
    text = " ".join(text.split())

    start = 0

    while start < len(text):
        end = start + chunk_size

        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
