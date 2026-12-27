import pymupdf
import pytesseract
from PIL import Image
import io


def extract_text_with_ocr(pdf_file, language="fra+eng"):
    text = ""

    pdf_file.seek(0)

    with pymupdf.open(stream=pdf_file.read(), filetype="pdf") as pdf:

        for page in pdf:

            # Convertir la page PDF en image
            pix = page.get_pixmap(dpi=300)

            # Convertir l'image en format compatible avec Pillow
            image = Image.open(io.BytesIO(pix.tobytes("png")))

            # Extraire le texte avec Tesseract
            page_text = pytesseract.image_to_string(
                image,
                lang=language
            )

            text += page_text + "\n"

    return text.strip()