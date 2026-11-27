import math
from datetime import datetime, timedelta

MUNICIPIOS_RJ = [
    {
        "municipio": "Rio de Janeiro",
        "regiao": "Metropolitana",
        "lat": -22.9068,
        "lon": -43.1729,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 142,
        "populacao_exposta": 485000,
        "sinistros_12m": 118,
        "sim_24h": 28.4,
        "sim_prev_24h": 19.0,
        "sim_72h": 64.2,
        "sim_prev_72h": 45.5,
    },
    {
        "municipio": "Petrópolis",
        "regiao": "Serrana",
        "lat": -22.5112,
        "lon": -43.1779,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 96,
        "populacao_exposta": 112000,
        "sinistros_12m": 84,
        "sim_24h": 46.8,
        "sim_prev_24h": 32.5,
        "sim_72h": 98.0,
        "sim_prev_72h": 71.0,
    },
    {
        "municipio": "Teresópolis",
        "regiao": "Serrana",
        "lat": -22.4123,
        "lon": -42.9664,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 68,
        "populacao_exposta": 64000,
        "sinistros_12m": 52,
        "sim_24h": 34.2,
        "sim_prev_24h": 24.0,
        "sim_72h": 78.5,
        "sim_prev_72h": 58.0,
    },
    {
        "municipio": "Nova Friburgo",
        "regiao": "Serrana",
        "lat": -22.2819,
        "lon": -42.5311,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 74,
        "populacao_exposta": 59000,
        "sinistros_12m": 49,
        "sim_24h": 22.0,
        "sim_prev_24h": 18.5,
        "sim_72h": 55.0,
        "sim_prev_72h": 44.0,
    },
    {
        "municipio": "Angra dos Reis",
        "regiao": "Costa Verde",
        "lat": -23.0067,
        "lon": -44.3181,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 81,
        "populacao_exposta": 73000,
        "sinistros_12m": 61,
        "sim_24h": 41.5,
        "sim_prev_24h": 29.0,
        "sim_72h": 89.4,
        "sim_prev_72h": 66.2,
    },
    {
        "municipio": "Duque de Caxias",
        "regiao": "Metropolitana",
        "lat": -22.7858,
        "lon": -43.3116,
        "risco_deslizamento": "Médio",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 63,
        "populacao_exposta": 215000,
        "sinistros_12m": 76,
        "sim_24h": 19.6,
        "sim_prev_24h": 14.2,
        "sim_72h": 48.0,
        "sim_prev_72h": 36.0,
    },
    {
        "municipio": "Nova Iguaçu",
        "regiao": "Metropolitana",
        "lat": -22.7556,
        "lon": -43.4603,
        "risco_deslizamento": "Médio",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 58,
        "populacao_exposta": 190000,
        "sinistros_12m": 69,
        "sim_24h": 17.8,
        "sim_prev_24h": 12.0,
        "sim_72h": 43.5,
        "sim_prev_72h": 31.0,
    },
    {
        "municipio": "Niterói",
        "regiao": "Metropolitana",
        "lat": -22.8832,
        "lon": -43.1034,
        "risco_deslizamento": "Alto",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 54,
        "populacao_exposta": 88000,
        "sinistros_12m": 43,
        "sim_24h": 24.1,
        "sim_prev_24h": 16.4,
        "sim_72h": 52.0,
        "sim_prev_72h": 39.5,
    },
    {
        "municipio": "São Gonçalo",
        "regiao": "Metropolitana",
        "lat": -22.8268,
        "lon": -43.0634,
        "risco_deslizamento": "Médio",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 61,
        "populacao_exposta": 175000,
        "sinistros_12m": 64,
        "sim_24h": 18.5,
        "sim_prev_24h": 13.8,
        "sim_72h": 45.2,
        "sim_prev_72h": 34.0,
    },
    {
        "municipio": "Macaé",
        "regiao": "Norte Fluminense",
        "lat": -22.3768,
        "lon": -41.7848,
        "risco_deslizamento": "Baixo",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 29,
        "populacao_exposta": 52000,
        "sinistros_12m": 27,
        "sim_24h": 9.4,
        "sim_prev_24h": 8.0,
        "sim_72h": 26.0,
        "sim_prev_72h": 22.5,
    },
    {
        "municipio": "Campos dos Goytacazes",
        "regiao": "Norte Fluminense",
        "lat": -21.7622,
        "lon": -41.3181,
        "risco_deslizamento": "Baixo",
        "risco_alagamento": "Alto",
        "areas_risco_alto": 37,
        "populacao_exposta": 94000,
        "sinistros_12m": 38,
        "sim_24h": 11.2,
        "sim_prev_24h": 9.5,
        "sim_72h": 29.8,
        "sim_prev_72h": 25.0,
    },
    {
        "municipio": "Volta Redonda",
        "regiao": "Médio Paraíba",
        "lat": -22.5202,
        "lon": -44.0996,
        "risco_deslizamento": "Médio",
        "risco_alagamento": "Médio",
        "areas_risco_alto": 31,
        "populacao_exposta": 46000,
        "sinistros_12m": 24,
        "sim_24h": 12.6,
        "sim_prev_24h": 10.2,
        "sim_72h": 33.0,
        "sim_prev_72h": 27.4,
    },
]


def calcular_nivel_alerta(risco_desl: str, risco_alag: str, chuva_atual: float, acum_24h: float) -> str:
    tem_risco_alto = risco_desl == "Alto" or risco_alag == "Alto"
    tem_risco_medio = risco_desl == "Médio" or risco_alag == "Médio"

    if tem_risco_alto and (acum_24h >= 40.0 or chuva_atual >= 10.0):
        return "Crítico"
    if (tem_risco_alto and acum_24h >= 15.0) or (tem_risco_medio and acum_24h >= 30.0):
        return "Atenção"
    return "Normal"


def gerar_fallback_municipio(m: dict) -> dict:
    agora = datetime.now().replace(minute=0, second=0, microsecond=0)
    horarios = []
    precip = []
    prob = []

    for offset in range(-24, 24):
        dt = agora + timedelta(hours=offset)
        horarios.append(dt.strftime("%d/%m %H:%M"))
        idx = offset + 24
        val_p = round((math.sin(idx / 3.0) + 1.0) * (m["sim_24h"] / 24.0), 1)
        val_prob = min(95, max(10, int(30 + math.sin(idx / 4.0) * 35 + (m["sim_24h"] / 2.0))))
        precip.append(val_p)
        prob.append(val_prob)

    chuva_atual = round(m["sim_24h"] / 12.0, 1)
    alerta = calcular_nivel_alerta(m["risco_deslizamento"], m["risco_alagamento"], chuva_atual, m["sim_24h"])

    return {
        "municipio": m["municipio"],
        "regiao": m["regiao"],
        "lat": m["lat"],
        "lon": m["lon"],
        "risco_deslizamento": m["risco_deslizamento"],
        "risco_alagamento": m["risco_alagamento"],
        "areas_risco_alto": m["areas_risco_alto"],
        "populacao_exposta": m["populacao_exposta"],
        "sinistros_12m": m["sinistros_12m"],
        "chuva_atual": chuva_atual,
        "acum_24h": m["sim_24h"],
        "prev_24h": m["sim_prev_24h"],
        "acum_72h": m["sim_72h"],
        "prev_72h": m["sim_prev_72h"],
        "alerta": alerta,
        "serie_horarios": horarios,
        "serie_precip": precip,
        "serie_prob": prob,
    }
