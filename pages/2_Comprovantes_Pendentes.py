import streamlit as st
import pandas as pd
import os
from datetime import datetime
from auth.user import get_usuario

st.set_page_config(
    page_title="Validações",
    layout="wide"
)

# =========================
# 👤 USUÁRIO LOGADO
# =========================
usuario = get_usuario()

# =========================
# ⬅️ HOME
# =========================
if st.button("⬅️ Voltar para Home"):
    st.switch_page("Home.py")

st.title("📊 Comprovantes")
st.caption(f"Usuário: {usuario['nome']} | Perfil: {usuario['perfil']}")
st.markdown("---")

CSV_PATH = os.path.join("data", "databricks_registers", "comprovantes.csv")

MENSAGEM_VAZIO = "📭 Nenhum comprovante disponível no momento."

if not os.path.exists(CSV_PATH) or os.path.getsize(CSV_PATH) == 0:
    st.info(MENSAGEM_VAZIO)
    st.stop()

df = pd.read_csv(CSV_PATH, dtype=str)

# =========================
# 🔐 CONTROLE DE VISÃO
# =========================

COLUNAS_OCULTAS = ["arquivo"]

df_pendentes = df[df["status"] != "VALIDADO_AUTOMATICO"]

if usuario["perfil"] == "VENDEDOR":

    df_visao = df_pendentes[df_pendentes["email_vendedor"] == usuario["email"]]

    st.subheader("📋 Seus comprovantes enviados")

    if df_visao.empty:
        st.info(MENSAGEM_VAZIO)
    else:
        df_visao_view = df_visao.drop(columns=COLUNAS_OCULTAS, errors="ignore")
        st.dataframe(df_visao_view, use_container_width=True, hide_index=True)

elif usuario["perfil"] == "TESOURARIA":

    st.subheader("📋 Todos os comprovantes")

    if df_pendentes.empty:
        st.info(MENSAGEM_VAZIO)
        st.stop()

    df_view = df_pendentes.drop(columns=COLUNAS_OCULTAS, errors="ignore")
    st.dataframe(df_view, use_container_width=True, hide_index=True)

    st.markdown("---")

    # =========================
    # ✏️ EDIÇÃO (TESOURARIA)
    # =========================

    st.subheader("✏️ Decisão da Tesouraria")

    token_selecionado = st.selectbox(
        "Selecione o comprovante",
        options=df_pendentes["token"].tolist()
    )

    registro = df[df["token"] == token_selecionado]

    if registro.empty:
        st.error(MENSAGEM_VAZIO)
        st.stop()

    registro = registro.iloc[0]

    st.markdown("### 📎 Comprovante enviado")

    arquivo_nome = registro["arquivo"]
    arquivo_path = os.path.join("data", "blob_storage_upload", arquivo_nome)

    if not os.path.exists(arquivo_path):
        st.error("❌ Arquivo do comprovante não encontrado.")
    else:
        # Se for imagem
        if arquivo_nome.lower().endswith((".png", ".jpg", ".jpeg")):
            st.image(arquivo_path, caption="Comprovante PIX", width=300)

        # Se for PDF
        elif arquivo_nome.lower().endswith(".pdf"):
            with open(arquivo_path, "rb") as f:
                st.download_button(
                    label="📄 Baixar comprovante (PDF)",
                    data=f,
                    file_name=arquivo_nome,
                    mime="application/pdf"
                )
        else:
            st.info("ℹ️ Tipo de arquivo não suportado para visualização.")

    STATUS_TESOURARIA = [
        "VALIDADO_MANUAL",
        "NEGADO",
    ]

    with st.form("form_edicao"):
        status = st.selectbox(
            "Decisão",
            STATUS_TESOURARIA,
            index=0
        )

        valor_motivo = registro.get("motivo_excecao", "")
        if pd.isna(valor_motivo):
            valor_motivo = ""

        motivo = st.text_area(
            "Observações da Tesouraria",
            value=valor_motivo
        )

        salvar = st.form_submit_button("💾 Salvar decisão")

    # =========================
    # 💾 PERSISTÊNCIA
    # =========================
    if salvar:
        mask = df["token"] == token_selecionado

        df.loc[mask, "status"] = status
        df.loc[mask, "motivo_excecao"] = motivo
        df.loc[mask, "usuario_tesouraria"] = usuario["email"]
        df.loc[mask, "data_ultima_atualizacao"] = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        df.to_csv(
            CSV_PATH,
            index=False,
            encoding="utf-8",
            lineterminator="\n"
        )

        st.success("✅ Decisão registrada com sucesso!")
        st.rerun()

else:
    st.error("Perfil de usuário não reconhecido.")