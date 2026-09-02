import re
import unicodedata
import warnings

import numpy as np
import pandas as pd

UF_POR_REGIAO = {
    "AC": "Norte", "AM": "Norte", "AP": "Norte", "PA": "Norte", "RO": "Norte",
    "RR": "Norte", "TO": "Norte",
    "AL": "Nordeste", "BA": "Nordeste", "CE": "Nordeste", "MA": "Nordeste",
    "PB": "Nordeste", "PE": "Nordeste", "PI": "Nordeste", "RN": "Nordeste", "SE": "Nordeste",
    "DF": "Centro-Oeste", "GO": "Centro-Oeste", "MT": "Centro-Oeste", "MS": "Centro-Oeste",
    "ES": "Sudeste", "MG": "Sudeste", "RJ": "Sudeste", "SP": "Sudeste",
    "PR": "Sul", "RS": "Sul", "SC": "Sul",
}

PAPEIS = [
    "id_entrega", "origem", "origem_uf", "destino", "uf_destino", "regiao",
    "tipo_veiculo", "peso_kg", "volume_m3", "distancia_km", "data_saida",
    "prazo_dias", "data_prevista", "data_entrega", "status", "dias_atraso",
    "custo_frete", "custo_combustivel", "custo_total", "motorista",
]

SINONIMOS = {
    "id_entrega": ["id_entrega", "id", "codigo", "codigo_entrega", "numero", "nf",
                   "nro", "documento", "cte", "nota_fiscal", "numero_documento"],
    "origem": ["origem", "cidade_origem", "origem_cidade"],
    "origem_uf": ["origem_uf", "uf_origem", "estado_origem", "uf_de_origem"],
    "destino": ["destino", "cidade", "cidade_destino", "destino_cidade", "local",
                "local_entrega"],
    "uf_destino": ["uf_destino", "uf", "estado", "destino_uf", "estado_destino",
                   "uf_do_destino"],
    "regiao": ["regiao", "regiao_destino"],
    "tipo_veiculo": ["tipo_veiculo", "veiculo", "tipo_de_veiculo",
                     "veiculo_utilizado", "veiculo_tipo"],
    "peso_kg": ["peso_kg", "peso", "peso_em_kg", "peso_toneladas", "toneladas"],
    "volume_m3": ["volume_m3", "volume", "m3", "cubagem", "volume_m"],
    "distancia_km": ["distancia_km", "distancia", "km", "quilometros",
                     "quilometragem", "km_rodados"],
    "data_saida": ["data_saida", "saida", "data_de_saida", "data", "data_envio",
                   "data_coleta", "data_emissao", "data_de_coleta"],
    "prazo_dias": ["prazo_dias", "prazo", "prazo_em_dias", "prazo_entrega"],
    "data_prevista": ["data_prevista", "previsao", "data_previsao",
                      "data_de_previsao", "data_prevista_entrega",
                      "previsao_de_entrega", "previsao_de_chegada"],
    "data_entrega": ["data_entrega", "entrega", "data_de_entrega", "data_real",
                     "data_efetiva", "entrega_real", "data_chegada"],
    "status": ["status", "situacao", "situacao_entrega", "etapa", "fase",
               "estado_entrega", "status_entrega"],
    "dias_atraso": ["dias_atraso", "atraso", "dias_de_atraso"],
    "custo_frete": ["custo_frete", "frete", "valor_frete", "custo_do_frete",
                    "frete_r"],
    "custo_combustivel": ["custo_combustivel", "combustivel",
                          "custo_combustivel_r", "combustivel_r", "diesel"],
    "custo_total": ["custo_total", "custo", "valor_total", "custo_frete_total",
                    "total", "valor", "custo_r", "valor_frete_total"],
    "motorista": ["motorista", "motorista_id", "colaborador", "transportador",
                  "condutor", "motorista_responsavel"],
}

TOKENS = {
    "id_entrega": ["id", "codigo", "numero", "documento", "cte", "nota", "nf"],
    "origem": ["origem"],
    "origem_uf": ["origem_uf", "uf_origem", "estado_origem"],
    "destino": ["destino"],
    "uf_destino": ["uf", "estado"],
    "regiao": ["regiao"],
    "tipo_veiculo": ["veiculo", "transporte"],
    "peso_kg": ["peso", "tonelada", "ton", "kg"],
    "volume_m3": ["volume", "cubagem", "m3"],
    "distancia_km": ["distancia", "km", "quilometr"],
    "data_saida": ["saida", "coleta", "envio", "emissao", "despacho"],
    "prazo_dias": ["prazo"],
    "data_prevista": ["previs", "prevista"],
    "data_entrega": ["entrega", "chegada", "recebimento", "real", "efetiva"],
    "status": ["status", "situacao", "etapa", "fase"],
    "dias_atraso": ["atraso"],
    "custo_frete": ["frete"],
    "custo_combustivel": ["combust", "diesel"],
    "custo_total": ["total", "valor", "custo"],
    "motorista": ["motorista", "colaborador", "condutor", "chofer", "transportador"],
}

STATUS_VOCAB = {
    "entregue no prazo", "entregue", "no prazo", "entregue dentro do prazo",
    "entregue com atraso", "com atraso", "atrasado", "atrasada",
    "em transito", "transito", "enviado", "pendente", "cancelado", "cancelada",
    "devolvido", "devolvida", "devolucao",
}

REGIAO_VOCAB = {
    "sudeste", "sul", "nordeste", "centro-oeste", "centro oeste", "norte",
    "se", "s", "ne", "n", "co",
}

VEICULO_VOCAB = {
    "van", "caminhao leve", "caminhao pesado", "caminhao", "carreta", "truck",
    "utilitario", "veiculo leve", "veiculo pesado", "vuc", "toco", "bi trem",
    "carro", "onibus",
}

ORDEM_ATRIBUICAO = [
    "status", "regiao", "tipo_veiculo", "uf_destino", "origem_uf",
    "id_entrega", "motorista", "destino", "origem",
    "custo_frete", "custo_combustivel", "custo_total",
    "peso_kg", "volume_m3", "distancia_km", "prazo_dias", "dias_atraso",
]

MIN_CONFIANCA = 0.30


def normalizar_nome(valor):
    texto = str(valor).strip().lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = re.sub(r"[\u0300-\u036f]", "", texto)
    return re.sub(r"[^a-z0-9]+", "_", texto).strip("_")


def _normalizar_valor(valor):
    texto = unicodedata.normalize("NFD", str(valor))
    texto = re.sub(r"[\u0300-\u036f]", "", texto)
    return re.sub(r"\s+", " ", texto.strip().lower())


def _pontuacao_nome(normalizado):
    scores = {papel: 0.0 for papel in PAPEIS}
    if not normalizado:
        return scores
    for papel, sinonimos in SINONIMOS.items():
        if papel not in scores:
            continue
        if normalizado in sinonimos:
            scores[papel] = 1.0
    for papel, tokens in TOKENS.items():
        if papel not in scores:
            continue
        acertos = sum(1 for token in tokens if token in normalizado)
        if acertos:
            scores[papel] = max(scores[papel], min(0.85, 0.35 * acertos))
    return scores


def _texto(serie):
    return serie.dropna().astype(str).str.strip()


def _numerico(serie):
    return pd.to_numeric(serie, errors="coerce").dropna()


def _vocab_ratio(serie, vocabulario):
    valores = serie.dropna().map(_normalizar_valor)
    if valores.empty:
        return 0.0
    razao = float(valores.isin(vocabulario).mean())
    return razao if razao >= 0.5 else 0.0


def _uf_ratio(serie):
    valores = _texto(serie).str.upper()
    if valores.empty:
        return 0.0
    mascara = valores.str.fullmatch(r"[A-Z]{2}") & valores.isin(UF_POR_REGIAO)
    razao = float(mascara.mean())
    return razao if razao >= 0.8 else 0.0


def _money_ratio(serie):
    textos = serie.dropna().astype(str)
    if not textos.empty and textos.str.contains(r"R\$\s?|\$\s?", regex=True).mean() >= 0.3:
        return 0.9
    num = _numerico(serie)
    if num.empty or (num < 0).any():
        return 0.0
    fracionario = float((num != np.floor(num)).mean())
    if fracionario >= 0.1 and num.max() >= 1000 and num.median() >= 50:
        return 0.40
    return 0.0


def _peso_score(serie):
    num = _numerico(serie)
    if num.empty or (num < 0).any():
        return 0.0
    fracionario = float((num != np.floor(num)).mean())
    mediana = num.median()
    if 50 <= mediana <= 50000 and fracionario >= 0.15:
        return 0.6
    return 0.0


def _volume_score(serie):
    num = _numerico(serie)
    if num.empty or (num < 0).any():
        return 0.0
    mediana = num.median()
    if 0 < mediana <= 100 and num.max() <= 500:
        return 0.6
    return 0.0


def _distancia_score(serie):
    num = _numerico(serie)
    if num.empty or (num < 0).any():
        return 0.0
    inteiro = float((num == np.floor(num)).mean())
    mediana = num.median()
    if inteiro >= 0.9 and 50 <= mediana <= 5000:
        return 0.6
    return 0.0


def _prazo_score(serie):
    num = _numerico(serie)
    if num.empty or (num < 0).any() or num.max() > 90:
        return 0.0
    inteiro = float((num == np.floor(num)).mean())
    if inteiro == 1.0 and num.nunique() <= 45:
        return 0.6
    return 0.0


def _atraso_score(serie):
    num = _numerico(serie)
    if num.empty or (num == np.floor(num)).mean() < 0.9:
        return 0.0
    if num.min() < 0 and num.max() <= 60:
        return 0.7
    return 0.0


def _id_ratio(serie):
    valores = _texto(serie)
    if valores.empty:
        return 0.0
    unico = valores.nunique() / len(valores)
    if unico < 0.8:
        return 0.0
    padrao = valores.str.fullmatch(r"[A-Za-z]{1,6}[-_ /]?\d{4,}").mean()
    if padrao >= 0.8:
        return 0.9
    num = pd.to_numeric(valores, errors="coerce")
    inteiros = num.dropna()
    if not inteiros.empty and num.notna().mean() >= 0.8:
        if (inteiros == np.floor(inteiros)).all() and inteiros.max() >= 10000:
            return 0.6
    return 0.0


def _motorista_score(serie):
    valores = _texto(serie)
    if valores.empty:
        return 0.0
    padrao = valores.str.fullmatch(r"[A-Za-z]{2,8}[-_ ]?\d{2,5}").mean()
    if padrao >= 0.7:
        return 0.8
    sem_barra = float(valores.str.contains(r"/").mean() == 0)
    sem_digito = float(valores.str.contains(r"\d").mean() == 0)
    duas_palavras = valores.str.fullmatch(r"\w+\s+\w+").mean()
    if sem_barra and sem_digito and duas_palavras >= 0.6 and valores.nunique() >= 10:
        return 0.6
    return 0.0


def _cidade_base(serie):
    valores = _texto(serie)
    if valores.empty:
        return None
    if _vocab_ratio(serie, STATUS_VOCAB | REGIAO_VOCAB | VEICULO_VOCAB) > 0.0:
        return None
    if _uf_ratio(serie) > 0.0:
        return None
    if _motorista_score(serie) > 0.0:
        return None
    if valores.str.len().mean() < 4:
        return None
    return valores


def _origem_score(serie):
    valores = _cidade_base(serie)
    if valores is None:
        return 0.0
    return 0.7 if valores.nunique() <= 10 else 0.0


def _destino_score(serie):
    valores = _cidade_base(serie)
    if valores is None:
        return 0.0
    return 0.7 if valores.nunique() > 10 else 0.0


def _pontuacao_conteudo(serie):
    scores = {}
    scores["id_entrega"] = _id_ratio(serie)
    scores["origem"] = _origem_score(serie)
    scores["origem_uf"] = _uf_ratio(serie) * 0.9
    scores["destino"] = _destino_score(serie)
    scores["uf_destino"] = _uf_ratio(serie) * 0.9
    scores["regiao"] = _vocab_ratio(serie, REGIAO_VOCAB)
    scores["tipo_veiculo"] = _vocab_ratio(serie, VEICULO_VOCAB)
    scores["status"] = _vocab_ratio(serie, STATUS_VOCAB)
    scores["motorista"] = _motorista_score(serie)
    scores["peso_kg"] = _peso_score(serie)
    scores["volume_m3"] = _volume_score(serie)
    scores["distancia_km"] = _distancia_score(serie)
    scores["prazo_dias"] = _prazo_score(serie)
    scores["dias_atraso"] = _atraso_score(serie)
    dinheiro = _money_ratio(serie)
    scores["custo_frete"] = dinheiro
    scores["custo_combustivel"] = dinheiro
    scores["custo_total"] = dinheiro
    return scores


def _combinar(nome, conteudo):
    combinado = {}
    for papel in PAPEIS:
        n = nome.get(papel, 0.0)
        c = conteudo.get(papel, 0.0)
        combinado[papel] = max(n, 0.85 * c) + 0.25 * min(n, c)
    return combinado


def _melhor_papel(combinado, usados):
    melhor, melhor_score = None, 0.0
    for papel in ORDEM_ATRIBUICAO:
        if papel in usados:
            continue
        pontuacao = combinado.get(papel, 0.0)
        if pontuacao > melhor_score + 1e-9:
            melhor, melhor_score = papel, pontuacao
    if melhor is None or melhor_score < MIN_CONFIANCA:
        return None, 0.0
    return melhor, melhor_score


def _melhor_parse(serie):
    formatos = ["%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%d/%m/%y",
                "%d-%m-%Y", "%d-%m-%y"]
    melhor_serie, melhor_razao = None, 0.0
    for formato in formatos:
        tentativa = pd.to_datetime(serie, errors="coerce", format=formato)
        razao = float(tentativa.notna().mean())
        if razao > melhor_razao:
            melhor_serie, melhor_razao = tentativa, razao
    if melhor_serie is not None and melhor_razao >= 0.6:
        return melhor_serie, melhor_razao
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        tentativa = pd.to_datetime(serie, errors="coerce")
    return tentativa, float(tentativa.notna().mean())


def _parse_ratio(serie):
    if serie.empty:
        return 0.0
    if pd.api.types.is_numeric_dtype(serie):
        num = _numerico(serie)
        if num.empty:
            return 0.0
        if (num >= 20000).all() and (num <= 60000).all() and num.median() >= 30000:
            return 1.0
        return 0.0
    _, razao = _melhor_parse(serie)
    return razao


def parsear_data(serie):
    if pd.api.types.is_numeric_dtype(serie):
        num = pd.to_numeric(serie, errors="coerce")
        if num.median() >= 30000:
            return pd.to_datetime(num, unit="D", origin="1899-12-30")
        return pd.to_datetime(num, errors="coerce")
    serie, _ = _melhor_parse(serie)
    return serie


def _inferir_datas(df):
    candidatas = []
    for coluna in df.columns:
        serie = df[coluna]
        if pd.api.types.is_datetime64_any_dtype(serie):
            candidatas.append(coluna)
        elif _parse_ratio(serie) >= 0.6:
            candidatas.append(coluna)
    if not candidatas:
        return {}
    nomes = {coluna: _pontuacao_nome(normalizar_nome(coluna)) for coluna in candidatas}
    usados = set()
    saida = prevista = entrega = None

    def melhor_por(papel):
        melhor, melhor_score = None, -1.0
        for coluna in candidatas:
            if coluna in usados:
                continue
            pontuacao = nomes[coluna].get(papel, 0.0)
            if pontuacao > melhor_score + 1e-9:
                melhor, melhor_score = coluna, pontuacao
        return melhor if melhor_score >= 0.3 else None

    if len(candidatas) == 1:
        saida = candidatas[0]
    else:
        for papel, alvo in [("data_entrega", "entrega"), ("data_prevista", "prevista"),
                            ("data_saida", "saida")]:
            coluna = melhor_por(papel)
            if coluna:
                usados.add(coluna)
                if alvo == "saida":
                    saida = coluna
                elif alvo == "prevista":
                    prevista = coluna
                else:
                    entrega = coluna
        sobra = [c for c in candidatas if c not in usados]
        if saida is None and sobra:
            saida = sobra.pop(0)
        if prevista is None and sobra:
            prevista = sobra.pop(0)
        if entrega is None and sobra:
            entrega = sobra.pop(0)
        if saida is None and prevista is None and entrega is None:
            saida = candidatas[0]
    mapeamento = {}
    if saida:
        mapeamento[saida] = "data_saida"
    if prevista:
        mapeamento[prevista] = "data_prevista"
    if entrega:
        mapeamento[entrega] = "data_entrega"
    return mapeamento


def inferir_colunas(df):
    # Inference is statistical rather than row-level. A deterministic sample
    # keeps large uploads responsive while preserving the full frame for every
    # downstream calculation.
    if len(df) > 1000:
        df = df.sample(1000, random_state=42)
    mapeamento = {}
    detalhes = {}
    datas = _inferir_datas(df)
    mapeamento.update(datas)
    for coluna, papel in datas.items():
        detalhes[papel] = {
            "coluna": coluna,
            "origem": "conteudo",
            "confianca": round(_parse_ratio(df[coluna]), 2),
        }
    usados = set(datas.values())
    for coluna in df.columns:
        if coluna in mapeamento:
            continue
        normalizado = normalizar_nome(coluna)
        nome = _pontuacao_nome(normalizado)
        conteudo = _pontuacao_conteudo(df[coluna])
        combinado = _combinar(nome, conteudo)
        papel, pontuacao = _melhor_papel(combinado, usados)
        if papel is None:
            continue
        if nome[papel] >= 0.8:
            origem = "nome"
        elif conteudo[papel] >= nome[papel]:
            origem = "conteudo"
        else:
            origem = "nome+conteudo"
        mapeamento[coluna] = papel
        usados.add(papel)
        detalhes[papel] = {
            "coluna": coluna,
            "origem": origem,
            "confianca": round(pontuacao, 2),
        }
    return mapeamento, detalhes
