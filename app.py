from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data_rj import MUNICIPIOS_RJ, calcular_nivel_alerta, gerar_fallback_municipio

FUSO_RJ = ZoneInfo("America/Sao_Paulo")

st.set_page_config(
    page_title="Sala de Situação Climática — Estado do RJ",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        @import url('https://googleapis.com');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        .stApp {
            background-color: #f8fafc;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1440px;
        }

        .hero-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #1d4ed8 100%);
            padding: 24px 30px;
            border-radius: 16px;
            color: #ffffff;
            margin-bottom: 22px;
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.18);
            color: #7dd3fc;
            border: 1px solid rgba(56, 189, 248, 0.35);
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            padding: 4px 10px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: -0.025em;
            margin: 0;
            line-height: 1.2;
        }
        .hero-subtitle {
            font-size: 0.9rem;
            color: #cbd5e1;
            margin-top: 6px;
            margin-bottom: 0;
        }

        .section-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0 0 4px 0;
            letter-spacing: -0.01em;
        }
        .section-subtitle {
            font-size: 0.8rem;
            color: #64748b;
            margin: 0 0 12px 0;
        }
        .sidebar-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0 0 12px 0;
        }

        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 18px 20px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 18px rgba(15, 23, 42, 0.07);
        }
        div[data-testid="stMetricLabel"] {
            font-size: 0.78rem !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748b !important;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.85rem !important;
            font-weight: 800 !important;
            color: #0f172a !important;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #ffffff;
            border-radius: 14px !important;
            border: 1px solid #e2e8f0 !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
            padding: 8px;
        }

        section[data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }

        .stButton > button {
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid #cbd5e1;
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            border-color: #2563eb;
            color: #2563eb;
        }

        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=600, show_spinner=False)
def obter_dados_meteorologicos():
    agora_rj = datetime.now(FUSO_RJ)
    hora_agora_str = agora_rj.strftime("%Y-%m-%dT%H:00")

    lats = ",".join(str(m["lat"]) for m in MUNICIPIOS_RJ)
    lons = ",".join(str(m["lon"]) for m in MUNICIPIOS_RJ)
    url = (
        f"https://open-meteo.com?"
        f"latitude={lats}&longitude={lons}"
        f"&current=precipitation"
        f"&hourly=precipitation,precipitation_probability"
        f"&daily=precipitation_sum"
        f"&timezone=America/Sao_Paulo&past_days=3&forecast_days=3"
    )

    headers = {
        "User-Agent": "DashboardRiscoClimaticoRJ/1.0 (https://streamlit.app)",
        "Accept": "application/json",
    }

    try:
        resp = requests.get(url, headers=headers, timeout=15)
        resp.raise_for_status()
        payload = resp.json()
        resultados = payload if isinstance(payload, list) else [payload]

        registros = []
        for m, item in zip(MUNICIPIOS_RJ, resultados):
            chuva_atual = float(item.get("current", {}).get("precipitation", 0.0) or 0.0)

            daily_sum = item.get("daily", {}).get("precipitation_sum", []) or []
            acum_72h = round(sum(float(v or 0.0) for v in daily_sum[:3]), 1)
            prev_72h = round(sum(float(v or 0.0) for v in daily_sum[3:6]), 1)

            hourly_time = item.get("hourly", {}).get("time", []) or []
            hourly_precip = item.get("hourly", {}).get("precipitation", []) or []
            hourly_prob = item.get("hourly", {}).get("precipitation_probability", []) or []

            if hora_agora_str in hourly_time:
                idx_atual = hourly_time.index(hora_agora_str)
            else:
                idx_atual = min(72 + agora_rj.hour, max(0, len(hourly_precip) - 1))

            acum_24h = round(sum(float(v or 0.0) for v in hourly_precip[max(0, idx_atual - 24) : idx_atual + 1]), 1)
            prev_24h = round(sum(float(v or 0.0) for v in hourly_precip[idx_atual + 1 : idx_atual + 25]), 1)

            ini = max(0, idx_atual - 24)
            fim = min(len(hourly_time), idx_atual + 24)

            horarios_fmt = []
            for t in hourly_time[ini:fim]:
                try:
                    dt = datetime.fromisoformat(t)
                    horarios_fmt.append(dt.strftime("%d/%m %H:%M"))
                except ValueError:
                    horarios_fmt.append(t)

            alerta = calcular_nivel_alerta(
                m["risco_deslizamento"], m["risco_alagamento"], chuva_atual, acum_24h
            )

            registros.append(
                {
                    "municipio": m["municipio"],
                    "regiao": m["regiao"],
                    "lat": m["lat"],
                    "lon": m["lon"],
                    "risco_deslizamento": m["risco_deslizamento"],
                    "risco_alagamento": m["risco_alagamento"],
                    "areas_risco_alto": m["areas_risco_alto"],
                    "populacao_exposta": m["populacao_exposta"],
                    "sinistros_12m": m["sinistros_12m"],
                    "chuva_atual": round(chuva_atual, 1),
                    "acum_24h": acum_24h,
                    "prev_24h": prev_24h,
                    "acum_72h": acum_72h,
                    "prev_72h": prev_72h,
                    "alerta": alerta,
                    "serie_horarios": horarios_fmt,
                    "serie_precip": [float(v or 0.0) for v in hourly_precip[ini:fim]],
                    "serie_prob": [float(v or 0.0) for v in hourly_prob[ini:fim]],
                }
            )

        if len(registros) < len(MUNICIPIOS_RJ):
            for m in MUNICIPIOS_RJ[len(registros) :]:
                registros.append(gerar_fallback_municipio(m))

        status_msg = f"Open-Meteo Ao Vivo • Atualizado às {agora_rj.strftime('%d/%m %H:%M')} (Horário de Brasília)"
        return registros, status_msg, True

    except Exception as erro:
        registros = [gerar_fallback_municipio(m) for m in MUNICIPIOS_RJ]
        motivo = getattr(getattr(erro, "response", None), "status_code", "Conexão")
        status_msg = f"Base Estadual RJ ( Contingência API: {motivo} ) • {agora_rj.strftime('%d/%m %H:%M')}"
        return registros, status_msg, False

dados_brutos, status_api, online = obter_dados_meteorologicos()
df_all = pd.DataFrame(dados_brutos)

# Cabeçalho Visual
st.markdown(
    """
    <style>
        @import url('https://googleapis.com');

        :root {
            color-scheme: light !important;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: #f8fafc !important;
            color: #0f172a !important;
        }

        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1440px;
        }

        .hero-banner {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #1d4ed8 100%) !important;
            padding: 22px 26px;
            border-radius: 16px;
            color: #ffffff !important;
            margin-bottom: 20px;
            box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.18);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.22) !important;
            color: #e0f2fe !important;
            border: 1px solid rgba(125, 211, 252, 0.45);
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            padding: 4px 11px;
            border-radius: 999px;
            margin-bottom: 8px;
        }
        .hero-title {
            font-size: 1.55rem;
            font-weight: 800;
            color: #ffffff !important;
            letter-spacing: -0.02em;
            margin: 0;
            line-height: 1.25;
        }
        .hero-subtitle {
            font-size: 0.88rem;
            color: #e2e8f0 !important;
            margin-top: 6px;
            margin-bottom: 0;
        }

        .section-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #0f172a !important;
            margin: 0 0 4px 0;
        }
        .section-subtitle {
            font-size: 0.8rem;
            color: #475569 !important;
            margin: 0 0 12px 0;
        }
        .sidebar-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a !important;
            margin: 0 0 12px 0;
        }

        /* Cards de KPI com alto contraste no celular */
        div[data-testid="stMetric"] {
            background-color: #ffffff !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
        }
        div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] p {
            font-size: 0.76rem !important;
            font-weight: 700 !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #475569 !important;
        }
        div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div {
            font-size: 1.75rem !important;
            font-weight: 800 !important;
            color: #0f172a !important;
        }
        div[data-testid="stMetricDelta"], div[data-testid="stMetricDelta"] div {
            color: #334155 !important;
            font-weight: 500 !important;
        }

        /* Containers brancos */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #ffffff !important;
            border-radius: 14px !important;
            border: 1px solid #cbd5e1 !important;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            padding: 8px;
        }

        /* Sidebar e inputs legíveis no mobile */
        section[data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid #e2e8f0;
        }
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] span {
            color: #0f172a !important;
        }

        .stButton > button {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid #cbd5e1 !important;
        }

        @media (max-width: 768px) {
            .hero-banner { padding: 18px 20px; }
            .hero-title { font-size: 1.25rem; }
            .hero-subtitle { font-size: 0.82rem; }
            div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] div {
                font-size: 1.45rem !important;
            }
        }

        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Barra Lateral de Filtros
# Barra Lateral de Filtros
with st.sidebar:
    st.markdown('<p class="sidebar-title">🎛️ Painel de Controle</p>', unsafe_allow_html=True)
    if st.button("↻ Atualizar Dados Agora", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()

    regioes_opcoes = ["Todas"] + sorted(df_all["regiao"].unique().tolist())
    regiao_sel = st.selectbox("Região de Governo", regioes_opcoes, index=0)

    if regiao_sel == "Todas":
        municipios_opcoes = ["Todos"] + df_all["municipio"].tolist()
    else:
        municipios_opcoes = ["Todos"] + df_all[df_all["regiao"] == regiao_sel]["municipio"].tolist()

    municipio_sel = st.selectbox("Município", municipios_opcoes, index=0)
    risco_sel = st.selectbox("Risco Predominante (Alto)", ["Todos", "Deslizamento", "Alagamento"], index=0)
    alerta_sel = st.selectbox("Nível de Alerta Atual", ["Todos", "Crítico", "Atenção", "Normal"], index=0)

    if st.button("Limpar Filtros", use_container_width=True):
        st.rerun()

    st.divider()
    st.markdown(
        """
        <div style="font-size: 0.78rem; color: #64748b; line-height: 1.55;">
            <strong>Critérios de Alerta:</strong><br>
            🔴 <b>Crítico:</b> Risco Alto + chuva ≥ 40mm/24h<br>
            🟠 <b>Atenção:</b> Risco Alto ≥ 15mm ou Médio ≥ 30mm<br>
            🟢 <b>Normal:</b> Volumes dentro da faixa regular
        </div>
        """,
        unsafe_allow_html=True,
    )

#Aplicação dos Filtros#

df = df_all.copy()
if regiao_sel != "Todas":
    df = df[df["regiao"] == regiao_sel]
if municipio_sel != "Todos":
    df = df[df["municipio"] == municipio_sel]
if risco_sel == "Deslizamento":
    df = df[df["risco_deslizamento"] == "Alto"]
if risco_sel == "Alagamento":
    df = df[df["risco_alagamento"] == "Alto"]
if alerta_sel != "Todos":
    df = df[df["alerta"] == alerta_sel]
peso_alerta = {"Crítico": 3, "Atenção": 2, "Normal": 1}
df["peso"] = df["alerta"].map(peso_alerta)
df = df.sort_values(by=["peso", "acum_24h"], ascending=[False, False]).drop(columns=["peso"]).reset_index(drop=True)

#Cards de KPI (4 colunas)#

k1, k2, k3, k4 = st.columns(4)
qtd_criticos = int((df["alerta"] == "Crítico").sum())
qtd_atencao = int((df["alerta"] == "Atenção").sum())
k1.metric(
label="Municípios em Alerta Crítico",
value=f"{qtd_criticos} / {len(df)}",
delta=f"{qtd_atencao} em nível de Atenção",
delta_color="off",
)
maior_chuva_val = "0.0 mm"
maior_chuva_sub = "Nenhum município"
if len(df) > 0:
    lider = df.sort_values(by="acum_24h", ascending=False).head(1).squeeze()
maior_chuva_val = f"{lider['acum_24h']:.1f} mm"
maior_chuva_sub = f"{lider['municipio']} • {lider['regiao']}"
k2.metric(
label="Maior Acumulado (24h)",
value=maior_chuva_val,
delta=maior_chuva_sub,
delta_color="off",
)
total_areas = int(df["areas_risco_alto"].sum())
total_pop = int(df["populacao_exposta"].sum())
k3.metric(
label="Áreas de Risco Alto Mapeadas",
value=f"{total_areas:,}".replace(",", "."),
delta=f"{total_pop:,} hab. expostos".replace(",", "."),
delta_color="off",
)
total_sinistros = int(df["sinistros_12m"].sum())
k4.metric(
label="Sinistros Registrados (12m)",
value=f"{total_sinistros:,}".replace(",", "."),
delta="Ocorrências históricas no recorte",
delta_color="off",
)
st.write("")

#Seção Principal: Mapa Nativo Plotly (Esquerda) + Gráficos (Direita)#

col_mapa, col_graficos = st.columns((1.15, 1.0), gap="medium")
CORES_ALERTA = {
"Crítico": "#dc2626",
"Atenção": "#f59e0b",
"Normal": "#16a34a",
}
with col_mapa:
    with st.container(border=True):
        st.markdown('🗺️ Mapa de Suscetibilidade e Chuva — Estado do RJ', unsafe_allow_html=True)
st.markdown('Círculos proporcionais à população exposta • Passe o mouse ou clique para inspecionar', unsafe_allow_html=True)
if len(df) == 0:
    st.info("Nenhum município encontrado para os filtros atuais.")
if len(df) > 0:
    fig_map = px.scatter_map(
df,
lat="lat",
lon="lon",
color="alerta",
size="populacao_exposta",
color_discrete_map=CORES_ALERTA,
category_orders={"alerta": ["Crítico", "Atenção", "Normal"]},
size_max=28,
zoom=7.4,
center={"lat": -22.35, "lon": -42.65},
hover_name="municipio",
hover_data={
"regiao": True,
"chuva_atual": ":.1f",
"acum_24h": ":.1f",
"prev_24h": ":.1f",
"risco_deslizamento": True,
"risco_alagamento": True,
"sinistros_12m": True,
"populacao_exposta": ":,",
"lat": False,
"lon": False,
},
labels={
"regiao": "Região",
"alerta": "Alerta",
"chuva_atual": "Chuva Atual (mm/h)",
"acum_24h": "Acum. 24h (mm)",
"prev_24h": "Prev. 24h (mm)",
"risco_deslizamento": "Deslizamento",
"risco_alagamento": "Alagamento",
"sinistros_12m": "Sinistros (12m)",
"populacao_exposta": "Pop. Exposta",
},
)
fig_map.update_layout(
map_style="carto-positron",
height=525,
margin=dict(l=0, r=0, t=0, b=0),
legend=dict(
title="Nível de Alerta",
orientation="h",
yanchor="bottom",
y=0.02,
xanchor="left",
x=0.02,
bgcolor="rgba(255,255,255,0.92)",
bordercolor="#cbd5e1",
borderwidth=1,
),
)
st.plotly_chart(fig_map, use_container_width=True)
with col_graficos:
    with st.container(border=True):
        st.markdown('📊 Acumulado 72h Passadas vs. Previsão 72h (mm)', unsafe_allow_html=True)
st.markdown('Comparativo de volume observado e projetado por município', unsafe_allow_html=True)
if len(df) == 0:
    st.info("Sem dados para exibir.")
if len(df) > 0:
    fig_bar = go.Figure()
fig_bar.add_trace(
go.Bar(
name="Últimas 72h (mm)",
x=df["municipio"],
y=df["acum_72h"],
marker_color="#1d4ed8",
marker_line_width=0,
)
)
fig_bar.add_trace(
go.Bar(
name="Previsão 72h (mm)",
x=df["municipio"],
y=df["prev_72h"],
marker_color="#38bdf8",
marker_line_width=0,
)
)
fig_bar.update_layout(
barmode="group",
height=225,
plot_bgcolor="rgba(0,0,0,0)",
paper_bgcolor="rgba(0,0,0,0)",
margin=dict(l=10, r=10, t=20, b=10),
legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
yaxis=dict(title="mm", gridcolor="#f1f5f9"),
xaxis=dict(tickangle=-25),
)
st.plotly_chart(fig_bar, use_container_width=True)
with st.container(border=True):
    st.markdown('🫧 Correlação: Chuva 24h × Sinistros (12m) × População', unsafe_allow_html=True)
st.markdown('Tamanho da bolha indica a população em área de risco', unsafe_allow_html=True)
if len(df) == 0:
    st.info("Sem dados para exibir.")
if len(df) > 0:
    fig_bubble = px.scatter(
df,
x="acum_24h",
y="sinistros_12m",
size="populacao_exposta",
color="alerta",
color_discrete_map=CORES_ALERTA,
hover_name="municipio",
hover_data={"regiao": True, "populacao_exposta": ":,", "alerta": True},
labels={
"acum_24h": "Chuva Acumulada 24h (mm)",
"sinistros_12m": "Sinistros (12m)",
"alerta": "Alerta",
},
size_max=32,
)
fig_bubble.update_layout(
height=225,
plot_bgcolor="rgba(0,0,0,0)",
paper_bgcolor="rgba(0,0,0,0)",
margin=dict(l=10, r=10, t=20, b=10),
xaxis=dict(gridcolor="#f1f5f9"),
yaxis=dict(gridcolor="#f1f5f9"),
legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)
st.plotly_chart(fig_bubble, use_container_width=True)

#Gráfico 3: Evolução Horária (48h)#

st.write("")
with st.container(border=True):
    foco_row = df.head(1).squeeze() if len(df) > 0 else df_all.head(1).squeeze()
st.markdown(
f'⏱️ Evolução Horária de Precipitação e Probabilidade (48h) — {foco_row["municipio"]}',
unsafe_allow_html=True,
)
st.markdown(
f'Região {foco_row["regiao"]} • Últimas 24h observadas + próximas 24h previstas',
unsafe_allow_html=True,
)
fig_temp = make_subplots(specs=[[{"secondary_y": True}]])
fig_temp.add_trace(
go.Bar(
x=foco_row["serie_horarios"],
y=foco_row["serie_precip"],
name="Precipitação (mm)",
marker_color="rgba(37, 99, 235, 0.8)",
),
secondary_y=False,
)
fig_temp.add_trace(
go.Scatter(
x=foco_row["serie_horarios"],
y=foco_row["serie_prob"],
name="Probabilidade de Chuva (%)",
mode="lines+markers",
line=dict(color="#f59e0b", width=2.5),
marker=dict(size=4),
),
secondary_y=True,
)
fig_temp.update_layout(
height=290,
plot_bgcolor="rgba(0,0,0,0)",
paper_bgcolor="rgba(0,0,0,0)",
margin=dict(l=10, r=10, t=20, b=10),
legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
hovermode="x unified",
)
fig_temp.update_yaxes(title_text="Precipitação (mm)", secondary_y=False, rangemode="tozero", gridcolor="#f1f5f9")
fig_temp.update_yaxes(title_text="Probabilidade (%)", secondary_y=True, range=(0, 100), showgrid=False)
st.plotly_chart(fig_temp, use_container_width=True)

#Tabelas Analíticas e Exportação CSV#

st.write("")
with st.container(border=True):
    col_t1_hdr, col_t1_btn = st.columns((3.5, 1.0))
with col_t1_hdr:
    st.markdown('📋 Matriz de Risco em Tempo Real por Município', unsafe_allow_html=True)
st.markdown('Ordenada por nível de criticidade e maior acumulado de chuva nas últimas 24h', unsafe_allow_html=True)
cols_exibir = [
"municipio",
"regiao",
"chuva_atual",
"acum_24h",
"prev_24h",
"acum_72h",
"risco_deslizamento",
"risco_alagamento",
"areas_risco_alto",
"populacao_exposta",
"sinistros_12m",
"alerta",
]
df_tabela = df[cols_exibir].copy()
df_tabela.columns = [
"Município",
"Região",
"Chuva Atual (mm/h)",
"Acum. 24h (mm)",
"Prev. 24h (mm)",
"Acum. 72h (mm)",
"Risco Deslizamento",
"Risco Alagamento",
"Áreas Risco Alto",
"População Exposta",
"Sinistros (12m)",
"Status",
]
with col_t1_btn:
    csv_bytes = df_tabela.to_csv(index=False, sep=";").encode("utf-8-sig")
st.download_button(
label="⬇ Exportar CSV",
data=csv_bytes,
file_name=f"risco_climatico_rj_{datetime.now().strftime('%Y-%m-%d')}.csv",
mime="text/csv",
use_container_width=True,
)
def colorir_status(val):
    if val == "Crítico":
        return "background-color: #fef2f2; color: #dc2626; font-weight: bold;"
    if val == "Atenção":
        return "background-color: #fffbeb; color: #d97706; font-weight: bold;"
        return "background-color: #f0fdf4; color: #16a34a; font-weight: bold;"
st.dataframe(
df_tabela.style.map(colorir_status, subset=["Status"]).format(
{
"Chuva Atual (mm/h)": "{:.1f}",
"Acum. 24h (mm)": "{:.1f}",
"Prev. 24h (mm)": "{:.1f}",
"Acum. 72h (mm)": "{:.1f}",
"População Exposta": "{:,}",
}
),
use_container_width=True,
hide_index=True,
)
st.write("")
with st.container(border=True):
    st.markdown('🏛️ Consolidado por Região de Governo (RJ)', unsafe_allow_html=True)
st.markdown('Agregação das métricas meteorológicas e de exposição por macrorregião', unsafe_allow_html=True)
if len(df) > 0:
    df_reg = (
df.groupby("regiao", as_index=False)
.agg(
municipios=("municipio", "count"),
media_chuva_24h=("acum_24h", "mean"),
media_prev_24h=("prev_24h", "mean"),
total_areas_risco=("areas_risco_alto", "sum"),
populacao_exposta=("populacao_exposta", "sum"),
total_sinistros=("sinistros_12m", "sum"),
)
.sort_values(by="total_areas_risco", ascending=False)
)
df_reg.columns = [
"Região de Governo",
"Municípios Monitorados",
"Média Chuva 24h (mm)",
"Média Previsão 24h (mm)",
"Total Áreas Risco Alto",
"População Exposta",
"Total Sinistros (12m)",
]
st.dataframe(
df_reg.style.format(
{
"Média Chuva 24h (mm)": "{:.1f}",
"Média Previsão 24h (mm)": "{:.1f}",
"População Exposta": "{:,}",
}
),
use_container_width=True,
hide_index=True,
)