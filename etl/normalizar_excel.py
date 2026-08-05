from pathlib import Path
import re
import unicodedata

import numpy as np
import pandas as pd

COLUNAS_CANONICAS = [
    "id_entrega", "origem", "origem_uf", "destino", "uf_destino", "regiao",
    "tipo_veiculo", "peso_kg", "volume_m3", "distancia_km", "data_saida",
    "prazo_dias", "data_prevista", "data_entrega", "status", "dias_atraso",
    "custo_frete", "custo_combustivel", "custo_total", "mes_saida",
    "dia_semana", "entregue_no_prazo", "motorista",
]

SINONIMOS = {
    "id_entrega": ["id_entrega", "id", "codigo", "codigo_entrega", "numero", "nf", "nro"],
    "origem": ["origem", "cidade_origem", "origem_cidade"],
    "origem_uf": ["origem_uf", "uf_origem", "estado_origem"],
    "destino": ["destino", "cidade", "cidade_destino", "destino_cidade"],
    "uf_destino": ["uf_destino", "uf", "estado", "destino_uf"],
    "regiao": ["regiao", "regiao_destino"],
    "tipo_veiculo": ["tipo_veiculo", "veiculo", "tipo_de_veiculo"],
    "peso_kg": ["peso_kg", "peso", "peso_em_kg"],
    "volume_m3": ["volume_m3", "volume", "m3"],
    "distancia_km": ["distancia_km", "distancia", "km", "quilometros"],
    "data_saida": ["data_saida", "saida", "data_de_saida", "data", "data_envio", "data_coleta"],
    "prazo_dias": ["prazo_dias", "prazo", "prazo_em_dias"],
    "data_prevista": ["data_prevista", "previsao", "data_previsao", "data_de_previsao"],
    "data_entrega": ["data_entrega", "entrega", "data_de_entrega", "data_real"],
    "status": ["status", "situacao", "estado_entrega", "etapa", "situacao_entrega"],
    "dias_atraso": ["dias_atraso", "atraso", "dias_de_atraso"],
    "custo_frete": ["custo_frete", "frete", "valor_frete", "custo_do_frete"],
    "custo_combustivel": ["custo_combustivel", "combustivel"],
    "custo_total": ["custo_total", "custo", "valor_total", "custo_frete_total", "total"],
    "mes_saida": ["mes_saida", "mes", "mes_referencia", "ano_mes"],
    "dia_semana": ["dia_semana", "dia_da_semana"],
    "entregue_no_prazo": ["entregue_no_prazo", "no_prazo", "dentro_do_prazo", "ontime", "on_time"],
    "motorista": ["motorista", "motorista_id", "colaborador", "transportador"],
}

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
COLUNAS_ESSENCIAIS = ["data_saida", "status", "tipo_veiculo", "distancia_km", "destino"]


def normalizar_nome(coluna):
    nome = str(coluna).strip().lower()
    nome = unicodedata.normalize("NFD", nome)
    nome = re.sub(r"[\u0300-\u036f]", "", nome)
    nome = re.sub(r"[^a-z0-9]+", "_", nome).strip("_")
    for canonica, sinonimos in SINONIMOS.items():
        if nome in sinonimos:
            return canonica
    return None


def renomear_colunas(df):
    mapeamento = {}
    nao_reconhecidas = []
    for coluna in df.columns:
        canonica = normalizar_nome(str(coluna))
        if canonica:
            mapeamento[coluna] = canonica
        else:
            nao_reconhecidas.append(coluna)
    df = df.rename(columns=mapeamento)
    for nome in df.columns[df.columns.duplicated()].unique():
        mascara = df.columns == nome
        ocorrencias = df.loc[:, mascara]
        melhor = ocorrencias.notna().sum().values.argmax()
        df = df.loc[:, ~mascara]
        df[nome] = ocorrencias.iloc[:, melhor].values
    return df, nao_reconhecidas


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
            df[coluna] = pd.to_datetime(df[coluna], errors="coerce")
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
    df, nao_reconhecidas = renomear_colunas(df)
    if nao_reconhecidas:
        avisos.append(f"Colunas ignoradas (não reconhecidas): {', '.join(nao_reconhecidas[:8])}")
    df = converter_tipos(df)
    df, status_desconhecidos = normalizar_status(df)
    if status_desconhecidos:
        avisos.append(f"Status desconhecidos tratados como Cancelado: {', '.join(status_desconhecidos[:6])}")
    df = derivar_regiao(df)
    df = recomputar_derivadas(df)
    if "regiao" not in df.columns:
        return None, avisos, ["regiao (ou uf_destino)"]
    faltando = [c for c in COLUNAS_ESSENCIAIS if c not in df.columns]
    if faltando:
        return None, avisos, faltando
    if "custo_total" not in df.columns:
        avisos.append("Coluna de custo não encontrada — KPIs de custo não serão exibidos.")
    return df, avisos, []


def salvar_exemplo(caminho):
    exemplo = pd.read_csv(Path(__file__).resolve().parent.parent / "dados" / "entregas_limpo.csv")
    exemplo = exemplo[COLUNAS_CANONICAS]
    exemplo.to_excel(caminho, index=False)
