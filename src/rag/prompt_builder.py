
def build_prompt(query, retrieved_chunks):

    context = ""

    for result in retrieved_chunks:
        context += result["chunk"] + "\n\n"

    prompt = f"""
Tu es un assistant pédagogique pour les étudiants.

Réponds à la question en utilisant uniquement
les informations présentes dans le contexte.

Si le contexte ne contient pas la réponse,
indique clairement que l'information n'est pas disponible
dans le cours.

Contexte :
{context}

Question :
{query}

Réponse :
"""

    return prompt
