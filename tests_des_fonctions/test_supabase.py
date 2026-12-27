
from data.supabase_client import supabase

response = supabase.table("courses").select("*").execute()

print("Connexion à Supabase réussie !")
print("Données :", response.data)
