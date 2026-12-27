
import os
from dotenv import load_dotenv
from src.database.auth import login_user, logout_user

load_dotenv()

email = os.getenv("SUPABASE_TEST_EMAIL")
password = os.getenv("SUPABASE_TEST_PASSWORD")

# Connexion
login_user(email, password)
print("Connexion réussie !")

# Déconnexion
logout_user()
print("Déconnexion réussie !")
