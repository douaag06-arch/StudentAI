import pymupdf

def extract_text_from_pdf(pdf_file):
    text = ""

    pdf_file.seek(0)

    with pymupdf.open(
        stream=pdf_file.read(),
        filetype="pdf"
    ) as pdf:
        for page in pdf:
            text += page.get_text() + "\n"

    return text.strip()