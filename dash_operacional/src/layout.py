from dash import dcc, html
from src.config import COL_CLOSED, COL_SKIPS, COL_TOTAL, COL_TRANSF
from src.styles import ESTILO_CARD, ESTILO_PAINEL_FILTROS


def criar_layout(kpis: dict, opcoes_rep: list):
    return html.Div([
        html.H1("Titulo do Dash"),
        html.Div([
            html.Div([
                html.Div("Volume", style={"fontSize": "20px", "color": "#0e0f0f"}),
                html.Div(f"{kpis['volume']:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
            ], style=ESTILO_CARD),
            html.Div([
                html.Div("Closed", style={"fontSize": "20px", "color": "#5a6772"}),
                html.Div(f"{kpis['closed']:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
            ], style=ESTILO_CARD),
            html.Div([
                html.Div("Transfers", style={"fontSize": "14px", "color": "#5a6772"}),
                html.Div(f"{kpis['transfers']:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
            ], style=ESTILO_CARD),
            html.Div([
                html.Div("Skips", style={"fontSize": "14px", "color": "#5a6772"}),
                html.Div(f"{kpis['skips']:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
            ], style=ESTILO_CARD),
        ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginBottom": "20px"}),
        html.Div([
            html.Div([
                dcc.Graph(id="primeiro_grafico", style={"minWidth": 100}),
                dcc.Graph(id="Rep_data_Frame", style={"minWidth": 100}),
            ], style={"flex": "1", "minWidth": 0, "display": "flex", "flexDirection": "column", "gap": "16px"}),
            html.Div([
                html.H2("Filtros", style={"marginTop": 0}),
                html.Label("Titulo do Dropdown"),
                dcc.Dropdown(
                    id="metrica_dropdown",
                    value=COL_TOTAL,
                    options=[COL_TOTAL, COL_CLOSED, COL_TRANSF, COL_SKIPS],
                    clearable=False,
                ),
                html.Label("Rep Names", style={"marginTop": "12px", "display": "block"}),
                dcc.Dropdown(
                    id="rep_dropdown",
                    value="Todos",
                    options=opcoes_rep,
                    clearable=False,
                ),
            ], style=ESTILO_PAINEL_FILTROS),
        ], style={
            "display": "flex",
            "gap": "20px",
            "alignItems": "flex-start",
            "width": "100%",
        }),
    ], style={"padding": "24px", "fontFamily": "Arial, sans-serif"})
