# Análise de Entregas

Pipeline de análise de dados logísticos sobre 8.000 entregas sintéticas de uma
transportadora com hub em Vitória/ES (jan/2025–jul/2026, 34 destinos, 5 regiões), mais
um dashboard interativo para explorar o resultado.

Python · pandas · matplotlib/seaborn · MariaDB + SQLAlchemy · Jupyter · Streamlit

## Finalidade

Transformar dados brutos de entregas em respostas de negócio: limpar e padronizar a
base, calcular KPIs de desempenho (on-time, atraso médio, custo por km), responder
perguntas em SQL e disponibilizar tudo num dashboard navegável — inclusive com a
possibilidade de subir a própria planilha e rodar as mesmas análises.

## Como funciona

| Etapa | Arquivo |
|---|---|
| Geração de dados (seed fixa) | `dados/gerar_dados.py` |
| Limpeza e transformação | `etl/limpeza.py` |
| KPIs e gráficos PNG | `analises/kpis.py` |
| Carga no MariaDB | `analises/carregar_sql.py` |
| 10 perguntas de negócio em SQL | `analises/perguntas_sql.sql` + `rodar_queries.py` |
| Relatório final | `relatorio.ipynb` |

**Dashboard (`app.py`):**

- Filtros por região, veículo, status e período; cards de KPI; gráficos Plotly
- Upload de planilha `.xlsx` com normalização de colunas, datas e valores pt-BR
- Aba de edição de dados com re-derivação de colunas e export CSV
- Dark mode

## Resultados na base padrão

- On-time geral de **85,8%** — Sudeste 90,5%, Norte 74,9% (região crítica)
- Atraso médio de 4,2 dias; no Norte, 8,3 dias
- Custo por km: Van R$ 3,67 → Carreta R$ 12,82
- 381 entregas em trânsito com previsão vencida

## Como rodar

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/streamlit run app.py        # dashboard em :8501

# pipeline completo (gera dados, ETL, gráficos, SQL e alimenta o notebook)
.venv/bin/python dados/gerar_dados.py
.venv/bin/python etl/limpeza.py
.venv/bin/python analises/kpis.py
.venv/bin/python analises/carregar_sql.py
.venv/bin/python analises/rodar_queries.py
.venv/bin/jupyter lab                 # relatorio.ipynb
```

A seção de SQL do notebook exige MariaDB ativo e a carga do passo anterior.

Deploy no Streamlit Cloud usa `requirements-cloud.txt` (dependências mínimas).

Dados sintéticos com seed fixa — resultados reprodutíveis. Conexão MariaDB via root
local (ambiente de desenvolvimento).