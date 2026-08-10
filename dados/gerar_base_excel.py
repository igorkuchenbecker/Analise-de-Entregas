from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent

RENOME = {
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


def main():
    origem = RAIZ / "dados" / "entregas_limpo.csv"
    df = pd.read_csv(origem)
    df = df.rename(columns=RENOME)
    derivadas = ["mes_saida", "dia_semana", "custo_total", "entregue_no_prazo"]
    df = df.drop(columns=[c for c in derivadas if c in df.columns])
    saida = RAIZ / "dados" / "base_entregas.xlsx"
    df.to_excel(saida, index=False)
    print(f"Gerada planilha -> {saida} ({len(df)} linhas, {len(df.columns)} colunas)")


if __name__ == "__main__":
    main()
