from pathlib import Path

import pandas as pd
import pytest

from etl.inferencia import inferir_colunas
from etl.normalizar_excel import preparar_dados_excel

RAIZ = Path(__file__).resolve().parent.parent
BASE = RAIZ / "dados" / "base_entregas.xlsx"

PAPEIS_ESPERADOS = {
    "id_entrega", "origem", "origem_uf", "destino", "uf_destino", "regiao",
    "tipo_veiculo", "peso_kg", "volume_m3", "distancia_km", "data_saida",
    "prazo_dias", "data_prevista", "data_entrega", "status", "dias_atraso",
    "custo_frete", "custo_combustivel", "motorista",
}


def base_excel():
    return pd.read_excel(BASE)


def test_todas_colunas_interpretadas():
    _, detalhes = inferir_colunas(base_excel())
    assert len(detalhes) == 19


def test_mapa_completo_sem_avisos():
    df, avisos, faltando, detalhes = preparar_dados_excel(base_excel())
    assert df is not None
    assert faltando == []
    assert avisos == []
    assert set(detalhes) == PAPEIS_ESPERADOS


def test_preparo_deriva_kpis():
    df, *_ = preparar_dados_excel(base_excel())
    derivadas = {"custo_total", "mes_saida", "dia_semana", "entregue_no_prazo"}
    assert derivadas.issubset(df.columns)
    entregues = df[df["status"].isin(["Entregue no prazo", "Entregue com atraso"])]
    taxa = entregues["entregue_no_prazo"].mean() * 100
    assert 80 <= taxa <= 90
    assert df["custo_total"].sum() == pytest.approx(76_929_836.03, rel=1e-9)


OBSCUROS = {
    "código": "id_entrega",
    "dt saída": "data_saida",
    "uf origem": "origem_uf",
    "origem": "origem",
    "cidade destino": "destino",
    "dest": "destino",
    "uf destino": "uf_destino",
    "uf": "uf_destino",
    "região": "regiao",
    "veiculo": "tipo_veiculo",
    "veic": "tipo_veiculo",
    "peso": "peso_kg",
    "cubagem": "volume_m3",
    "km rodados": "distancia_km",
    "prazo": "prazo_dias",
    "previsão de chegada": "data_prevista",
    "entrega real": "data_entrega",
    "situacao": "status",
    "atraso": "dias_atraso",
    "frete": "custo_frete",
    "combustivel": "custo_combustivel",
    "motorista": "motorista",
}


ORIGINAIS = {
    "id_entrega": "Nº Documento",
    "origem": "Origem",
    "origem_uf": "UF Origem",
    "destino": "Cidade Destino",
    "uf_destino": "UF",
    "regiao": "Região",
    "tipo_veiculo": "Veículo",
    "peso_kg": "Peso (ton)",
    "volume_m3": "Cubagem",
    "distancia_km": "Km Rodados",
    "data_saida": "Data de Coleta",
    "prazo_dias": "Prazo em dias",
    "data_prevista": "Previsão de chegada",
    "data_entrega": "Entrega Real",
    "status": "Situação",
    "dias_atraso": "Atraso",
    "custo_frete": "Frete (R$)",
    "custo_combustivel": "Combustível (R$)",
    "motorista": "Motorista",
}


def test_nomes_obscuros_interpretados():
    df = base_excel()[[ORIGINAIS[papel] for papel in OBSCUROS.values()]]
    df.columns = list(OBSCUROS)
    df2, avisos, faltando, detalhes = preparar_dados_excel(df)
    assert faltando == []
    assert df2 is not None
    for papel in ["data_saida", "status", "regiao",
                  "uf_destino", "tipo_veiculo", "destino", "motorista",
                  "peso_kg"]:
        assert papel in detalhes, f"papel ausente: {papel}"
    assert "custo_total" in df2.columns
    assert "entregue_no_prazo" in df2.columns


def test_sem_status_sem_custo():
    df = base_excel().drop(columns=["Situação", "Frete (R$)", "Combustível (R$)"])
    df2, avisos, faltando, detalhes = preparar_dados_excel(df)
    assert df2 is not None
    assert faltando == []
    assert "status" not in df2.columns
    assert "custo_total" not in df2.columns
    assert any("custo" in aviso for aviso in avisos)
    assert any("status" in aviso for aviso in avisos)


def test_falta_data_saida():
    df = base_excel().drop(columns=["Data de Coleta"])
    df2, avisos, faltando, detalhes = preparar_dados_excel(df)
    assert df2 is None
    assert "data_saida" in faltando
