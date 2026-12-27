
from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks
from src.rag.retriever import retrieve_relevant_chunks


# Charger le PDF
with open(
    r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf",
    "rb"
) as file:
    text = process_pdf(file)

# Découper le texte
chunks = split_into_chunks(text)

# Poser une question
question = "Pourquoi utilise-t-on l'OCR ?"

# Rechercher les passages pertinents
results = retrieve_relevant_chunks(question, chunks)

# Afficher les résultats
for result in results:
    print("\nChunk :", result["chunk_index"])
    print("Score :", round(result["score"], 3))
    print("Contenu :", result["chunk"])
