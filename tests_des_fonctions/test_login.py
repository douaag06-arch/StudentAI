
import os
from dotenv import load_dotenv
from src.database.auth import login_user

load_dotenv()

email = os.getenv("SUPABASE_TEST_EMAIL")
password = os.getenv("SUPABASE_TEST_PASSWORD")

response = login_user(email, password)

print("Connexion réussie !")
print("UID :", response.user.id)
print("Email :", response.user.email)
