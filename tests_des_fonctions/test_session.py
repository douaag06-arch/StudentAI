
import streamlit as st
import os
from dotenv import load_dotenv

from src.database.session import init_session, save_session, clear_session
from src.database.auth import login_user

load_dotenv()

st.title("Test de gestion de session")

init_session()

if st.button("Tester save_session"):
    email = os.getenv("SUPABASE_TEST_EMAIL")
    password = os.getenv("SUPABASE_TEST_PASSWORD")

    response = login_user(email, password)
    save_session(response)

    st.success("Session enregistrée avec succès !")

if st.button("Tester clear_session"):
    clear_session()
    st.success("Session effacée !")

st.write("Utilisateur :", st.session_state.user)
st.write("Authentifié :", st.session_state.is_authenticated)
