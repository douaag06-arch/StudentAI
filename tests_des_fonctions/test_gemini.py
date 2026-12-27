from src.rag.llm_client import generate_response

prompt = "Explique brièvement ce qu'est le machine learning."

response = generate_response(prompt)

print("\nRéponse de Gemini :")
print(response)