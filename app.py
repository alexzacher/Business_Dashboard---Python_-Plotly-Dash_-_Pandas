from dash import Dash, html, dcc, callback, Output, Input
import pandas as pd
import plotly.express as px
import numpy as np

# ----------------------------------- Leitura do Arquivo ---------------------------------
df_file = pd.read_excel("base_operacional_irlanda_2027-v3.xlsx", sheet_name='Base_Dados')

# -----------------------------  Data processing ------------------------------
# 1. Tratamento de DATE.
df_file['Date'] = pd.to_datetime(df_file['Date'])
# 2. Coluna de Mês (.dt)
df_file["Mes"] = df_file["Date"].dt.to_period("M").dt.to_timestamp()
# 3. Coluna week_end
df_file["week_end"] = df_file["Date"].dt.to_period("W-SAT").dt.end_time.dt.normalize()
# 4. Dia da semana em string (ex.: "Monday", "Tuesday"...)
df_file["Dia_Semana"] = df_file["Date"].dt.day_name()

# Tratamento dos valores [ Ticket _Closed, Ticket_Transfers, Ticket_Skips]
for_closed = 'Ticket _Closed'
for_transf = "Ticket_Transfers"
for_skips = "Ticket_Skips"

for x in [for_closed, for_transf, for_skips]:
    df_file[x] = pd.to_numeric(df_file[x], errors="coerce" ).fillna(0)
df_file['Total_volume'] = df_file[for_closed] + df_file[for_transf] + df_file[for_skips]    
        # Summing them
Total_Closed = df_file[for_closed].sum()
Total_Transfers = df_file[for_transf].sum()
Total_Skips = df_file[for_skips].sum()
Total_volume = df_file["Total_volume"].sum()



# -------------------------------  Layout STYLEs -------------------------------
estilo_card = {
    "flex": "1",
    "minWidth": "180px",
    "backgroundColor": "#eeeeee",
    "border": "1px solid #d9e2ec",
    "borderRadius": "10px",
    "padding": "18px",
    "textAlign": "center",
    "boxShadow": "0 2px 6px rgba(15, 23, 42, 30%)"
}
estilo_painel_filtros = {
    "flex": "0 0 280px",          # largura fixa de 280px, sem encolher nem esticar
    "backgroundColor": "#ffffff",
    "border": "1px solid #d9e2ec",
    "borderRadius": "10px",
    "padding": "18px",
    "boxShadow": "0 2px 6px rgba(15, 23, 42, 0.15)",
    "position": "sticky",         # fica parado no lado direito ao rolar
    "top": "24px",
}
# -----------------------------------  Layout ----------------------------------------------
app = Dash(__name__)
app.layout = html.Div([
    html.H1('Titulo do Dash'),
    html.Div([
        html.Div([
            html.Div("Volume", style={"fontSize": "20px", "color": "#0e0f0f"}),
            html.Div(f"{Total_volume:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),

        html.Div([
            html.Div("Closed", style={"fontSize": "20px", "color": "#5a6772"}),
            html.Div(f"{Total_Closed:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),

        html.Div([
            html.Div("Transfers", style={"fontSize": "14px", "color": "#5a6772"}),
            html.Div(f"{Total_Transfers:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),

        html.Div([
            html.Div("Skips", style={"fontSize": "14px", "color": "#5a6772"}),
            html.Div(f"{Total_Skips:,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),
    ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginBottom": "20px"}),

    # Linha com gráfico à esquerda e painel de filtros à direita
    html.Div([
        dcc.Graph(
            id='primeiro_grafico',
            style={"flex": "1", "minWidth": 0},
        ),
        html.Div([
            html.H2('Filtros', style={"marginTop": 0}),
            html.Label('Titulo do Dropdown'),
            dcc.Dropdown(
                id='metrica_dropdown',
                value="Total_volume",
                options=["Total_volume", "Ticket _Closed", "Ticket_Transfers", "Ticket_Skips"],
                clearable=False
            )
        ], style=estilo_painel_filtros),
    ], style={
        "display": "flex",
        "gap": "20px",
        "alignItems": "flex-start",
        "width": "100%",
    }),
], style={"padding": "24px", "fontFamily": "Arial, sans-serif"})

# ----------------------------- Callback | Def --------------------------------
@callback(
Output('primeiro_grafico', 'figure'),
Input("metrica_dropdown", "value")
 )


def update_g1(metrica_escolhida):
    if not metrica_escolhida:
        return px.bar(title='Selecione um valor')
    #Data frame O IMPORTANTE
    df_agg = (
        df_file.dropna(subset=["Mes"]).groupby(["Mes"], as_index=False)[metrica_escolhida].sum().sort_values('Mes')
        )

    
# ----------------------- Graph | Chart -----------------------------

    fig = px.line(df_agg, x="Mes", y=metrica_escolhida, markers=True, line_shape='spline', text=metrica_escolhida)
    
    fig.update_traces(texttemplate='%{text:,.0f}',textposition='top center')
    fig.update_layout( xaxis_title='Dias do mes', yaxis_title=metrica_escolhida)
    return fig



# ------------------------- Runner ---------------------------------------
if __name__ == '__main__':
    app.run(debug=True)
    