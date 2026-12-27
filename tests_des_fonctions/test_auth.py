
import os
from dotenv import load_dotenv
from src.database.auth import register_user

load_dotenv()

email = os.getenv("SUPABASE_NEW_TEST_EMAIL")
password = os.getenv("SUPABASE_NEW_TEST_PASSWORD")

response = register_user(
    email,
    password,
    "Nouvel Etudiant"
)

if response.user:
    print("Inscription réussie !")
    print("UID :", response.user.id)
else:
    print("Inscription effectuée, mais confirmation e-mail nécessaire.")
