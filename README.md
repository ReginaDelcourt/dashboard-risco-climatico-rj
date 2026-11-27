# 🌧️ Monitoramento de Riscos Climáticos e Chuvas — Estado do Rio de Janeiro

![Preview do Dashboard](dashboard3.png)

Dashboard interativo desenvolvido em **Python** e **Streamlit** para monitoramento preventivo de riscos climáticos (alagamentos, deslizamentos e sinistros por chuvas extremas) nos principais municípios do estado do Rio de Janeiro.

O sistema cruza dados meteorológicos em tempo real e previsão de curto prazo (via API pública **Open-Meteo**) com indicadores territoriais de suscetibilidade, população exposta e histórico de ocorrências, além de permitir a ingestão dinâmica de planilhas reais (`.csv`) de órgãos oficiais como **Cemaden** e **SGB/CPRM**.

---

## 🎯 Funcionalidades Principais

* **Integração Meteorológica em Tempo Real:** Consumo em lote da API gratuita [Open-Meteo](https://open-meteo.com) (precipitação atual, acumulado de 24h/72h e previsão horária para as próximas 48h/72h) com cache inteligente de 30 minutos e modo de contingência (*fallback*) offline.
* **Classificação Dinâmica de Alerta:** Regra automatizada que cruza o grau de suscetibilidade local (`Alto`, `Médio`, `Baixo`) com o volume de chuva observado, classificando cada município em **Crítico**, **Atenção** ou **Normal**.
* **Mapa Georreferenciado Interativo:** Visualização espacial do estado do RJ com marcadores proporcionais à população exposta e coloridos conforme o nível de criticidade atual.
* **Análises Gráficas e Temporais (Plotly):**
  * Comparativo de acumulado de chuva (**últimas 72h vs. previsão próximas 72h**) por município.
  * Matriz de dispersão correlacionando **chuva acumulada (24h) × sinistros (12m) × população exposta**.
  * Série temporal horária (48h) de **precipitação (mm) e probabilidade de chuva (%)**.
* **Ingestão de Dados Reais e Exportação: (a desenvolver)**
  * Upload direto pela barra lateral de arquivos `.csv` (compatível com bases do *Atlas Digital de Desastres — Cemaden* e *Cartografia de Suscetibilidade — CPRM*), com download de modelo padrão.
  * Exportação da matriz de risco filtrada em `.csv` (UTF-8).

---

## 🛠️ Stack Tecnológica

* **Linguagem:** Python 3.10+
* **Framework Web:** [Streamlit](https://streamlit.io)
* **Manipulação de Dados:** Pandas
* **Visualização & Mapas:** Plotly Express & Graph Objects
* **Integração de Dados:** Requests (REST API Open-Meteo)

---

## 📂 Estrutura do Projeto

```text
├── app.py              # Aplicação principal, interface, filtros, gráficos e regras de negócio
├── data_rj.py          # Base estruturada dos municípios monitorados do RJ e fallback offline
├── requirements.txt    # Dependências do projeto
└── README.md           # Documentação do repositório
```

---

## 🚀 Como Executar Localmente

1. **Clone o repositório:**
   ```bash
   git clone https://github.com
   cd dashboard-risco-climatico-rj
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Execute o dashboard:**
   ```bash
   streamlit run app.py
   ```

4. Acesse no navegador o endereço local exibido no terminal (geralmente `http://localhost:8501`).

---

## 📊 Fontes de Dados e Referências

* **Meteorologia em Tempo Real:** [Open-Meteo Weather Forecast API](https://open-meteo.com) (dados horários e diários sem necessidade de chave de API).
* **Suscetibilidade Geológica e Hidrológica:** [Cartografia de Suscetibilidade — Serviço Geológico do Brasil (SGB/CPRM)](https://sgb.gov.br).
* **Histórico de Ocorrências e Desastres:** [Atlas Digital de Desastres no Brasil — Cemaden/MCTI](https://cemaden.gov.br).

---

## 📝 Licença

Este projeto foi desenvolvido para fins de análise de dados, portfólio e apoio à inteligência preventiva climática. Sinta-se à vontade para explorar, adaptar e contribuir.
