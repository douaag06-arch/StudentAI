from src.pdf_processing.pdf_processor import process_pdf
from src.rag.chunker import split_into_chunks
from src.rag.tfidf_search import search_with_tfidf
from src.rag.embedding_search import search_with_embeddings
from src.rag.evaluation import precision_at_k, recall_at_k
from tests_des_fonctions.test_questions import questions


# Charger le PDF
with open(r"C:\Users\LENOVO\Desktop\M2-DS\StudentAI\tests_des_fonctions\test_ocr.pdf", "rb") as file:
    text = process_pdf(file)

# Diviser le texte en chunks
chunks = split_into_chunks(text)

# Tester les deux méthodes
methods = {
    "TF-IDF": search_with_tfidf,
    "Embeddings": search_with_embeddings
}

for method_name, search_function in methods.items():

    print("\nMéthode :", method_name)

    total_precision = 0
    total_recall = 0

    for item in questions:

        results = search_function(
            item["question"],
            chunks,
            top_k=3
        )

        precision = precision_at_k(
            results,
            item["relevant_chunk_ids"]
        )

        recall = recall_at_k(
            results,
            item["relevant_chunk_ids"]
        )

        total_precision += precision
        total_recall += recall

        print("\nQuestion :", item["question"])
        print("Precision@3 :", round(precision, 2))
        print("Recall@3 :", round(recall, 2))

    print("\nMoyenne Precision@3 :", round(total_precision / len(questions), 2))
    print("Moyenne Recall@3 :", round(total_recall / len(questions), 2))