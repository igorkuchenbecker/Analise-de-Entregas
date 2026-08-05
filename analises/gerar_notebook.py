from pathlib import Path

import nbformat

NB = nbformat.v4
RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "relatorio.ipynb"

MD_IMPORTANTE = (
    "## Como usar este notebook\n\n"
    "1. Com o ambiente ativo (`source .venv/bin/activate`), rode `jupyter lab` na raiz do projeto\n"
    "2. Abra `relatorio.ipynb` e execute **Kernel → Restart Kernel and Run All Cells**\n"
    "3. Para a seção de SQL, o MariaDB precisa estar ativo (`systemctl start mariadb`) e o banco "
    "carregado (`python analises/carregar_sql.py`)"
)

CELULAS = []

CELULAS.append(NB.new_markdown_cell("""# Análise de Entregas — Transportadora Logística

**Objetivo:** analisar o desempenho operacional de uma transportadora que realiza entregas a partir de Vitória/ES para todo o Brasil, respondendo perguntas de negócio com dados.

**O que o projeto demonstra:**
- **ETL:** geração de dados, limpeza e transformação (Python/pandas)
- **Análise:** KPIs logísticos e visualizações (matplotlib/seaborn)
- **SQL:** consultas de negócio em banco relacional (MariaDB)
- **Comunicação:** narrativa com insights e recomendações

**Base:** 8.000 entregas entre jan/2025 e jul/2026, 5 regiões, 34 destinos, 4 tipos de veículo.
"""))

CELULAS.append(NB.new_markdown_cell(MD_IMPORTANTE))

CELULAS.append(NB.new_markdown_cell("## 1. Configuração do ambiente"))

CELULAS.append(NB.new_code_cell("""import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import display

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 140)

caminho_dados = Path.cwd() / 'dados' / 'entregas_limpo.csv'"""))

CELULAS.append(NB.new_markdown_cell("## 2. Carregamento dos dados"))

CELULAS.append(NB.new_code_cell("""df = pd.read_csv(caminho_dados, parse_dates=["data_saida", "data_prevista", "data_entrega"])
print(f"Registros: {len(df):,}".replace(",", "."))
print(f"Colunas: {len(df.columns)}")
print(f"Período: {df['data_saida'].min().date()} a {df['data_saida'].max().date()}")
df.head()"""))

CELULAS.append(NB.new_code_cell("""df.info(show_counts=False)"""))

CELULAS.append(NB.new_markdown_cell("## 3. Visão geral dos dados"))

CELULAS.append(NB.new_code_cell("""display(df["status"].value_counts())
display(df["regiao"].value_counts())
display(df["tipo_veiculo"].value_counts())"""))

CELULAS.append(NB.new_code_cell("""df[["peso_kg", "volume_m3", "distancia_km", "prazo_dias",
      "custo_frete", "custo_combustivel", "custo_total"]].describe().round(2)"""))

CELULAS.append(NB.new_markdown_cell("""## 4. Limpeza e transformação (ETL)

O pipeline de limpeza (`etl/limpeza.py`) executou:
- conversão de tipos (datas e números)
- remoção de duplicatas
- validação de negativos e consistência status × data de entrega
- remoção de outliers de custo (acima do percentil 99)
- criação de colunas derivadas (`custo_total`, `entregue_no_prazo`, `mes_saida`, `dia_semana`)

Resultado: 8.000 registros brutos → **7.920 registros limpos** (80 outliers de custo removidos)."""))

CELULAS.append(NB.new_code_cell("""limpo = pd.read_csv(caminho_dados)
bruto = pd.read_csv(Path.cwd() / "dados" / "entregas.csv")
print(f"Bruto: {len(bruto)}  |  Limpo: {len(limpo)}  |  Removidos: {len(bruto) - len(limpo)}")
print("Nulos por coluna após limpeza:")
print(limpo.isna().sum()[limpo.isna().sum() > 0])"""))

CELULAS.append(NB.new_markdown_cell("""## 5. Principais KPIs

### 5.1 Taxa de entrega no prazo por região"""))

CELULAS.append(NB.new_code_cell("""entregues = df[df["status"].isin(["Entregue no prazo", "Entregue com atraso"])]
taxa = entregues.groupby("regiao")["entregue_no_prazo"].mean().sort_values()
ax = taxa.plot(kind="barh", color=["#dc2626", "#ef4444", "#f59e0b", "#84cc16", "#16a34a"],
               figsize=(7, 3.8))
ax.set_xlim(0, 1)
ax.set_xlabel("Taxa no prazo")
ax.set_title("Entrega no prazo por região")
for i, v in enumerate(taxa.values):
    ax.text(v + 0.01, i, f"{v * 100:.1f}%", va="center")
ax.axvline(taxa.mean(), color="#4b5563", linestyle="--", linewidth=1)
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("### 5.2 Composição do status das entregas"""))

CELULAS.append(NB.new_code_cell("""df["status"].value_counts().plot(
    kind="pie", autopct="%1.1f%%", figsize=(5.5, 4.5), title="Status das entregas")
plt.ylabel("")
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("### 5.3 Sazonalidade do volume de entregas"""))

CELULAS.append(NB.new_code_cell("""por_mes = df["mes_saida"].value_counts().sort_index()
ax = por_mes.plot(figsize=(9, 3.5), color="#2563eb", marker="o", markersize=3)
ax.fill_between(range(len(por_mes)), por_mes.values, color="#2563eb", alpha=0.12)
ax.set_ylabel("Entregas")
ax.set_title("Entregas por mês")
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("### 5.4 Eficiência de custo por tipo de veículo"""))

CELULAS.append(NB.new_code_cell("""custo_km = (df["custo_total"] / df["distancia_km"]).groupby(df["tipo_veiculo"]).mean()
ax = custo_km.sort_values().plot(kind="barh", color="#2563eb", figsize=(7, 3.4))
ax.set_xlabel("R$ por km")
ax.set_title("Custo médio por km rodado")
for i, v in enumerate(custo_km.sort_values().values):
    ax.text(v + 0.05, i, f"R$ {v:.2f}", va="center")
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("### 5.5 Severidade do atraso por região"""))

CELULAS.append(NB.new_code_cell("""atrasadas = df[df["status"] == "Entregue com atraso"]
ordem = ["Sudeste", "Sul", "Centro-Oeste", "Nordeste", "Norte"]
sns.boxplot(data=atrasadas, x="regiao", y="dias_atraso", order=ordem,
            hue="regiao", legend=False, palette="Reds_r")
plt.title("Dias de atraso das entregas, por região")
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("### 5.6 Piores destinos em pontualidade"""))

CELULAS.append(NB.new_code_cell("""piores = entregues.groupby("destino")["entregue_no_prazo"].mean().sort_values().head(8) * 100
ax = piores.plot(kind="barh", color="#dc2626", alpha=0.85, figsize=(7.5, 4))
ax.set_xlim(0, 100)
ax.set_xlabel("Taxa no prazo (%)")
ax.set_title("Piores destinos em pontualidade")
for i, v in enumerate(piores.values):
    ax.text(v + 1, i, f"{v:.1f}%", va="center")
plt.show()"""))

CELULAS.append(NB.new_markdown_cell("""## 6. Consultas SQL (MariaDB)

As consultas abaixo são executadas direto no banco relacional. O dataset foi carregado na tabela `entregas` do banco `analise_entregas` (`analises/carregar_sql.py`)."""))

CELULAS.append(NB.new_code_cell("""from sqlalchemy import create_engine

engine = create_engine("mysql+pymysql://root:0310@localhost:3306/analise_entregas")"""))

CELULAS.append(NB.new_code_cell("""pd.read_sql_query(\"\"\"
SELECT regiao,
       COUNT(*) AS entregas,
       ROUND(SUM(entregue_no_prazo) / COUNT(*) * 100, 1) AS taxa_on_time_pct
FROM entregas
WHERE status IN ('Entregue no prazo', 'Entregue com atraso')
GROUP BY regiao
ORDER BY taxa_on_time_pct
\"\"\", engine)"""))

CELULAS.append(NB.new_code_cell("""pd.read_sql_query(\"\"\"
SELECT destino, COUNT(*) AS entregas,
       ROUND(SUM(entregue_no_prazo) / COUNT(*) * 100, 1) AS taxa_on_time_pct
FROM entregas
WHERE status IN ('Entregue no prazo', 'Entregue com atraso')
GROUP BY destino
HAVING COUNT(*) >= 30
ORDER BY taxa_on_time_pct
LIMIT 5
\"\"\", engine)"""))

CELULAS.append(NB.new_code_cell("""pd.read_sql_query(\"\"\"
SELECT COUNT(*) AS em_transito,
       SUM(data_prevista < CURDATE()) AS previsao_vencida
FROM entregas
WHERE status = 'Em trânsito'
\"\"\", engine)"""))

CELULAS.append(NB.new_code_cell("""pd.read_sql_query(\"\"\"
SELECT motorista, COUNT(*) AS atrasos, ROUND(AVG(dias_atraso), 1) AS atraso_medio
FROM entregas
WHERE status = 'Entregue com atraso'
GROUP BY motorista
ORDER BY atrasos DESC
LIMIT 5
\"\"\", engine)"""))

CELULAS.append(NB.new_markdown_cell("""## 7. Conclusões e recomendações

### Principais achados
1. **On-time geral de 85,8%** — bom patamar, mas com forte variação regional: **Sudeste 90,5%** contra **Norte 74,9%**.
2. **O Norte concentra o problema operacional**: maior taxa de atraso (25%) e a pior severidade (8,3 dias em média), puxado por Manaus, Belém e Porto Velho.
3. **Custo por km cresce com o porte do veículo** (Van R$ 3,67/km → Carreta R$ 12,82/km), esperado pelo maior consumo e pedágio — porém a Carreta entrega muito mais carga, então o custo por kg deve ser avaliado na decisão de alocação de frota.
4. **Sazonalidade clara**: pico em julho/2026 e meses de maio; fevereiro é o mês de menor movimento.
5. **381 entregas em trânsito já têm previsão vencida** — risco imediato de atrasos e clientes insatisfeitos; merece prioridade de acompanhamento.

### Recomendações
- **Rotas Norte:** revisar planejamento de prazo e pontos de transbordo (ex.: Manaus exige cabotagem).
- **Monitoramento:** criar alerta diário para entregas em trânsito com previsão vencida.
- **Frota:** reavaliar composição por custo por kg transportado, não apenas por km.
- **Capacidade de pico:** reforçar operação nos meses de maior demanda (maio e julho)."""))

with open(DESTINO, "w", encoding="utf-8") as f:    nbformat.write(nbformat.v4.new_notebook(cells=CELULAS, metadata={
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14"},
    }), f)

print(f"Notebook criado: {DESTINO}")
