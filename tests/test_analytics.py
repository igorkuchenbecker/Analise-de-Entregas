import pandas as pd

from backend.app.analytics import build_dashboard, prepare_dataset
from backend.app.models import FilterRequest


def test_generic_workbook_is_profiled_without_dropping_columns():
    source = pd.DataFrame({
        "Data": ["01/01/2026", "02/01/2026", "03/01/2026"],
        "Produto": ["A", "B", "A"],
        "Receita": ["R$ 1.200,50", "R$ 800,00", "R$ 900,00"],
        "Observação livre": ["ok", "revisar", "ok"],
    })
    prepared = prepare_dataset(source, "vendas.xlsx", "Dados", ["Dados"])
    dashboard = build_dashboard(prepared.frame, prepared.info, FilterRequest())
    assert prepared.info.total_columns == 4
    assert {column.key for column in prepared.info.columns} >= {"produto", "receita", "observacao_livre"}
    assert dashboard.visible_rows == 3
    assert dashboard.charts


def test_unknown_status_is_preserved():
    source = pd.DataFrame({
        "Data de saída": ["2026-01-01", "2026-01-02"],
        "Status": ["Separação", "Entregue no prazo"],
        "Destino": ["Serra", "Vitória"],
    })
    prepared = prepare_dataset(source, "entregas.xlsx", "Dados", ["Dados"])
    assert "Separação" in prepared.frame["status"].tolist()
    assert any("preservados" in warning for warning in prepared.info.warnings)
