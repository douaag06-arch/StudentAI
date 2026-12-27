
from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks
from src.rag.embedding_search import search_with_embeddings


# 1. Extraire le texte du PDF
with open(r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf", "rb") as file:
    text = process_pdf(file)


# 2. Découper le texte en chunks
chunks = split_into_chunks(text)


# 3. Poser la même question que TF-IDF
query = "Quelles sont les caractéristiques d'un PDF scanné ?"


# 4. Rechercher avec les embeddings
results = search_with_embeddings(query, chunks, top_k=3)


# 5. Afficher les résultats
print("\nQuestion :", query)
print("\nRésultats avec les embeddings :")

for i, result in enumerate(results, start=1):
    print(f"\n--- Résultat {i} ---")
    print("Score :", round(result["score"], 3))
    print("Passage :", result["chunk"])
