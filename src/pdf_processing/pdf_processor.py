from src.pdf_processing.pdf_reader import extract_text_from_pdf
from src.pdf_processing.ocr_reader import extract_text_with_ocr


def process_pdf(pdf_file):
    # 1. Essayer d'extraire le texte directement
    text = extract_text_from_pdf(pdf_file)

    # 2. Si le texte est suffisant, retourner le résultat
    if len(text) >= 50:
        return text

    # 3. Sinon, utiliser l'OCR
    print("PDF scanné détecté : lancement de l'OCR...")
    text = extract_text_with_ocr(pdf_file)

    return text