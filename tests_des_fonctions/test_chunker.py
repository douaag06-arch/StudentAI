from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks


# Extraire le texte du PDF
with open(r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test.pdf", "rb") as file:
    text = process_pdf(file)

# Découper le texte
chunks = split_into_chunks(text)

# Afficher les résultats
print("Nombre de chunks :", len(chunks))

for i, chunk in enumerate(chunks, start=1):
    print(f"\n--- CHUNK {i} ---")
    print(chunk)
