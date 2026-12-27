from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks
from src.rag.rag_pipeline import answer_question


# Charger un cours PDF
with open(
    "tests_des_fonctions/test_ocr.pdf",
    "rb"
) as file:
    text = process_pdf(file)


# Découper le cours
chunks = split_into_chunks(text)


# Poser une question
question = "Pourquoi utilise-t-on l'OCR ?"


# Obtenir la réponse
response = answer_question(question, chunks)


print("\nRéponse de StudentAI :")
print(response)