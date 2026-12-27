import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("La clé GEMINI_API_KEY est introuvable dans .env")

client = genai.Client(api_key=API_KEY)


def generate_response(prompt):

    start = time.perf_counter()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    end = time.perf_counter()

    print(f"Temps de réponse Gemini : {end - start:.2f} secondes")

    return response.text