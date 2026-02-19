import streamlit as st
import os
import random
from datetime import datetime
import pandas as pd

from auth.user import get_usuario
from services.pix_api import consultar_pagamento_pix
from services.validador_api import validar_comprovante_pix

# =========================
# ⚙️ CONFIG
# =========================
st.set_page_config(page_title="Upload de Comprovante")

CSV_PATH = os.path.join("data", "databricks_registers", "comprovantes.csv")
UPLOAD_DIR = os.path.join("data", "blob_storage_upload")

CSV_COLUMNS = [
    "token",
    "arquivo",
    "valor",
    "pagador",
    "data_pagamento",
    "endToEndId",
    "status",
    "motivo_excecao",
    "email_vendedor",
    "data_envio",
    "usuario_tesouraria",
    "data_ultima_atualizacao",
]

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)

# =========================
# 🔁 STATE
# =========================
for key, default in {
    "envio_concluido": False,
    "mensagem_status": "",
    "status_final": "",
    "processado": False,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

if "token" not in st.session_state:
    st.session_state.token = ""

# =========================
# 👤 USUÁRIO
# =========================
usuario = get_usuario()

# =========================
# ⬅️ HOME
# =========================
if st.button("⬅️ Voltar para Home"):
    st.switch_page("Home.py")

st.title("📤 Enviar Comprovante PIX")
st.markdown("---")

# =========================
# ✅ RESULTADO FINAL
# =========================
if st.session_state.envio_concluido:
    if st.session_state.status_final == "VALIDADO_AUTOMATICO":
        st.success(st.session_state.mensagem_status)
        st.markdown("### 🔑 Token do comprovante")
        st.code(st.session_state.token)
    else:
        st.warning(st.session_state.mensagem_status)

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "➕ Enviar novo comprovante",
            use_container_width=True
        ):
            for k in st.session_state.keys():
                if k in ["envio_concluido", "mensagem_status", "status_final", "processado", "token"]:
                    st.session_state[k] = False if k in ["envio_concluido", "processado"] else ""
            st.rerun()

    with col2:
        if st.button(
            "🏠 Voltar para Home",
            use_container_width=True
        ):
            st.switch_page("Home.py")

    st.stop()

# =========================
# 📝 FORMULÁRIO
# =========================
arquivo = st.file_uploader(
    "Comprovante PIX (imagem ou PDF)",
    type=["png", "jpg", "jpeg", "pdf"]
)

if arquivo:
    st.subheader("📎 Pré-visualização")
    if arquivo.type.startswith("image"):
        st.image(arquivo, width=250)
    else:
        st.info("📄 Arquivo PDF carregado.")

with st.form("form_comprovante"):
    st.subheader("📝 Informações do Comprovante")
    valor = st.number_input("Valor do PIX (R$)", min_value=0.01, format="%.2f")
    pagador = st.text_input("Nome do pagador")
    data_pagamento = st.date_input("Data do pagamento")
    end_to_end = st.text_input("EndToEndId")
    submitted = st.form_submit_button("✅ Enviar para validação")

# 🚀 SUBMISSÃO
if submitted and not st.session_state.processado:

    with st.spinner("⏳ Enviando comprovante e validando pagamento..."):

        # 🔒 trava execução
        st.session_state.processado = True

        # ✅ validações
        if not arquivo:
            st.error("❌ É necessário anexar o comprovante.")
            st.session_state.processado = False
            st.stop()

        if not end_to_end.strip():
            st.error("❌ EndToEndId é obrigatório.")
            st.session_state.processado = False
            st.stop()

        # 🆔 token
        ano_2d = datetime.now().strftime("%y")
        random_digits = f"{random.randint(0, 999999):06d}"
        end_suffix = end_to_end.strip()[-4:]
        token = f"{ano_2d}{random_digits}{end_suffix}"
        st.session_state.token = token

        timestamp_envio = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 💾 salva arquivo
        nome_arquivo = f"{token}_{arquivo.name}"
        upload_path = os.path.join(UPLOAD_DIR, nome_arquivo)
        with open(upload_path, "wb") as f:
            f.write(arquivo.getbuffer())

        # 📄 registro inicial
        df_novo = pd.DataFrame([{
            "token": token,
            "arquivo": nome_arquivo,
            "valor": valor,
            "pagador": pagador,
            "data_pagamento": str(data_pagamento),
            "endToEndId": end_to_end,
            "status": "RECEBIDO",
            "motivo_excecao": "",
            "email_vendedor": usuario["email"],
            "data_envio": timestamp_envio,
            "usuario_tesouraria": "",
            "data_ultima_atualizacao": "",
        }], columns=CSV_COLUMNS)

        df_novo.to_csv(
            CSV_PATH,
            mode="a",
            header=not os.path.exists(CSV_PATH) or os.path.getsize(CSV_PATH) == 0,
            index=False,
            encoding="utf-8",
            lineterminator="\n",
        )

        # 🔍 consulta API PIX
        resultado_api = consultar_pagamento_pix(end_to_end)

        if resultado_api["status"] == "OK":
            status_final = "VALIDADO_AUTOMATICO"
            mensagem = "✅ Pagamento encontrado no banco. Comprovante validado automaticamente."
            motivo_csv = ""
        elif resultado_api["status"] == "NAO_ENCONTRADO":
            status_final = "NAO_ENCONTRADO"
            mensagem = "⚠️ Pagamento não encontrado. Encaminhado para análise da tesouraria."
            motivo_csv = ""
        else:
            status_final = "EXCECAO_API"
            mensagem = "⚠️ Não foi possível validar automaticamente. A tesouraria irá analisar."
            motivo_csv = ""

        # 🔁 atualização do registro existente
        df = pd.read_csv(CSV_PATH, dtype=str)
        mask = df["token"] == token

        if not mask.any():
            st.error("❌ Erro interno: registro não encontrado.")
            st.stop()

        df.loc[mask, "status"] = status_final
        df.loc[mask, "motivo_excecao"] = motivo_csv  # ✅ sempre ""
        df.loc[mask, "data_ultima_atualizacao"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        df.to_csv(
            CSV_PATH,
            index=False,
            encoding="utf-8",
            lineterminator="\n",
        )

    # ✅ feedback final
    st.session_state.envio_concluido = True
    st.session_state.status_final = status_final
    st.session_state.mensagem_status = mensagem

    st.rerun()