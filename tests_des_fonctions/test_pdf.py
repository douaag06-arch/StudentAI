from src.pdf_processing.pdf_reader import extract_text_from_pdf

pdf_path = r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test.pdf"
with open(pdf_path, "rb") as file:
    text = extract_text_from_pdf(file)

print("Texte extrait :")
print(repr(text))
print("Nombre de caractères :", len(text))