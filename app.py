import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from etl.normalizar_excel import (preparar_dados_excel, recomputar_derivadas,
                                  salvar_exemplo)

RAIZ = Path(__file__).resolve().parent
ARQUIVO_DADOS = RAIZ / "dados" / "entregas_limpo.csv"

ORDEM_REGIOES = ["Sudeste", "Sul", "Centro-Oeste", "Nordeste", "Norte"]
ORDEM_VEICULOS = ["Van", "Caminhão Leve", "Caminhão Pesado", "Carreta"]
ORDEM_STATUS = ["Entregue no prazo", "Entregue com atraso", "Em trânsito",
                "Cancelado", "Devolvido"]
CORES = {"Entregue no prazo": "#16a34a", "Entregue com atraso": "#dc2626",
         "Em trânsito": "#2563eb", "Cancelado": "#6b7280", "Devolvido": "#d97706"}

CSS_TEMA_ESCURO = """
<style>
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
[data-testid="stSidebar"],
[data-testid="stSidebarContent"],
[data-testid="stHeader"] {
    background-color: #0e1117 !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stApp"] { color: #fafafa !important; }
[data-testid="stApp"] h1,
[data-testid="stApp"] h2,
[data-testid="stApp"] h3,
[data-testid="stApp"] h4,
[data-testid="stApp"] p,
[data-testid="stApp"] label,
[data-testid="stApp"] li,
[data-testid="stApp"] td,
[data-testid="stApp"] th,
[data-testid="stApp"] caption,
[data-testid="stApp"] span,
[data-testid="stApp"] div,
[data-testid="stApp"] .stMarkdown {
    color: #fafafa !important;
}
[data-testid="stMetricValue"] { color: #fafafa !important; }
[data-testid="stMetricLabel"] { color: #cbd5e1 !important; }
[data-testid="stCaptionContainer"] p { color: #9ca3af !important; }
[data-testid="stApp"] input,
[data-testid="stApp"] textarea {
    background-color: #16181d !important;
    color: #fafafa !important;
    border-color: #3f3f46 !important;
}
[data-testid="stApp"] input::placeholder { color: #9ca3af !important; }
[data-testid="stApp"] [data-baseweb="select"] > div,
[data-testid="stApp"] [data-baseweb="input"] {
    background-color: #16181d !important;
    color: #fafafa !important;
    border-color: #3f3f46 !important;
}
[data-testid="stApp"] [data-baseweb="select"] * { color: #fafafa !important; }
[data-baseweb="popover"],
[data-baseweb="menu"],
[data-baseweb="popover"] *,
[data-baseweb="menu"] * {
    background-color: #16181d !important;
    color: #fafafa !important;
    border-color: #3f3f46 !important;
}
[data-baseweb="popover"] input,
[data-baseweb="menu"] input {
    background-color: #0e1117 !important;
    color: #fafafa !important;
}
[data-baseweb="popover"] li:hover,
[data-baseweb="menu"] li:hover,
[data-baseweb="popover"] [aria-selected="true"],
[data-baseweb="menu"] [aria-selected="true"],
[data-baseweb="popover"] [data-highlighted="true"],
[data-baseweb="menu"] [data-highlighted="true"] {
    background-color: #2563eb !important;
    color: #fafafa !important;
}
[data-testid="stDataEditor"] { background-color: #16181d !important; }
[data-testid="stDataEditor"] [data-testid="stElementContainer"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] { border-bottom-color: #3f3f46 !important; }
</style>
"""

COLUNAS_EDITAVEIS = [
    "id_entrega", "origem", "origem_uf", "destino", "uf_destino", "regiao",
    "tipo_veiculo", "peso_kg", "volume_m3", "distancia_km", "data_saida",
    "prazo_dias", "data_prevista", "data_entrega", "status", "dias_atraso",
    "custo_frete", "custo_combustivel", "motorista",
]
STATUS_ENTREGUES = {"Entregue no prazo", "Entregue com atraso"}

st.set_page_config(page_title="Análise de Entregas", layout="wide")


@st.cache_data
def carregar_dados():
    return pd.read_csv(ARQUIVO_DADOS, parse_dates=["data_saida", "data_prevista", "data_entrega"])


def baixar_modelo():
    buffer = io.BytesIO()
    salvar_exemplo(buffer)
    st.download_button(
        "Baixar modelo .xlsx", data=buffer.getvalue(),
        file_name="modelo_entregas.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def exibir_upload():
    with st.sidebar:
        st.divider()
        st.subheader("Importar dados")
        st.caption("Envie uma planilha .xlsx para substituir a base.")
        arquivo = st.file_uploader("Planilha Excel", type=["xlsx"],
                                   key="upload_excel")
        if arquivo is not None:
            try:
                df, avisos, faltando = preparar_dados_excel(pd.read_excel(arquivo))
                if df is None:
                    st.error("Não foi possível carregar a planilha.")
                    st.write("Colunas obrigatórias: " + ", ".join(faltando))
                else:
                    st.session_state["dados_atuais"] = df
                    st.session_state["nome_arquivo"] = arquivo.name
                    st.success(f"Importadas {len(df)} linhas de '{arquivo.name}'")
                    for aviso in avisos:
                        st.warning(aviso)
            except Exception as e:
                st.error(f"Falha ao ler o arquivo: {e}")
        baixar_modelo()


def obter_dados():
    if "dados_atuais" in st.session_state:
        df = st.session_state["dados_atuais"]
        origem = st.session_state.get("nome_arquivo")
        rotulo = f"planilha '{origem}'" if origem else "base editada manualmente"
    else:
        df = carregar_dados()
        rotulo = "base sintética de demonstração"
    return recomputar_derivadas(df), rotulo


def tema_escuro():
    return st.session_state.get("tema_escuro", False)


def aplicar_tema(fig):
    if tema_escuro():
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)")
    else:
        fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)")
    return fig


def categorias(df, coluna, ordem):
    presentes = df[coluna].dropna().unique()
    return [c for c in ordem if c in presentes] + sorted(set(presentes) - set(ordem))


def formatar_reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def montar_filtros(df):
    regioes_ok = categorias(df, "regiao", ORDEM_REGIOES)
    veiculos_ok = categorias(df, "tipo_veiculo", ORDEM_VEICULOS)
    status_ok = categorias(df, "status", ORDEM_STATUS)
    with st.sidebar:
        st.header("Filtros")
        regioes = st.multiselect("Regiões", regioes_ok, default=regioes_ok)
        veiculos = st.multiselect("Tipos de veículo", veiculos_ok,
                                  default=veiculos_ok)
        status = st.multiselect("Status", status_ok, default=status_ok)
        minimo = df["data_saida"].min().date()
        maximo = df["data_saida"].max().date()
        periodo = st.date_input("Período de saída",
                                value=(minimo, maximo), min_value=minimo,
                                max_value=maximo)
    if isinstance(periodo, (list, tuple)):
        if len(periodo) == 2:
            inicio, fim = periodo
        elif len(periodo) == 1:
            inicio = fim = periodo[0]
        else:
            inicio, fim = minimo, maximo
    else:
        inicio = fim = periodo
    filtro = df[
        df["regiao"].isin(regioes)
        & df["tipo_veiculo"].isin(veiculos)
        & df["status"].isin(status)
        & (df["data_saida"].dt.date >= inicio)
        & (df["data_saida"].dt.date <= fim)
    ]
    return filtro


def exibir_kpis(df):
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    atrasadas = (entregues[entregues["dias_atraso"] > 0]
                 if "dias_atraso" in entregues.columns else entregues.iloc[0:0])
    custo_total = (df["custo_total"].sum()
                   if "custo_total" in df.columns else None)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total de entregas", formatar_numero(len(df)))
    c2.metric("Taxa no prazo",
              f"{entregues['entregue_no_prazo'].mean() * 100:.1f}%"
              if len(entregues) else "—")
    c3.metric("Custo total",
              formatar_reais(custo_total) if custo_total is not None else "—")
    c4.metric("Atraso médio",
              f"{atrasadas['dias_atraso'].mean():.1f} dias"
              if len(atrasadas) else "—")


def grafico_on_time_por_regiao(df):
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    taxa = entregues.groupby("regiao")["entregue_no_prazo"].mean() * 100
    taxa = taxa.sort_values()
    fig = px.bar(taxa, color_discrete_sequence=["#2563eb"],
                 labels={"value": "Taxa no prazo (%)", "index": "Região"})
    fig.update_traces(text=[f"{v:.1f}%" for v in taxa.values], textposition="outside")
    fig.update_layout(title="Taxa de entrega no prazo por região",
                      yaxis_range=[0, 100], height=380)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def grafico_status(df):
    contagem = df["status"].value_counts().sort_values(ascending=False)
    fig = px.pie(values=contagem.values, names=contagem.index, color=contagem.index,
                 color_discrete_map=CORES, title="Composição do status")
    fig.update_layout(height=380)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def grafico_entregas_por_mes(df):
    por_mes = df["mes_saida"].value_counts().sort_index()
    fig = px.line(x=por_mes.index, y=por_mes.values, markers=True,
                  color_discrete_sequence=["#2563eb"],
                  labels={"x": "Mês", "y": "Entregas"})
    fig.add_bar(x=por_mes.index, y=por_mes.values,
                marker_color="rgba(37, 99, 235, 0.18)")
    fig.update_layout(title="Volume de entregas por mês", height=380,
                      showlegend=False)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def grafico_custo_por_km(df):
    if "custo_total" not in df.columns or "distancia_km" not in df.columns:
        st.info("Sem dados de custo no filtro atual.")
        return
    custo = (df["custo_total"] / df["distancia_km"]).groupby(df["tipo_veiculo"]).mean()
    custo = custo.sort_values()
    fig = px.bar(custo, color_discrete_sequence=["#16a34a"],
                 labels={"value": "R$ por km", "index": "Veículo"})
    fig.update_traces(text=[f"R$ {v:.2f}" for v in custo.values],
                      textposition="outside")
    fig.update_layout(title="Custo médio por km rodado", height=380)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def grafico_atraso_por_regiao(df):
    if "dias_atraso" not in df.columns:
        st.info("Sem dados de atraso no filtro atual.")
        return
    atrasadas = df[df["status"] == "Entregue com atraso"]
    if atrasadas.empty:
        st.info("Sem entregas com atraso no filtro atual.")
        return
    fig = px.box(atrasadas, x="regiao", y="dias_atraso",
                 color="regiao", color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(title="Dias de atraso por região", height=380,
                      showlegend=False)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def grafico_piores_destinos(df):
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    piores = entregues.groupby("destino")["entregue_no_prazo"].mean().nsmallest(8) * 100
    fig = px.bar(piores, orientation="h", color_discrete_sequence=["#dc2626"],
                 labels={"value": "Taxa no prazo (%)", "index": "Destino"})
    fig.update_traces(text=[f"{v:.1f}%" for v in piores.values],
                      textposition="outside")
    fig.update_layout(title="Piores destinos em pontualidade",
                      xaxis_range=[0, 100], height=380)
    st.plotly_chart(aplicar_tema(fig), width="stretch")


def resumo_interativo(df):
    st.subheader("Leitura rápida")
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    if entregues.empty:
        st.write("Sem entregas finalizadas no filtro atual.")
        return
    taxa = entregues["entregue_no_prazo"].mean() * 100
    pior_regiao = entregues.groupby("regiao")["entregue_no_prazo"].mean().idxmin()
    melhor_regiao = entregues.groupby("regiao")["entregue_no_prazo"].mean().idxmax()
    atrasadas = (entregues[entregues["dias_atraso"] > 0]
                 if "dias_atraso" in entregues.columns else entregues.iloc[0:0])
    atraso_medio = atrasadas["dias_atraso"].mean() if len(atrasadas) else 0
    st.markdown(
        f"- Taxa no prazo no filtro atual: **{taxa:.1f}%**"
        f" (melhor: {melhor_regiao}, pior: {pior_regiao})")
    st.markdown(f"- Atraso médio das entregas com atraso: **{atraso_medio:.1f} dias**")
    if "data_prevista" in df.columns:
        transito_vencido = df[
            (df["status"] == "Em trânsito")
            & (df["data_prevista"] < pd.Timestamp.today())
        ]
        st.markdown(
            f"- Em trânsito com previsão vencida: **{len(transito_vencido)}** entregas")


def aba_editar_dados():
    st.subheader("Editar dados")
    st.caption("Adicione linhas no final da tabela, edite células ou selecione linhas "
               "e exclua com o botão de lixeira no topo. Depois clique em 'Aplicar alterações' "
               "para atualizar o dashboard.")
    df, origem = obter_dados()
    colunas_editaveis = [c for c in COLUNAS_EDITAVEIS if c in df.columns]
    editaveis = df[colunas_editaveis].copy()

    colunas_com_tipos = {
        "data_saida": st.column_config.DateColumn("Data de saída", format="DD/MM/YYYY"),
        "data_prevista": st.column_config.DateColumn("Data prevista", format="DD/MM/YYYY"),
        "data_entrega": st.column_config.DateColumn("Data de entrega", format="DD/MM/YYYY"),
        "status": st.column_config.SelectboxColumn("Status", options=ORDEM_STATUS),
        "regiao": st.column_config.SelectboxColumn("Região", options=ORDEM_REGIOES),
        "tipo_veiculo": st.column_config.SelectboxColumn("Veículo", options=ORDEM_VEICULOS),
        "peso_kg": st.column_config.NumberColumn("Peso (kg)", min_value=0),
        "distancia_km": st.column_config.NumberColumn("Distância (km)", min_value=0),
        "custo_frete": st.column_config.NumberColumn("Custo frete (R$)", min_value=0),
        "custo_combustivel": st.column_config.NumberColumn("Custo combustível (R$)", min_value=0),
    }

    editado = st.data_editor(
        editaveis, num_rows="dynamic", width="stretch",
        key="editor_dados", column_config=colunas_com_tipos,
        disabled=["id_entrega"] if "id_entrega" in colunas_editaveis else [],
        height=520)

    col1, col2, col3 = st.columns(3)
    aplicar = col1.button("Aplicar alterações", type="primary")
    restaurar = col2.button("Restaurar base original")
    buffer = io.BytesIO()
    editado.to_csv(buffer, index=False)
    col3.download_button(
        "Baixar tabela editada (.csv)", data=buffer.getvalue(),
        file_name="entregas_editado.csv", mime="text/csv")

    if aplicar:
        novo = recomputar_derivadas(editado)
        invalidas = novo["data_saida"].isna()
        if invalidas.any():
            st.warning(f"Removidas {int(invalidas.sum())} linha(s) sem data de saída válida.")
            novo = novo[~invalidas]
        st.session_state["dados_atuais"] = novo
        st.session_state.pop("nome_arquivo", None)
        st.success(f"Alterações aplicadas — {len(novo)} registros no dashboard.")
        st.rerun()

    if restaurar:
        st.session_state.pop("dados_atuais", None)
        st.session_state.pop("nome_arquivo", None)
        st.session_state.pop("upload_excel", None)
        st.success("Base original restaurada.")
        st.rerun()

    st.caption(f"Fonte atual: {origem} — {formatar_numero(len(df))} registros")


def render_dashboard():
    df, origem = obter_dados()
    filtrado = montar_filtros(df)
    st.divider()
    if filtrado.empty:
        st.warning("Nenhum registro para os filtros selecionados.")
        return
    exibir_kpis(filtrado)
    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        grafico_on_time_por_regiao(filtrado)
    with c2:
        grafico_status(filtrado)
    grafico_entregas_por_mes(filtrado)
    c3, c4 = st.columns(2)
    with c3:
        grafico_custo_por_km(filtrado)
    with c4:
        grafico_atraso_por_regiao(filtrado)
    grafico_piores_destinos(filtrado)
    st.divider()
    resumo_interativo(filtrado)
    st.divider()
    st.caption(
        f"Fonte: {origem} — {formatar_numero(len(filtrado))} registros filtrados")


def main():
    st.title("Análise de Entregas — Transportadora Logística")
    st.caption("Dashboard de desempenho operacional: entregas a partir de Vitória/ES (jan/2025 a jul/2026)")
    with st.sidebar:
        escuro = st.toggle("Tema escuro", key="tema_escuro")
        if escuro:
            st.markdown(CSS_TEMA_ESCURO, unsafe_allow_html=True)
    exibir_upload()
    tab_dashboard, tab_editar = st.tabs(["📊 Dashboard", "✏️ Editar dados"])
    with tab_dashboard:
        render_dashboard()
    with tab_editar:
        aba_editar_dados()


if __name__ == "__main__":
    main()
