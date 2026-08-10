from pathlib import Path

import numpy as np
import pandas as pd

from etl.inferencia import inferir_colunas, parsear_data

COLUNAS_CANONICAS = [
    "id_entrega", "origem", "origem_uf", "destino", "uf_destino", "regiao",
    "tipo_veiculo", "peso_kg", "volume_m3", "distancia_km", "data_saida",
    "prazo_dias", "data_prevista", "data_entrega", "status", "dias_atraso",
    "custo_frete", "custo_combustivel", "custo_total", "mes_saida",
    "dia_semana", "entregue_no_prazo", "motorista",
]

NORMALIZAR_STATUS = {
    "entregue no prazo": "Entregue no prazo",
    "entregue": "Entregue no prazo",
    "no prazo": "Entregue no prazo",
    "entregue dentro do prazo": "Entregue no prazo",
    "entregue com atraso": "Entregue com atraso",
    "com atraso": "Entregue com atraso",
    "atrasado": "Entregue com atraso",
    "atrasada": "Entregue com atraso",
    "em transito": "Em trânsito",
    "em trânsito": "Em trânsito",
    "transito": "Em trânsito",
    "enviado": "Em trânsito",
    "cancelado": "Cancelado",
    "cancelada": "Cancelado",
    "devolvido": "Devolvido",
    "devolvida": "Devolvido",
    "devolucao": "Devolvido",
    "devolução": "Devolvido",
}

UF_POR_REGIAO = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte", "RO": "Norte",
    "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

DIAS_PT_BR = {0: "Segunda", 1: "Terca", 2: "Quarta", 3: "Quinta",
              4: "Sexta", 5: "Sabado", 6: "Domingo"}

COLUNAS_DATA = ["data_saida", "data_prevista", "data_entrega"]
COLUNAS_NUMERICAS = ["peso_kg", "volume_m3", "distancia_km", "prazo_dias",
                     "dias_atraso", "custo_frete", "custo_combustivel", "custo_total"]
COLUNAS_ESSENCIAIS = ["data_saida"]


def renomear_colunas(df):
    mapeamento, detalhes = inferir_colunas(df)
    nao_reconhecidas = [coluna for coluna in df.columns if coluna not in mapeamento]
    df = df.rename(columns=mapeamento)
    for nome in df.columns[df.columns.duplicated()].unique():
        mascara = df.columns == nome
        ocorrencias = df.loc[:, mascara]
        melhor = ocorrencias.notna().sum().values.argmax()
        df = df.loc[:, ~mascara]
        df[nome] = ocorrencias.iloc[:, melhor].values
    return df, nao_reconhecidas, detalhes


def _limpar_pt_br(serie):
    def limpar(valor):
        if isinstance(valor, str):
            valor = valor.strip()
            if valor in ("", "nan", "None"):
                return np.nan
            try:
                if "," in valor:
                    return float(valor.replace(".", "").replace(",", "."))
                partes = valor.split(".")
                if len(partes) == 2 and len(partes[1]) in (1, 2):
                    return float(valor)
                return float(valor.replace(".", ""))
            except ValueError:
                return np.nan
        return valor
    return serie.map(limpar)


def converter_tipos(df):
    for coluna in COLUNAS_DATA:
        if coluna in df.columns:
            df[coluna] = parsear_data(df[coluna])
    for coluna in ["peso_kg", "custo_frete", "custo_combustivel"]:
        if coluna in df.columns:
            df[coluna] = _limpar_pt_br(df[coluna])
    for coluna in COLUNAS_NUMERICAS:
        if coluna in df.columns:
            df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
    return df


def normalizar_status(df):
    if "status" not in df.columns:
        return df, []
    vistos = []
    def mapear(valor):
        if pd.isna(valor):
            return "Cancelado"
        chave = str(valor).strip().lower()
        normalizado = NORMALIZAR_STATUS.get(chave)
        if normalizado is None:
            vistos.append(str(valor))
            return "Cancelado"
        return normalizado
    df["status"] = df["status"].map(mapear)
    return df, sorted(set(vistos))


def derivar_regiao(df):
    if "regiao" in df.columns:
        return df
    if "uf_destino" in df.columns:
        df["uf_destino"] = df["uf_destino"].astype(str).str.upper().str.strip()
        df["regiao"] = df["uf_destino"].map(UF_POR_REGIAO)
    return df


def recomputar_derivadas(df):
    df = df.copy()
    for coluna in COLUNAS_DATA:
        if coluna in df.columns:
            df[coluna] = pd.to_datetime(df[coluna], errors="coerce")
    if "custo_total" in df.columns:
        df["custo_total"] = pd.to_numeric(df["custo_total"], errors="coerce")
    elif "custo_frete" in df.columns or "custo_combustivel" in df.columns:
        frete = df["custo_frete"].fillna(0) if "custo_frete" in df.columns else 0
        combustivel = (df["custo_combustivel"].fillna(0)
                       if "custo_combustivel" in df.columns else 0)
        df["custo_total"] = frete + combustivel
    if ("dias_atraso" not in df.columns
            and "data_entrega" in df.columns
            and "data_prevista" in df.columns):
        df["dias_atraso"] = (df["data_entrega"] - df["data_prevista"]).dt.days
    if "entregue_no_prazo" in df.columns:
        df["entregue_no_prazo"] = df["entregue_no_prazo"].astype(bool)
    elif "status" in df.columns:
        df["entregue_no_prazo"] = df["status"] == "Entregue no prazo"
    if "data_saida" in df.columns:
        df["mes_saida"] = df["data_saida"].dt.to_period("M").astype(str)
        df["dia_semana"] = df["data_saida"].dt.dayofweek.map(DIAS_PT_BR)
    return df


def preparar_dados_excel(df):
    avisos = []
    df, nao_reconhecidas, detalhes = renomear_colunas(df)
    if nao_reconhecidas:
        avisos.append(f"Colunas ignoradas (não reconhecidas): {', '.join(nao_reconhecidas[:8])}")
    df = converter_tipos(df)
    df, status_desconhecidos = normalizar_status(df)
    if status_desconhecidos:
        avisos.append(f"Status desconhecidos tratados como Cancelado: {', '.join(status_desconhecidos[:6])}")
    df = derivar_regiao(df)
    df = recomputar_derivadas(df)
    faltando = [c for c in COLUNAS_ESSENCIAIS if c not in df.columns]
    if faltando:
        return None, avisos, faltando, detalhes
    if "custo_total" not in df.columns:
        avisos.append("Nenhuma coluna de custo detectada — KPIs de custo não serão exibidos.")
    if "status" not in df.columns:
        avisos.append("Nenhuma coluna de status detectada — pontualidade não será exibida.")
    return df, avisos, [], detalhes


def salvar_exemplo(caminho):
    base = Path(__file__).resolve().parent.parent / "dados" / "base_entregas.xlsx"
    if base.exists():
        exemplo = pd.read_excel(base)
    else:
        exemplo = pd.read_csv(Path(__file__).resolve().parent.parent / "dados" / "entregas_limpo.csv")
        exemplo = exemplo[COLUNAS_CANONICAS]
    exemplo.to_excel(caminho, index=False)
