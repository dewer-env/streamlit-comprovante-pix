import streamlit as st
import base64
from auth.user import get_usuario


st.set_page_config(
    page_title="Validador PIX",
    layout="centered"
)

# --- USUÁRIO SIMULADO ---

usuario = get_usuario()

# --- LOGO ---

st.markdown(
    "<h1 style='text-align: center;'>📨</h1>",
    unsafe_allow_html=True
)

# --- TÍTULO ---
st.markdown(
    "<h1 style='text-align: center;'>Validador de Comprovantes PIX</h1>",
    unsafe_allow_html=True
)

st.markdown("---")

st.markdown(
    f"<h3 style='text-align: center;'>Olá, {usuario['nome']} 👋</h3>",
    unsafe_allow_html=True
)

st.markdown("<br>", unsafe_allow_html=True)

# --- BOTÕES ---
col1, col2 = st.columns(2)

with col1:
    if st.button("📤 Enviar comprovante", use_container_width=True):
        st.switch_page("pages/1_Enviar_Comprovante.py")

with col2:
    if st.button("📊 Comprovantes pendentes", use_container_width=True):
        st.switch_page("pages/2_Comprovantes_Pendentes.py")

st.markdown("<br><br>", unsafe_allow_html=True)

st.info(
    "Esta é uma aplicação interna para validação de comprovantes PIX."
)

# --- Logo Footer ---

def image_to_base64(path):
    with open(path, "rb") as img:
        return base64.b64encode(img.read()).decode()

img_base64 = image_to_base64("assets/bemol_logo.png")

st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    f"""
    <div style="display:flex; justify-content:center; margin-top:40px;">
        <img src="data:image/png;base64,{img_base64}" width="200">
    </div>
    """,
    unsafe_allow_html=True
)