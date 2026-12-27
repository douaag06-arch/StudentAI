import os
from dotenv import load_dotenv
from supabase import create_client


# Charger les variables du fichier .env
load_dotenv()

# Récupérer les informations Supabase
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")

# Vérifier les variables
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Les informations Supabase sont introuvables dans .env")

# Créer le client Supabase
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)