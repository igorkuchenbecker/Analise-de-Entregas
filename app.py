import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from etl.normalizar_excel import preparar_dados_excel

RAIZ = Path(__file__).resolve().parent
PASTA_DADOS = RAIZ / "dados"

ORDEM_REGIOES = ["Sudeste", "Sul", "Centro-Oeste", "Nordeste", "Norte"]
ORDEM_VEICULOS = ["Van", "Caminhão Leve", "Caminhão Pesado", "Carreta"]
ORDEM_STATUS = ["Entregue no prazo", "Entregue com atraso", "Em trânsito",
                "Cancelado", "Devolvido"]
CORES = {"Entregue no prazo": "#16a34a", "Entregue com atraso": "#dc2626",
         "Em trânsito": "#2563eb", "Cancelado": "#6b7280", "Devolvido": "#d97706"}
STATUS_ENTREGUES = {"Entregue no prazo", "Entregue com atraso"}

CSS_ANIMACOES = """
<style>
[data-testid="stPlotlyChart"] {
    border-radius: 12px;
    overflow: visible;
    transition: transform 0.35s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.35s ease,
                filter 0.35s ease;
    will-change: transform;
}
[data-testid="stPlotlyChart"]:hover {
    transform: scale(1.035);
    box-shadow: 0 10px 40px rgba(37, 99, 235, 0.35);
    filter: brightness(1.08) saturate(1.25);
    z-index: 20;
}
</style>
"""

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
[data-testid="stMultiSelect"] [data-rac] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
    color: #fafafa !important;
}
[data-testid="stMultiSelect"] [data-rac]:hover,
[data-testid="stMultiSelect"] [data-rac]:focus-within {
    background-color: #16181d !important;
    border-color: #2563eb !important;
}
[data-rac][role="listbox"] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
    color: #fafafa !important;
}
[data-rac][role="listbox"] [role="option"] {
    background-color: transparent !important;
    color: #fafafa !important;
}
[data-rac][role="listbox"] [role="option"]:hover,
[data-rac][role="listbox"] [role="option"][data-focused="true"] {
    background-color: #2563eb !important;
    color: #ffffff !important;
}
[data-testid="stDateInput"] [data-baseweb="input"] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
    color: #fafafa !important;
}
[data-testid="stFileUploader"] [data-testid="stWidgetLabel"] p { color: #cbd5e1 !important; }
[data-testid="stFileUploaderDropzone"] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
}
[data-testid="stFileUploaderDropzone"] * { color: #fafafa !important; }
[data-testid="stDataEditor"] { background-color: #16181d !important; }
[data-testid="stDataEditor"] [data-testid="stElementContainer"],
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #16181d !important;
    border-color: #3f3f46 !important;
}
[data-testid="stExpanderDetails"] {
    background-color: #0e1117 !important;
}
[data-testid="stExpanderDetails"] p,
[data-testid="stExpanderDetails"] [data-testid="stCaptionContainer"] p {
    color: #fafafa !important;
}
[data-testid="stDataFrame"] {
    background-color: #16181d !important;
}
[data-testid="stElementToolbar"] {
    background-color: #16181d !important;
}
[data-testid="stElementToolbarButtonContainer"] {
    background-color: #16181d !important;
}
[data-testid="stElementToolbarButtonContainer"] * {
    color: #fafafa !important;
}
[data-testid="stTabs"] [data-baseweb="tab-list"] { border-bottom-color: #3f3f46 !important; }
</style>
"""

st.set_page_config(page_title="Análise de Entregas", layout="wide")


def procurar_planilha():
    arquivos = list(PASTA_DADOS.glob("*.xlsx")) + list(PASTA_DADOS.glob("*.xls"))
    if not arquivos:
        return None
    return max(arquivos, key=lambda p: p.stat().st_mtime)


@st.cache_data(show_spinner=False)
def carregar_planilha(caminho, mtime):
    df = pd.read_excel(caminho)
    return preparar_dados_excel(df)


@st.cache_data(show_spinner=False)
def carregar_planilha_upload(conteudo, nome):
    df = pd.read_excel(io.BytesIO(conteudo))
    return preparar_dados_excel(df)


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


def configurar_figura(fig, titulo=None, altura=380):
    if titulo:
        fig.update_layout(title=titulo)
    fig.update_layout(height=altura, hovermode=False,
                      margin=dict(l=10, r=10, t=50, b=30),
                      title_font_size=16)
    fig.for_each_trace(lambda t: t.update(hoverinfo="skip", hovertemplate=None))
    aplicar_tema(fig)
    return fig


def categorias(df, coluna, ordem):
    presentes = df[coluna].dropna().unique()
    return [c for c in ordem if c in presentes] + sorted(set(presentes) - set(ordem))


def formatar_reais(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_numero(valor):
    return f"{valor:,.0f}".replace(",", ".")


def montar_filtros(df):
    with st.sidebar:
        st.header("Filtros")
        regioes = veiculos = status = None
        if "regiao" in df.columns:
            opcoes = categorias(df, "regiao", ORDEM_REGIOES)
            regioes = st.multiselect("Regiões", opcoes, default=opcoes)
        if "tipo_veiculo" in df.columns:
            opcoes = categorias(df, "tipo_veiculo", ORDEM_VEICULOS)
            veiculos = st.multiselect("Tipos de veículo", opcoes, default=opcoes)
        if "status" in df.columns:
            opcoes = categorias(df, "status", ORDEM_STATUS)
            status = st.multiselect("Status", opcoes, default=opcoes)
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
    filtro = (df["data_saida"].dt.date >= inicio) & (df["data_saida"].dt.date <= fim)
    if regioes is not None:
        filtro &= df["regiao"].isin(regioes)
    if veiculos is not None:
        filtro &= df["tipo_veiculo"].isin(veiculos)
    if status is not None:
        filtro &= df["status"].isin(status)
    return df[filtro]


def exibir_kpis(df):
    kpis = [("Total de entregas", formatar_numero(len(df)))]
    if "status" in df.columns:
        entregues = df[df["status"].isin(STATUS_ENTREGUES)]
        if len(entregues):
            kpis.append(("Taxa no prazo",
                         f"{entregues['entregue_no_prazo'].mean() * 100:.1f}%"))
    if "custo_total" in df.columns:
        kpis.append(("Custo total", formatar_reais(df["custo_total"].sum())))
    if "dias_atraso" in df.columns:
        atrasadas = df[df["dias_atraso"] > 0]
        if len(atrasadas):
            kpis.append(("Atraso médio",
                         f"{atrasadas['dias_atraso'].mean():.1f} dias"))
    colunas = st.columns(len(kpis))
    for coluna, (rotulo, valor) in zip(colunas, kpis):
        coluna.metric(rotulo, valor)


def grafico_on_time_por_regiao(df):
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    taxa = entregues.groupby("regiao")["entregue_no_prazo"].mean() * 100
    taxa = taxa.sort_values()
    fig = px.bar(taxa, color_discrete_sequence=["#2563eb"],
                 labels={"value": "Taxa no prazo (%)", "regiao": "Região"})
    fig.update_traces(text=[f"{v:.1f}%" for v in taxa.values], textposition="outside")
    fig.update_yaxes(title="Taxa no prazo (%)", range=[0, 100])
    fig.update_xaxes(title="Região")
    fig.update_layout(showlegend=False)
    configurar_figura(fig, "Taxa de entrega no prazo por região")
    st.plotly_chart(fig, width="stretch")


def grafico_status(df):
    contagem = df["status"].value_counts().sort_values(ascending=False)
    fig = px.pie(values=contagem.values, names=contagem.index, color=contagem.index,
                 color_discrete_map=CORES, title="Composição do status")
    fig.update_traces(textinfo="percent+label", textfont_color="white")
    configurar_figura(fig)
    st.plotly_chart(fig, width="stretch")


def grafico_entregas_por_mes(df):
    por_mes = df["mes_saida"].value_counts().sort_index()
    fig = px.line(x=por_mes.index, y=por_mes.values, markers=True,
                  color_discrete_sequence=["#2563eb"],
                  labels={"x": "Mês", "y": "Entregas"})
    fig.add_bar(x=por_mes.index, y=por_mes.values,
                marker_color="rgba(37, 99, 235, 0.18)")
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Mês")
    fig.update_yaxes(title="Entregas")
    configurar_figura(fig, "Volume de entregas por mês")
    st.plotly_chart(fig, width="stretch")


def grafico_custo_por_km(df):
    if "custo_total" not in df.columns or "distancia_km" not in df.columns:
        st.info("Sem dados de custo no filtro atual.")
        return
    custo = (df["custo_total"] / df["distancia_km"]).groupby(df["tipo_veiculo"]).mean()
    custo = custo.sort_values()
    fig = px.bar(custo, color_discrete_sequence=["#16a34a"],
                 labels={"value": "R$ por km", "tipo_veiculo": "Veículo"})
    fig.update_traces(text=[f"R$ {v:.2f}" for v in custo.values],
                      textposition="outside")
    fig.update_yaxes(title="R$ por km")
    fig.update_xaxes(title="Veículo")
    configurar_figura(fig, "Custo médio por km rodado")
    st.plotly_chart(fig, width="stretch")


def grafico_atraso_por_regiao(df):
    if "dias_atraso" not in df.columns:
        st.info("Sem dados de atraso no filtro atual.")
        return
    atrasadas = df[df["status"] == "Entregue com atraso"]
    if atrasadas.empty:
        st.info("Sem entregas com atraso no filtro atual.")
        return
    fig = px.box(atrasadas, x="regiao", y="dias_atraso",
                 color="regiao", color_discrete_sequence=px.colors.qualitative.Set2,
                 labels={"regiao": "Região", "dias_atraso": "Dias de atraso"})
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title="Região")
    fig.update_yaxes(title="Dias de atraso")
    configurar_figura(fig, "Dias de atraso por região")
    st.plotly_chart(fig, width="stretch")


def grafico_piores_destinos(df):
    entregues = df[df["status"].isin(STATUS_ENTREGUES)]
    piores = entregues.groupby("destino")["entregue_no_prazo"].mean().nsmallest(8) * 100
    fig = px.bar(piores, orientation="h", color_discrete_sequence=["#dc2626"],
                 labels={"value": "Taxa no prazo (%)", "destino": "Destino"})
    fig.update_traces(text=[f"{v:.1f}%" for v in piores.values],
                      textposition="outside")
    fig.update_xaxes(title="Taxa no prazo (%)", range=[0, 100])
    fig.update_yaxes(title="Destino")
    fig.update_layout(showlegend=False)
    configurar_figura(fig, "Piores destinos em pontualidade")
    st.plotly_chart(fig, width="stretch")


def render_graficos(df):
    com_status = "status" in df.columns
    graficos = []
    if com_status and "regiao" in df.columns:
        graficos.append(grafico_on_time_por_regiao)
    if com_status:
        graficos.append(grafico_status)
    graficos.append(grafico_entregas_por_mes)
    if "custo_total" in df.columns and "distancia_km" in df.columns:
        graficos.append(grafico_custo_por_km)
    if com_status and "dias_atraso" in df.columns and "regiao" in df.columns:
        graficos.append(grafico_atraso_por_regiao)
    if com_status and "destino" in df.columns:
        graficos.append(grafico_piores_destinos)
    for i in range(0, len(graficos), 2):
        colunas = st.columns(2)
        with colunas[0]:
            graficos[i](df)
        if i + 1 < len(graficos):
            with colunas[1]:
                graficos[i + 1](df)


def resumo_interativo(df):
    st.subheader("Leitura rápida")
    itens = []
    if "status" in df.columns:
        entregues = df[df["status"].isin(STATUS_ENTREGUES)]
        if not entregues.empty:
            taxa = entregues["entregue_no_prazo"].mean() * 100
            if "regiao" in entregues.columns:
                media = entregues.groupby("regiao")["entregue_no_prazo"].mean()
                itens.append(
                    f"- Taxa no prazo no filtro atual: **{taxa:.1f}%**"
                    f" (melhor: {media.idxmax()}, pior: {media.idxmin()})")
            else:
                itens.append(f"- Taxa no prazo no filtro atual: **{taxa:.1f}%**")
        if "dias_atraso" in df.columns:
            atrasadas = df[df["dias_atraso"] > 0]
            if len(atrasadas):
                itens.append(
                    f"- Atraso médio das entregas com atraso: **{atrasadas['dias_atraso'].mean():.1f} dias**")
        if "data_prevista" in df.columns:
            transito_vencido = df[
                (df["status"] == "Em trânsito")
                & (df["data_prevista"] < pd.Timestamp.today())
            ]
            itens.append(
                f"- Em trânsito com previsão vencida: **{len(transito_vencido)}** entregas")
    if not itens:
        itens.append("- Nenhuma análise textual disponível para os dados fornecidos.")
    st.markdown("\n".join(itens))


def painel_interpretacao(detalhes, avisos, nome_arquivo):
    with st.expander("Como a planilha foi interpretada"):
        st.caption(f"Arquivo: **{nome_arquivo}**")
        if avisos:
            for aviso in avisos:
                st.warning(aviso)
        linhas = [[papel, info["coluna"], info["origem"],
                   f"{info['confianca']:.2f}"]
                  for papel, info in detalhes.items()]
        st.dataframe(
            pd.DataFrame(linhas,
                         columns=["Campo detectado", "Coluna na planilha",
                                  "Detecção", "Confiança"]),
            width="stretch", hide_index=True)


def main():
    st.title("Análise de Entregas — Transportadora Logística")
    st.caption("Dashboard de desempenho operacional gerado a partir de uma "
               "planilha Excel.")
    st.markdown(CSS_ANIMACOES, unsafe_allow_html=True)
    with st.sidebar:
        escuro = st.toggle("Tema escuro", key="tema_escuro")
        if escuro:
            st.markdown(CSS_TEMA_ESCURO, unsafe_allow_html=True)
        upload = st.file_uploader(
            "Planilha Excel (.xlsx)",
            type=["xlsx", "xls"],
            key="upload_planilha",
            help="Use a sua própria planilha — ela substitui a base da pasta dados/.")

    if upload is not None:
        df, avisos, faltando, detalhes = carregar_planilha_upload(
            upload.getvalue(), upload.name)
        nome_fonte = upload.name
    else:
        arquivo = procurar_planilha()
        if arquivo is None:
            st.info("Nenhuma planilha encontrada na pasta dados/.")
            st.write(f"Coloque um arquivo **.xlsx** em `{PASTA_DADOS}` "
                     "ou envie pelo upload na barra lateral.")
            return
        df, avisos, faltando, detalhes = carregar_planilha(
            str(arquivo), arquivo.stat().st_mtime)
        nome_fonte = arquivo.name
    if df is None:
        st.error("Não foi possível interpretar a planilha.")
        st.write("Campos essenciais ausentes: " + ", ".join(faltando))
        return
    painel_interpretacao(detalhes, avisos, nome_fonte)
    st.divider()
    filtrado = montar_filtros(df)
    if filtrado.empty:
        st.warning("Nenhum registro para os filtros selecionados.")
        return
    exibir_kpis(filtrado)
    st.divider()
    render_graficos(filtrado)
    st.divider()
    resumo_interativo(filtrado)
    st.divider()
    st.caption(
        f"Fonte: {nome_fonte} — {formatar_numero(len(filtrado))} registros "
        f"filtrados de {formatar_numero(len(df))}")


if __name__ == "__main__":
    main()
