from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_QUERIES = RAIZ / "analises" / "perguntas_sql.sql"

USUARIO = "root"
SENHA = "0310"
HOST = "localhost"
PORTA = "3306"
BANCO = "analise_entregas"

TITULOS = [
    "Taxa on-time geral",
    "On-time por região",
    "Atraso médio por região (entregues com atraso)",
    "Custo médio por km por tipo de veículo",
    "Top 5 destinos com pior pontualidade",
    "Meses com maior volume de entregas",
    "Em trânsito com previsão vencida",
    "Custo total por ano",
    "Motoristas com mais atrasos",
    "Peso médio por tipo de veículo",
]


def carregar_queries():
    conteudo = ARQUIVO_QUERIES.read_text(encoding="utf-8")
    return [q.strip() for q in conteudo.split(";") if q.strip()]


def executar(engine, query):
    with engine.connect() as conn:
        return pd.read_sql_query(query, conn)


def imprimir(engine, numero, titulo, query):
    df = executar(engine, query)
    print("=" * 70)
    print(f"PERGUNTA {numero}: {titulo}")
    print("=" * 70)
    with pd.option_context("display.max_columns", None, "display.width", 120):
        print(df.to_string(index=False))
    print()


def main():
    engine = create_engine(f"mysql+pymysql://{USUARIO}:{SENHA}@{HOST}:{PORTA}/{BANCO}")
    queries = carregar_queries()
    for numero, (titulo, query) in enumerate(zip(TITULOS, queries), start=1):
        imprimir(engine, numero, titulo, query)


if __name__ == "__main__":
    main()
