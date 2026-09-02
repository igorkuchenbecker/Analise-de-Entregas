# Rota Dados — Análise de Entregas

Aplicação web full stack que transforma uma planilha Excel em um dashboard interativo. O backend interpreta a estrutura da base, preserva as colunas originais, calcula indicadores e devolve gráficos adequados aos dados; o frontend permite filtrar, investigar e exportar o recorte analisado.

![React](https://img.shields.io/badge/React-TypeScript-2058D2) ![FastAPI](https://img.shields.io/badge/FastAPI-Python-0F9D8A) ![Excel](https://img.shields.io/badge/Excel-.xlsx%20%7C%20.xls-217346)

## O que mudou

O projeto original, desenvolvido com Jupyter e Streamlit, foi reestruturado como uma aplicação desacoplada:

- **Frontend:** React, TypeScript, Vite e Recharts
- **Backend:** FastAPI, pandas e Pydantic
- **Entrada:** upload de `.xlsx` ou `.xls`, com até 25 MB e 100 mil linhas
- **Processamento:** somente em memória; o arquivo enviado não é salvo em disco
- **Saída:** KPIs, gráficos, insights, filtros, tabela paginada e exportação CSV

O notebook, os scripts de ETL/SQL e os dados sintéticos foram mantidos como material analítico histórico. Eles não são necessários para executar a aplicação web.

## Como a análise funciona

1. A primeira aba não vazia é carregada.
2. Cabeçalhos e conteúdo são avaliados para reconhecer datas, medidas, categorias e campos logísticos.
3. Todas as colunas são preservadas, inclusive as que não foram reconhecidas.
4. Quando a estrutura representa entregas, o backend ativa análises especializadas: pontualidade, status, atraso, custo por km, regiões e veículos.
5. Para outras planilhas, o modo genérico cria automaticamente evolução temporal, categorias, distribuições e relações numéricas.
6. Filtros são aplicados no backend para que KPIs, gráficos, insights, tabela e exportação usem exatamente o mesmo recorte.

Valores ausentes permanecem ausentes. Status desconhecidos são preservados, sem serem convertidos silenciosamente em cancelamentos.

## Executar localmente

Pré-requisitos: Python 3.11+ e Node.js 22.13+.

```bash
make install
```

Em dois terminais:

```bash
make dev-api   # http://localhost:8000/docs
make dev-web   # http://localhost:5173
```

O Vite encaminha `/api` para o FastAPI durante o desenvolvimento.

### Build integrado

```bash
make run
```

Esse comando compila o React e inicia uma única aplicação em `http://localhost:8000`.

### Docker

```bash
docker build -t rota-dados .
docker run --rm -p 8000:8000 rota-dados
```

## Testes

```bash
make test
```

Os testes cobrem a API, o carregamento da base demonstrativa, filtros, rejeição de arquivos inválidos, preservação de colunas genéricas e manutenção de status desconhecidos.

## Estrutura

```text
backend/
  app/
    analytics.py   # leitura, inferência, métricas, gráficos e filtros
    main.py        # API e entrega do frontend compilado
    models.py      # contrato tipado das respostas
    store.py       # armazenamento temporário em memória
frontend/
  src/
    components/    # upload, filtros, gráficos, tabela e dashboard
    api.ts         # cliente HTTP
    types.ts       # tipos compartilhados no frontend
etl/
  inferencia.py    # heurísticas logísticas reaproveitadas
dados/
  base_entregas.xlsx
tests/
```

## API

| Método | Rota | Finalidade |
|---|---|---|
| `GET` | `/api/health` | Healthcheck |
| `POST` | `/api/datasets` | Envia e interpreta uma planilha |
| `POST` | `/api/datasets/sample` | Carrega a base demonstrativa |
| `POST` | `/api/datasets/{id}/analysis` | Recalcula o painel com filtros |
| `POST` | `/api/datasets/{id}/export` | Exporta o recorte em CSV |

Cada conjunto de dados recebe um identificador aleatório e permanece em memória por até uma hora. O processo mantém no máximo 12 análises simultâneas.

## Pipeline histórico opcional

Para executar o notebook, geração de gráficos estáticos e integração MariaDB do projeto original:

```bash
.venv/bin/pip install -r requirements-analytics.txt
.venv/bin/jupyter lab
```

A aplicação React/FastAPI não depende de Jupyter, MariaDB ou Streamlit.

## Licença

MIT. Consulte [LICENSE](LICENSE).
