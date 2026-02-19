import streamlit as st

def get_usuario():
    if "usuario" not in st.session_state:
        st.session_state.usuario = {
            "nome": "Rafael Silva",
            "email": "rafael@bemol.com.br",
            "perfil": "TESOURARIA"
        }
    return st.session_state.usuario