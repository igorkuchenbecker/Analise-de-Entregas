from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = RAIZ / "dados" / "entregas_limpo.csv"
PASTA_GRAFICOS = RAIZ / "graficos"

CINZA = "#4b5563"
AZUL = "#2563eb"
VERDE = "#16a34a"
VERMELHO = "#dc2626"
AMARELO = "#ca8a04"

ORDEM_REGIOES = ["Sudeste", "Sul", "Centro-Oeste", "Nordeste", "Norte"]
PALETA = ["#2563eb", "#16a34a", "#f59e0b", "#ef4444", "#8b5cf6"]


def carregar_dados():
    return pd.read_csv(ARQUIVO_DADOS, parse_dates=["data_saida", "data_prevista", "data_entrega"])


def aplicar_estilo():
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "axes.grid": True,
        "grid.color": "#e5e7eb",
        "grid.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.family": "sans-serif",
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
    })


def salvar(fig, nome):
    PASTA_GRAFICOS.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / nome, bbox_inches="tight")
    plt.close(fig)
    print(f"grafico salvo: {nome}")


def kpi_on_time_por_regiao(df):
    entregues = df[df["status"].isin(["Entregue no prazo", "Entregue com atraso"])]
    taxa = entregues.groupby("regiao")["entregue_no_prazo"].mean().reindex(ORDEM_REGIOES) * 100
    cores = [VERDE if v >= 80 else AMARELO if v >= 65 else VERMELHO for v in taxa]
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(taxa.index, taxa.values, color=cores, width=0.6)
    ax.axhline(taxa.mean(), color=CINZA, linestyle="--", linewidth=1)
    ax.text(len(taxa) - 0.4, taxa.mean() + 1.2, f"Média: {taxa.mean():.1f}%",
            color=CINZA, fontsize=9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Taxa de entrega no prazo (%)")
    ax.set_title("Taxa de entrega no prazo por região")
    for i, v in enumerate(taxa.values):
        ax.text(i, v + 1.5, f"{v:.1f}%", ha="center", fontsize=9)
    salvar(fig, "01_on_time_por_regiao.png")


def kpi_status_geral(df):
    ordem = ["Entregue no prazo", "Entregue com atraso", "Em trânsito",
             "Cancelado", "Devolvido"]
    contagem = df["status"].value_counts().reindex(ordem)
    cores = [VERDE, VERMELHO, AZUL, CINZA, "#d97706"]
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    wedges, textos, autotextos = ax.pie(
        contagem.values, labels=contagem.index, autopct="%1.1f%%",
        colors=cores, startangle=90, textprops={"fontsize": 9},
        wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    for autotexto in autotextos:
        autotexto.set_color("white")
        autotexto.set_fontsize(9)
    ax.set_title("Composição do status das entregas")
    salvar(fig, "02_status_geral.png")


def kpi_entregas_por_mes(df):
    por_mes = df["mes_saida"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(por_mes.index, por_mes.values, color=AZUL, linewidth=1.8,
            marker="o", markersize=3)
    ax.fill_between(range(len(por_mes)), por_mes.values, color=AZUL, alpha=0.12)
    ax.set_ylabel("Entregas")
    ax.set_title("Volume de entregas por mês")
    ax.set_xticks(range(0, len(por_mes), 2))
    ax.set_xticklabels(por_mes.index[::2], rotation=45, ha="right")
    salvar(fig, "03_entregas_por_mes.png")


def kpi_entregas_por_dia_semana(df):
    ordem_dias = ["Segunda", "Terca", "Quarta", "Quinta", "Sexta", "Sabado", "Domingo"]
    contagem = df["dia_semana"].value_counts().reindex(ordem_dias)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(contagem.index, contagem.values, color=AZUL, width=0.6)
    ax.set_ylabel("Entregas")
    ax.set_title("Entregas por dia da semana")
    salvar(fig, "04_entregas_por_dia_semana.png")


def kpi_custo_por_km_por_veiculo(df):
    custo_por_km = (df["custo_total"] / df["distancia_km"]).groupby(df["tipo_veiculo"]).mean()
    custo_por_km = custo_por_km.reindex(["Van", "Caminhão Leve", "Caminhão Pesado", "Carreta"])
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.bar(custo_por_km.index, custo_por_km.values, color=AZUL, width=0.55)
    ax.set_ylabel("Custo médio por km (R$)")
    ax.set_title("Custo médio por km rodado, por tipo de veículo")
    for i, v in enumerate(custo_por_km.values):
        ax.text(i, v + 0.15, f"R$ {v:.2f}", ha="center", fontsize=9)
    salvar(fig, "05_custo_km_por_veiculo.png")


def kpi_atraso_por_regiao(df):
    atrasadas = df[df["status"] == "Entregue com atraso"]
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    sns.boxplot(data=atrasadas, x="regiao", y="dias_atraso", order=ORDEM_REGIOES,
                hue="regiao", palette=PALETA, ax=ax, fliersize=2, legend=False)
    ax.set_xlabel("Região")
    ax.set_ylabel("Dias de atraso")
    ax.set_title("Dias de atraso das entregas, por região")
    salvar(fig, "06_atraso_por_regiao.png")


def kpi_top_destinos_atraso(df):
    entregues = df[df["status"].isin(["Entregue no prazo", "Entregue com atraso"])]
    taxa = entregues.groupby("destino")["entregue_no_prazo"].mean().sort_values()
    top = taxa.head(8) * 100
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ax.barh(top.index[::-1], top.values[::-1], color=VERMELHO, alpha=0.85)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Taxa de entrega no prazo (%)")
    ax.set_title("Piores destinos em pontualidade")
    for i, v in enumerate(top.values[::-1]):
        ax.text(v + 1, i, f"{v:.1f}%", va="center", fontsize=9)
    salvar(fig, "07_top_destinos_atraso.png")


def kpi_peso_vs_custo(df):
    fig, ax = plt.subplots(figsize=(7, 4.4))
    sns.scatterplot(data=df.sample(1500, random_state=42), x="peso_kg",
                    y="custo_frete", hue="tipo_veiculo", ax=ax, s=16, alpha=0.7)
    ax.set_xlabel("Peso (kg)")
    ax.set_ylabel("Custo do frete (R$)")
    ax.set_title("Relação entre peso e custo do frete")
    ax.legend(title="Veículo", fontsize=8, title_fontsize=9)
    salvar(fig, "08_peso_vs_custo.png")


def kpi_correlacoes(df):
    numericas = df[["peso_kg", "distancia_km", "prazo_dias", "dias_atraso",
                    "custo_frete", "custo_combustivel"]].corr()
    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    sns.heatmap(numericas, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
                annot_kws={"fontsize": 8}, cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title("Correlação entre variáveis")
    salvar(fig, "09_correlacoes.png")


def imprimir_kpis(df):
    entregues = df[df["status"].isin(["Entregue no prazo", "Entregue com atraso"])]
    print("=" * 52)
    print("PRINCIPAIS INDICADORES")
    print("=" * 52)
    print(f"Total de entregas: {len(df):,}".replace(",", "."))
    print(f"Taxa on-time geral: {entregues['entregue_no_prazo'].mean() * 100:.1f}%")
    print(f"Atraso médio (entregas com atraso): {entregues.loc[entregues['dias_atraso'] > 0, 'dias_atraso'].mean():.1f} dias")
    print(f"Custo total (frete + combustível): R$ {df['custo_total'].sum():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Custo médio por entrega: R$ {df['custo_total'].mean():,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    print(f"Custo médio por km: R$ {(df['custo_total'] / df['distancia_km']).mean():.2f}")
    print()
    taxa_regiao = entregues.groupby("regiao")["entregue_no_prazo"].mean() * 100
    print("On-time por região:")
    for regiao, taxa in taxa_regiao.reindex(ORDEM_REGIOES).items():
        print(f"  {regiao:<16} {taxa:.1f}%")
    print()
    print("Sazonalidade (mês com mais e menos entregas):")
    por_mes = df["mes_saida"].value_counts()
    print(f"  Pico: {por_mes.idxmax()} ({por_mes.max()} entregas)")
    print(f"  Baixa: {por_mes.idxmin()} ({por_mes.min()} entregas)")


def main():
    aplicar_estilo()
    df = carregar_dados()
    kpi_on_time_por_regiao(df)
    kpi_status_geral(df)
    kpi_entregas_por_mes(df)
    kpi_entregas_por_dia_semana(df)
    kpi_custo_por_km_por_veiculo(df)
    kpi_atraso_por_regiao(df)
    kpi_top_destinos_atraso(df)
    kpi_peso_vs_custo(df)
    kpi_correlacoes(df)
    imprimir_kpis(df)


if __name__ == "__main__":
    main()
