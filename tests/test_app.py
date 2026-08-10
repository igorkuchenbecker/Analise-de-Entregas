from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / "app.py"


def test_dashboard_carrega_base():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    rotulos = [m.label for m in at.metric]
    assert "Total de entregas" in rotulos
    assert "Taxa no prazo" in rotulos
    assert "Custo total" in rotulos
    assert "Atraso médio" in rotulos


def test_procurar_planilha():
    from app import procurar_planilha

    arquivo = procurar_planilha()
    assert arquivo is not None
    assert arquivo.suffix == ".xlsx"
