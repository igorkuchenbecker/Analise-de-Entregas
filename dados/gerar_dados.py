import random
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

RAIZ = Path(__file__).resolve().parent.parent

REGIOES = {
    "Sudeste": ["Rio de Janeiro/RJ", "Sao Paulo/SP", "Belo Horizonte/MG", "Guarulhos/SP",
                "Campos dos Goytacazes/RJ", "Macaé/RJ", "Nova Iguacu/RJ", "Juiz de Fora/MG",
                "Uberlandia/MG", "Ribeirao Preto/SP"],
    "Sul": ["Curitiba/PR", "Porto Alegre/RS", "Florianopolis/SC", "Joinville/SC",
            "Londrina/PR", "Caxias do Sul/RS"],
    "Nordeste": ["Salvador/BA", "Recife/PE", "Fortaleza/CE", "Sao Luis/MA",
                 "Natal/RN", "Maceio/AL", "Teresina/PI", "Joao Pessoa/PB"],
    "Centro-Oeste": ["Goiania/GO", "Brasilia/DF", "Cuiaba/MT", "Campo Grande/MS", "Anapolis/GO"],
    "Norte": ["Belem/PA", "Manaus/AM", "Porto Velho/RO", "Palmas/TO", "Macapa/AP", "Rio Branco/AC"],
}

DISTANCIAS = {
    "Rio de Janeiro/RJ": 520, "Sao Paulo/SP": 930, "Belo Horizonte/MG": 520,
    "Guarulhos/SP": 940, "Campos dos Goytacazes/RJ": 310, "Macaé/RJ": 300,
    "Nova Iguacu/RJ": 510, "Juiz de Fora/MG": 430, "Uberlandia/MG": 1200,
    "Ribeirao Preto/SP": 1350,
    "Curitiba/PR": 1360, "Porto Alegre/RS": 1960, "Florianopolis/SC": 1550,
    "Joinville/SC": 1450, "Londrina/PR": 1500, "Caxias do Sul/RS": 1880,
    "Salvador/BA": 1150, "Recife/PE": 1880, "Fortaleza/CE": 2330, "Sao Luis/MA": 2780,
    "Natal/RN": 2150, "Maceio/AL": 1700, "Teresina/PI": 2520, "Joao Pessoa/PB": 2060,
    "Goiania/GO": 1540, "Brasilia/DF": 1200, "Cuiaba/MT": 2200, "Campo Grande/MS": 1750,
    "Anapolis/GO": 1510,
    "Belem/PA": 2900, "Manaus/AM": 4000, "Porto Velho/RO": 3100, "Palmas/TO": 1800,
    "Macapa/AP": 3400, "Rio Branco/AC": 3600,
}

PRAZO_POR_REGIAO = {
    "Sudeste": (1, 2),
    "Sul": (2, 3),
    "Nordeste": (3, 5),
    "Centro-Oeste": (3, 4),
    "Norte": (5, 8),
}

FATOR_ATRASO = {
    "Sudeste": 0.7,
    "Sul": 0.9,
    "Nordeste": 1.4,
    "Centro-Oeste": 1.1,
    "Norte": 1.8,
}

VEICULOS = {
    "Van": {"capacidade_kg": 1500, "custo_km": 2.6, "consumo_km_l": 9.0, "fator_peso": 0.90},
    "Caminhão Leve": {"capacidade_kg": 5000, "custo_km": 3.4, "consumo_km_l": 6.0, "fator_peso": 0.75},
    "Caminhão Pesado": {"capacidade_kg": 14000, "custo_km": 4.8, "consumo_km_l": 3.5, "fator_peso": 0.60},
    "Carreta": {"capacidade_kg": 27000, "custo_km": 6.2, "consumo_km_l": 2.2, "fator_peso": 0.50},
}

HUB_ORIGEM = "Vitória/ES"
PRECO_COMBUSTIVEL = 6.2
DATA_INICIO = datetime(2025, 1, 1)
DATA_FIM = datetime(2026, 7, 31)
TOTAL_ENTREGAS = 8000

STATUS_PESOS = {"Entregue no prazo": 0.72, "Entregue com atraso": 0.15,
                "Em trânsito": 0.05, "Cancelado": 0.04, "Devolvido": 0.04}


def sortear_destino():
    regiao = random.choices(list(REGIOES.keys()), weights=[0.40, 0.15, 0.20, 0.15, 0.10])[0]
    cidade = random.choice(REGIOES[regiao])
    return cidade, regiao


def sortear_peso(veiculo):
    capacidade = VEICULOS[veiculo]["capacidade_kg"]
    ocupacao = np.random.beta(2.0, 5.0) * 0.9
    return round(max(50, capacidade * ocupacao), 1)


def sortear_data_saida():
    intervalo = (DATA_FIM - DATA_INICIO).days
    return DATA_INICIO + timedelta(days=random.randint(0, intervalo))


def sortear_status(regiao):
    pesos = dict(STATUS_PESOS)
    if regiao == "Norte":
        pesos["Entregue com atraso"] = 0.22
        pesos["Entregue no prazo"] = 0.62
    if regiao == "Sudeste":
        pesos["Entregue no prazo"] = 0.78
        pesos["Entregue com atraso"] = 0.11
    return random.choices(list(pesos.keys()), weights=list(pesos.values()))[0]


def calcular_atraso(regiao, distancia):
    fator = FATOR_ATRASO[regiao]
    base = np.random.gamma(shape=2.5, scale=0.9)
    return max(0, int(base * fator * (1 + distancia / 3000)))


def calcular_volume(peso_kg):
    densidade = np.random.uniform(100, 350)
    return round(peso_kg / densidade, 2)


def calcular_custo_frete(veiculo, distancia, peso):
    specs = VEICULOS[veiculo]
    custo = specs["custo_km"] * distancia + specs["fator_peso"] * peso
    ruido = np.random.lognormal(mean=0, sigma=0.08)
    return round(custo * ruido, 2)


def calcular_custo_combustivel(veiculo, distancia, data_saida):
    specs = VEICULOS[veiculo]
    litros = distancia / specs["consumo_km_l"]
    variacao_mensal = 1 + 0.06 * np.sin(data_saida.month * np.pi / 6)
    custo = litros * PRECO_COMBUSTIVEL * variacao_mensal
    return round(custo, 2)


def sortear_data_recente():
    return datetime(2026, 7, random.randint(24, 31))


def montar_dataframe():
    registros = []
    for i in range(TOTAL_ENTREGAS):
        destino, regiao = sortear_destino()
        veiculo = random.choices(list(VEICULOS.keys()),
                                 weights=[0.20, 0.35, 0.30, 0.15])[0]
        peso = sortear_peso(veiculo)
        status = sortear_status(regiao)
        distancia = DISTANCIAS[destino]
        prazo_min, prazo_max = PRAZO_POR_REGIAO[regiao]
        prazo_dias = random.randint(prazo_min, prazo_max)

        if status == "Em trânsito":
            data_saida = sortear_data_recente()
            data_prevista = data_saida + timedelta(days=prazo_dias)
            data_entrega = None
            dias_atraso = None
        else:
            data_saida = sortear_data_saida()
            data_prevista = data_saida + timedelta(days=prazo_dias)
            if status in ("Entregue no prazo", "Entregue com atraso"):
                if status == "Entregue com atraso":
                    dias_atraso = calcular_atraso(regiao, distancia)
                else:
                    dias_atraso = -random.randint(0, max(1, prazo_dias - 1))
                data_entrega = data_prevista + timedelta(days=dias_atraso)
                if data_entrega > datetime(2026, 8, 5):
                    status = "Em trânsito"
                    data_entrega = None
                    dias_atraso = None
            else:
                data_entrega = None
                dias_atraso = None

        registros.append({
            "id_entrega": f"ENT-{i + 1:06d}",
            "origem": HUB_ORIGEM,
            "origem_uf": "ES",
            "destino": destino,
            "uf_destino": destino.split("/")[-1],
            "regiao": regiao,
            "tipo_veiculo": veiculo,
            "peso_kg": peso,
            "volume_m3": calcular_volume(peso),
            "distancia_km": distancia,
            "data_saida": data_saida.date(),
            "prazo_dias": prazo_dias,
            "data_prevista": data_prevista.date(),
            "data_entrega": data_entrega.date() if data_entrega else None,
            "status": status,
            "dias_atraso": dias_atraso,
            "custo_frete": calcular_custo_frete(veiculo, distancia, peso),
            "custo_combustivel": calcular_custo_combustivel(veiculo, distancia, data_saida),
            "motorista": f"MOT-{random.randint(1, 60):03d}",
        })
    return pd.DataFrame(registros)


def main():
    sortear_destino()
    df = montar_dataframe()
    saida = RAIZ / "dados" / "entregas.csv"
    df.to_csv(saida, index=False)
    print(f"Geradas {len(df)} entregas -> {saida}")
    print(df["status"].value_counts(normalize=True).round(3))


if __name__ == "__main__":
    main()
