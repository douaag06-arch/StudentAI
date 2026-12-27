
from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks
from src.rag.retriever import retrieve_relevant_chunks
from src.rag.prompt_builder import build_prompt


# 1. Charger le PDF
with open(
    r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf",
    "rb"
) as file:
    text = process_pdf(file)

# 2. Découper le texte
chunks = split_into_chunks(text)

# 3. Rechercher les passages pertinents
question = "Pourquoi utilise-t-on l'OCR ?"

results = retrieve_relevant_chunks(question, chunks)

# 4. Construire le prompt
prompt = build_prompt(question, results)

# 5. Afficher le prompt
print("\n========== PROMPT GÉNÉRÉ ==========\n")
print(prompt)
