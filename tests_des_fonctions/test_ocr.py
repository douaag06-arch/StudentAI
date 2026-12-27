from src.pdf_processing.ocr_reader import extract_text_with_ocr

pdf_path = r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf"

with open(pdf_path, "rb") as file:
    text = extract_text_with_ocr(file)

print("Texte reconnu par OCR :")
print(text)

print("\nNombre de caractères :", len(text))