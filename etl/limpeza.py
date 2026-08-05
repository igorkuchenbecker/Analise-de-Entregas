from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_ENTRADA = RAIZ / "dados" / "entregas.csv"
ARQUIVO_SAIDA = RAIZ / "dados" / "entregas_limpo.csv"

STATUS_ENTREGUES = {"Entregue no prazo", "Entregue com atraso"}
STATUS_SEM_ENTREGA = {"Em trânsito", "Cancelado", "Devolvido"}
COLUNAS_DATA = ["data_saida", "data_prevista", "data_entrega"]
COLUNAS_NUMERICAS = ["peso_kg", "volume_m3", "distancia_km", "prazo_dias",
                     "dias_atraso", "custo_frete", "custo_combustivel"]


def carregar_dados(caminho):
    return pd.read_csv(caminho)


def ajustar_tipos(df):
    for coluna in COLUNAS_DATA:
        df[coluna] = pd.to_datetime(df[coluna], errors="coerce", format="%Y-%m-%d")
    for coluna in COLUNAS_NUMERICAS:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
    df["id_entrega"] = df["id_entrega"].astype(str).str.strip()
    return df


def remover_duplicatas(df):
    return df.drop_duplicates(subset=["id_entrega"])


def corrigir_inconsistencias(df):
    sem_entrega_informada = df["data_entrega"].isna()
    df.loc[sem_entrega_informada & df["status"].isin(STATUS_ENTREGUES), "status"] = "Cancelado"
    com_entrega_informada = df["data_entrega"].notna()
    df.loc[com_entrega_informada & df["status"].isin(STATUS_SEM_ENTREGA), "status"] = "Entregue no prazo"
    return df


def validar_negativos(df):
    df = df[df["peso_kg"] > 0]
    df = df[df["distancia_km"] > 0]
    df = df[df["custo_frete"] > 0]
    return df


def tratar_outliers(df):
    limite = df["custo_frete"].quantile(0.99)
    df = df[df["custo_frete"] <= limite]
    return df


DIAS_PT_BR = {0: "Segunda", 1: "Terca", 2: "Quarta", 3: "Quinta",
              4: "Sexta", 5: "Sabado", 6: "Domingo"}


def criar_colunas_derivadas(df):
    df["mes_saida"] = df["data_saida"].dt.to_period("M").astype(str)
    df["dia_semana"] = df["data_saida"].dt.dayofweek.map(DIAS_PT_BR)
    df["custo_total"] = df["custo_frete"] + df["custo_combustivel"]
    df["entregue_no_prazo"] = df["dias_atraso"].le(0).where(
        df["status"].isin(STATUS_ENTREGUES), False)
    return df


def reportar_qualidade(df, metricas):
    print("=" * 52)
    print("RELATÓRIO DE QUALIDADE DOS DADOS")
    print("=" * 52)
    for chave, valor in metricas.items():
        print(f"{chave:<42} {valor}")
    print("=" * 52)
    print(f"Linhas finais: {len(df)}")
    print("Salvo em:", ARQUIVO_SAIDA)


def main():
    bruto = carregar_dados(ARQUIVO_ENTRADA)
    metricas = {
        "Linhas brutas": len(bruto),
        "Duplicatas por id_entrega": int(bruto["id_entrega"].duplicated().sum()),
        "Nulos em data_entrega": int(bruto["data_entrega"].isna().sum()),
        "Nulos em custo_frete": int(bruto["custo_frete"].isna().sum()),
        "Negativos removidos (peso/distância/custo)": 0,
        "Outliers de custo (acima do p99)": 0,
        "Inconsistências status x data corrigidas": 0,
    }

    df = bruto.copy()
    df = ajustar_tipos(df)
    duplicadas = df["id_entrega"].duplicated().sum()
    df = remover_duplicatas(df)

    antes = len(df)
    df = validar_negativos(df)
    metricas["Negativos removidos (peso/distância/custo)"] = antes - len(df)

    antes = len(df)
    df = tratar_outliers(df)
    metricas["Outliers de custo (acima do p99)"] = antes - len(df)

    antes = df["status"].copy()
    df = corrigir_inconsistencias(df)
    metricas["Inconsistências status x data corrigidas"] = int((antes != df["status"]).sum())

    df = criar_colunas_derivadas(df)
    df = df.sort_values("data_saida").reset_index(drop=True)
    df.to_csv(ARQUIVO_SAIDA, index=False)
    reportar_qualidade(df, metricas)


if __name__ == "__main__":
    main()
