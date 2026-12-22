from dash import Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go
from src.config import COLS_METRICAS, CORES_HEADER_TABELA


def registrar_callbacks(app, df_file):
    @callback(
        [
            Output("primeiro_grafico", "figure"),
            Output("Rep_data_Frame", "figure"),
        ],
        [
            Input("metrica_dropdown", "value"),
            Input("rep_dropdown", "value"),
        ],
    )
    def update_g1(metrica_escolhida, rep_escolhido):
        if not metrica_escolhida:
            vazio = go.Figure().update_layout(title="Selecione um valor")
            return vazio, vazio

        df_base = df_file.dropna(subset=["Rep_name"]).copy()
        if rep_escolhido and rep_escolhido != "Todos":
            df_base = df_base[df_base["Rep_name"] == rep_escolhido]

        df_agg = (
            df_base.dropna(subset=["Mes"])
            .groupby(["Mes"], as_index=False)[metrica_escolhida]
            .sum()
            .sort_values("Mes")
        )

        fig = px.line(
            df_agg,
            x="Mes",
            y=metrica_escolhida,
            markers=True,
            line_shape="spline",
            text=metrica_escolhida,
        )
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="top center")
        fig.update_layout(xaxis_title="Dias do mes", yaxis_title=metrica_escolhida)

        df_rep_name_details = (
            df_base.groupby("Rep_name", as_index=False)[COLS_METRICAS]
            .sum()
            .sort_values("Rep_name")
        )

        colunas_tabela = ["Rep_name"] + COLS_METRICAS
        valores_celulas = [df_rep_name_details["Rep_name"]] + [
            df_rep_name_details[col].map(lambda v: f"{v:,.0f}") for col in COLS_METRICAS
        ]

        row_even = "lightgrey"
        row_odd = "white"
        n_rows = max(len(df_rep_name_details), 1)
        cores_linhas = [row_odd if i % 2 == 0 else row_even for i in range(n_rows)]
        alinhamento_colunas = ["left"] + ["center"] * (len(colunas_tabela) - 1)
        valores_celulas_bold = [[f"<b>{v}</b>" for v in coluna] for coluna in valores_celulas]

        fig_tabela = go.Figure(data=[go.Table(
            header=dict(
                values=[f"<b>{c}</b>" for c in colunas_tabela],
                fill_color=CORES_HEADER_TABELA,
                font=dict(color="white", size=15),
                align=alinhamento_colunas,
            ),
            cells=dict(
                values=valores_celulas_bold,
                fill_color=[cores_linhas] * len(colunas_tabela),
                font=dict(color="#111827", size=14),
                align=alinhamento_colunas,
                height=32,
            ),
        )])
        fig_tabela.update_layout(
            title="Detalhes por Representante",
            margin=dict(t=40, b=10, l=0, r=0),
            height=490,
        )

        return fig, fig_tabela
