from src.rag.retriever import retrieve_relevant_chunks
from src.rag.prompt_builder import build_prompt
from src.rag.llm_client import generate_response


def answer_question(query, chunks):

    # 1. Rechercher les passages pertinents
    retrieved_chunks = retrieve_relevant_chunks(
        query,
        chunks
    )

    # 2. Construire le prompt
    prompt = build_prompt(
        query,
        retrieved_chunks
    )

    # 3. Générer la réponse avec Gemini
    response = generate_response(prompt)

    return response