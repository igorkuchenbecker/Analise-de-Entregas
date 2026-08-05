from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_DADOS = RAIZ / "dados" / "entregas_limpo.csv"

USUARIO = "root"
SENHA = "0310"
HOST = "localhost"
PORTA = "3306"
BANCO = "analise_entregas"
TABELA = "entregas"


def criar_banco():
    engine = create_engine(f"mysql+pymysql://{USUARIO}:{SENHA}@{HOST}:{PORTA}/")
    with engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {BANCO} CHARACTER SET utf8mb4"))
        conn.commit()
    print(f"Banco '{BANCO}' pronto")


def carregar_tabela(df):
    engine = create_engine(f"mysql+pymysql://{USUARIO}:{SENHA}@{HOST}:{PORTA}/{BANCO}")
    df.to_sql(TABELA, engine, if_exists="replace", index=False)
    with engine.connect() as conn:
        total = conn.execute(text(f"SELECT COUNT(*) FROM {TABELA}")).scalar()
    print(f"Tabela '{TABELA}' criada com {total:,}".replace(",", ".") + " registros")


def main():
    df = pd.read_csv(ARQUIVO_DADOS)
    criar_banco()
    carregar_tabela(df)


if __name__ == "__main__":
    main()
