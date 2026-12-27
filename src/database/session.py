import base64
import json
import os
import time

import streamlit as st
from data.supabase_client import supabase


def init_session():
    if "user" not in st.session_state:
        st.session_state.user = None

    if "access_token" not in st.session_state:
        st.session_state.access_token = None

    if "refresh_token" not in st.session_state:
        st.session_state.refresh_token = None

    if "is_authenticated" not in st.session_state:
        st.session_state.is_authenticated = False


def save_session(response):
    session = response.session

    st.session_state.user = response.user
    st.session_state.access_token = session.access_token
    st.session_state.refresh_token = session.refresh_token
    st.session_state.is_authenticated = True

    # Le client authentifié de cette session sera recréé avec les nouveaux jetons.
    st.session_state.pop("_supabase_client", None)


def clear_session():
    client = st.session_state.pop("_supabase_client", None)
    if client is not None:
        try:
            client.auth.sign_out()
        except Exception:
            pass
    st.session_state.user = None
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.is_authenticated = False


# ---------------------------------------------------------------------------
# Client Supabase authentifié, propre à chaque session Streamlit
# ---------------------------------------------------------------------------
# Le client importé depuis data/supabase_client.py est unique pour tout le serveur :
# une déconnexion (dans n'importe quel onglet) le remet sur la clé publique, et les
# requêtes partent alors avec le rôle "anon". Chaque étudiant connecté reçoit donc
# ici son propre client, qui envoie son JWT (rôle "authenticated") à chaque requête.

def _project_url_and_key():
    url = getattr(supabase, "supabase_url", None) or os.getenv("SUPABASE_URL")
    key = getattr(supabase, "supabase_key", None) or os.getenv("SUPABASE_KEY") or os.getenv("SUPABASE_ANON_KEY")
    if not url or not key:
        raise RuntimeError("URL ou clé Supabase introuvable (vérifie data/supabase_client.py ou ton fichier .env).")
    return str(url), str(key)


def _jwt_claims(token):
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload))
    except Exception:
        return {}


def current_role():
    """Rôle utilisé pour les requêtes : "authenticated" si l'étudiant est connecté, sinon "anon"."""
    token = st.session_state.get("access_token")
    return _jwt_claims(token).get("role", "anon") if token else "anon"


def get_supabase():
    """Renvoie le client Supabase de l'étudiant connecté (rôle authenticated).

    Le jeton est rafraîchi automatiquement quand il arrive à expiration (après 1 h par défaut).
    """
    from supabase import create_client

    access = st.session_state.get("access_token")
    refresh = st.session_state.get("refresh_token")
    if not access or not refresh:
        raise RuntimeError("Tu n'es pas connectée à Supabase : reconnecte-toi puis réessaie.")

    client = st.session_state.get("_supabase_client")
    if client is None:
        url, key = _project_url_and_key()
        client = create_client(url, key)
        # set_session rafraîchit les jetons s'ils ont expiré, puis place le JWT
        # dans les en-têtes de la base (PostgREST) et du stockage.
        result = client.auth.set_session(access, refresh)
        st.session_state._supabase_client = client
        session = getattr(result, "session", None)
    else:
        # Jeton bientôt expiré : on le rafraîchit avant la requête.
        expires_at = _jwt_claims(access).get("exp", 0)
        session = client.auth.refresh_session(refresh).session if expires_at - time.time() < 60 else None

    if session is not None:
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token
    return client