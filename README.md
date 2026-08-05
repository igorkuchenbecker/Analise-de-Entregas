# Análise de Entregas — Transportadora Logística

Projeto de **análise de dados logísticos** que demonstra o fluxo completo de trabalho de um
assistente de dados: gerar dados, limpar, analisar com KPIs, consultar em SQL e comunicar
resultados.

Base: **8.000 entregas** de uma transportadora com hub em Vitória/ES, entre jan/2025 e jul/2026,
para 34 destinos em 5 regiões do Brasil.

## O que o projeto demonstra

| Etapa | Ferramenta | Arquivos |
|-------|-----------|----------|
| Geração de dados | Python (`numpy`/`random`) | `dados/gerar_dados.py` |
| Limpeza (ETL) | Python (`pandas`) | `etl/limpeza.py` |
| Análise e gráficos | `pandas`/`matplotlib`/`seaborn` | `analises/kpis.py` |
| Banco de dados | MariaDB + SQL | `analises/carregar_sql.py`, `analises/rodar_queries.py` |
| Relatório final | Jupyter Notebook | `relatorio.ipynb` |

## Principais achados

- **Taxa on-time geral: 85,8%**, com Sudeste em 90,5% e Norte em 74,9%
- **Norte é a região crítica**: maior taxa de atraso (25%) e atraso médio de 8,3 dias
- Custo médio por km varia de **R$ 3,67 (Van)** a **R$ 12,82 (Carreta)**
- **381 entregas em trânsito já com previsão vencida** — risco de atrasos
- Sazonalidade: pico em maio e julho; fevereiro é o mês de menor movimento

## Rodar no navegador (sem instalar nada)

### Opção A — Streamlit Cloud (URL pública, ideal para apresentar)

1. Acesse https://streamlit.io/cloud → **Get Started** → entre com sua conta **GitHub**.
2. **Create app** → **Deploy an existing app**.
3. Preencha:
   - Repository: `igorkuchenbecker/Analise-de-Entregas`
   - Branch: `main`
   - Main file path: `app.py`
4. Em **Advanced settings**, no campo de dependências, selecione `requirements-cloud.txt`
   (arquivo enxuto, para o build ser rápido no free tier).
5. **Deploy**. Em ~1 min você ganha uma URL `https://<nome>.streamlit.app` para
   apresentar — os colegas só precisam do link, sem instalar nada.

### Opção B — GitHub Codespaces (ambiente no navegador)

1. Acesse https://github.com/igorkuchenbecker/Analise-de-Entregas → **"<> Code"** → **Codespaces** → **Create codespace on main**.
2. No terminal:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py --server.address 0.0.0.0 --server.port 8501
   ```
3. A porta 8501 é encaminhada automaticamente — clique em abrir no navegador.

## Como executar (localmente)

### 1. Ambiente

```bash
cd /home/igor/analise-entregas
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 2. Pipeline completo

```bash
# 1. Gera os dados sintéticos
.venv/bin/python dados/gerar_dados.py

# 2. Limpa e transforma os dados
.venv/bin/python etl/limpeza.py

# 3. Calcula KPIs e gera os gráficos (graficos/*.png)
.venv/bin/python analises/kpis.py

# 4. Carrega os dados no MariaDB (banco analise_entregas)
.venv/bin/python analises/carregar_sql.py

# 5. Roda as 10 perguntas SQL
.venv/bin/python analises/rodar_queries.py
```

### 3. Relatório

```bash
.venv/bin/jupyter lab
```

Abra `relatorio.ipynb` e execute **Kernel → Restart Kernel and Run All Cells**.

> Para a seção de SQL do notebook, o MariaDB precisa estar ativo (`systemctl start mariadb`)
> e o banco carregado (passo 4 acima).

## Estrutura

```
analise-entregas/
├── dados/
│   ├── gerar_dados.py        # gerador de dados sintéticos
│   ├── entregas.csv          # dados brutos
│   └── entregas_limpo.csv    # dados após o ETL
├── etl/
│   └── limpeza.py            # pipeline de limpeza e transformação
├── analises/
│   ├── kpis.py               # KPIs e gráficos
│   ├── carregar_sql.py       # carga no MariaDB
│   ├── perguntas_sql.sql     # 10 perguntas de negócio em SQL
│   ├── rodar_queries.py      # executa as queries e mostra resultados
│   └── gerar_notebook.py     # reconstrói o relatorio.ipynb
├── graficos/                 # gráficos gerados (PNG)
├── relatorio.ipynb           # relatório final apresentável
└── requirements.txt
```

## Notas

- Dados sintéticos gerados com seed fixa (reprodutível), inspirados em operação real de
  transportadora: prazos por região, custo por distância/peso/veículo e atrasos mais
  frequentes em rotas longas (Norte/Nordeste).
- Conexão MariaDB usa root local com senha `0310` (ambiente de desenvolvimento).
