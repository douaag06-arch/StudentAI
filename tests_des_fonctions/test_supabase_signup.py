
import os
from dotenv import load_dotenv
from data.supabase_client import supabase

load_dotenv()

email = os.getenv("SUPABASE_NEW_TEST_EMAIL")
password = os.getenv("SUPABASE_NEW_TEST_PASSWORD")

response = supabase.auth.sign_up({
    "email": email,
    "password": password,
    "options": {
        "data": {
            "full_name": "Etudiant Test"
        }
    }
})

print("Compte créé !")
print("UID :", response.user.id)
