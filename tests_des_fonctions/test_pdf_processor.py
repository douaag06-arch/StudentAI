from src.pdf_processing.pdf_processor import process_pdf

# Test 1 : PDF normal
with open(r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test.pdf", "rb") as file:
    text = process_pdf(file)

print("=== PDF NORMAL ===")
print(text)
print("Nombre de caractères :", len(text))


# Test 2 : PDF scanné
with open(r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf", "rb") as file:
    text = process_pdf(file)

print("\n=== PDF SCANNÉ ===")
print(text)
print("Nombre de caractères :", len(text))