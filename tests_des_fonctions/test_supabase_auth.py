
import os
from dotenv import load_dotenv
from data.supabase_client import supabase

load_dotenv()

email = os.getenv("SUPABASE_TEST_EMAIL")
password = os.getenv("SUPABASE_TEST_PASSWORD")

response = supabase.auth.sign_in_with_password({
    "email": email,
    "password": password
})

print("Utilisateur connecté :", response.user.id)

result = supabase.table("courses").select("*").execute()

print("Cours accessibles :", result.data)
