import streamlit as st
import pandas as pd
from pathlib import Path

import time

# Auto refresh manual
time.sleep(10)
st.query_params.update()
#st.rerun()

st.set_page_config(
    page_title="Monitor Multimodal de Glicemia",
    layout="wide"
)

st.title("📈 Monitor Multimodal de Glicemia com IoT + IA")

st.markdown("""
Este dashboard mostra, em tempo quase real, os dados fundidos do CGM e da smart ring,
bem como as predições do modelo de IA e os alertas gerados.
""")

# Auto-refresh a cada 10 segundos
#st_autorefresh = st.experimental_rerun  # compat de nome se mudar versões
#st.sidebar.markdown("⏱️ A página recarrega automaticamente ao atualizar os arquivos CSV.")

# Caminhos dos arquivos
FUSION_CSV = Path("dataset_multimodal_online.csv")
PRED_CSV = Path("predicoes_alertas.csv")

# COLUNAS DE LAYOUT
col1, col2 = st.columns([2, 1])

# BLOCO 1: SINAIS MULTIMODAIS
with col1:
    st.subheader("Sinais Multimodais (CGM + Smart Ring)")

    if FUSION_CSV.exists():
        df_fusion = pd.read_csv(FUSION_CSV)

        # Converte timestamp
        df_fusion["timestamp"] = pd.to_datetime(df_fusion["timestamp"])

        # Ordena
        df_fusion = df_fusion.sort_values("timestamp")

        # Mostra últimos N
        n = st.slider("Quantidade de pontos recentes (sinais):", 50, 500, 200, step=50)
        df_recent = df_fusion.tail(n)

        # Métricas instantâneas
        latest = df_recent.iloc[-1]

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Glicose atual (mg/dL)", f"{latest['glucose']:.1f}")
        c2.metric("FC (bpm)", int(latest["hr"]))
        c3.metric("HRV (ms)", int(latest["hrv"]))
        c4.metric("Temp (°C)", f"{latest['temp']:.2f}")

        # Gráfico de série temporal
        st.line_chart(
            df_recent.set_index("timestamp")[["glucose", "hr"]],
            height=300
        )

        with st.expander("Ver dados multimodais brutos"):
            st.dataframe(df_recent)
    else:
        st.info("Aguardando geração do arquivo dataset_multimodal_online.csv pelo fusion_service.py")

# BLOCO 2: PREDIÇÕES E ALERTAS
with col2:
    st.subheader("Predições do Modelo & Alertas")

    if PRED_CSV.exists():
        df_pred = pd.read_csv(PRED_CSV)
        df_pred["timestamp"] = pd.to_datetime(df_pred["timestamp"])
        df_pred = df_pred.sort_values("timestamp")

        # Última linha = estado atual
        last = df_pred.iloc[-1]

        st.markdown("### Estado atual")

        estado = last["estado"]
        cor = "🔵"
        if estado == "HIPOGLICEMIA":
            cor = "🟥"
        elif estado == "HIPERGLICEMIA":
            cor = "🟧"
        elif estado == "NORMAL":
            cor = "🟢"

        st.markdown(f"""
- {cor} **Estado:** {estado}  
- 🕒 **Horário:** {last['timestamp']}  
- 💉 **Glicose atual:** {last['glicose_atual']} mg/dL  
- 🔮 **Glicose prevista:** {last['glicose_prevista']} mg/dL  
""")

        st.markdown("---")
        st.markdown("### Últimos alertas")

        # Filtra só o que não é NORMAL
        df_alertas = df_pred[df_pred["estado"] != "NORMAL"].tail(20)

        if df_alertas.empty:
            st.success("Nenhum alerta crítico recente.")
        else:
            st.dataframe(
                df_alertas[["timestamp", "glicose_atual", "glicose_prevista", "estado"]]
                .sort_values("timestamp", ascending=False)
            )

    else:
        st.info("Aguardando geração do arquivo predicoes_alertas.csv pelo servico_ia_alertas.py")
