from dash import Dash, html, dcc, callback, Output, Input
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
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
Uniq_rep_name = df_file['Rep_name']([df_file['Rep_name'].unique()])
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
        html.Div([
        dcc.Graph(id='primeiro_grafico', style={"minWidth": 100}),
        dcc.Graph(id='Rep_data_Frame', style={ "minWidth": 100})
        ], style={"flex": "1", "minWidth": 0, "display": "flex", "flexDirection": "column", "gap": "16px"}),

        html.Div([
            html.H2('Filtros', style={"marginTop": 0}),
            html.Label('Titulo do Dropdown'),
            dcc.Dropdown(
                id='metrica_dropdown',
                value="Total_volume",
                options=["Total_volume", "Ticket _Closed", "Ticket_Transfers", "Ticket_Skips"],
                clearable=False
            ),
            dcc.Dropdown(
                id='rep_dropdown',
                value="Rep_name",
                options= Uniq_rep_name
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
[
Output('primeiro_grafico', 'figure'),
Output('Rep_data_Frame', 'figure')
],
Input("metrica_dropdown", "value"),
Input("rep_dropdown", "value")

 )

# ----------------------- Graph | Chart -----------------------------

def update_g1(metrica_escolhida):
    # 1 Grafco de Volumes ( Pandas )
    if not metrica_escolhida:
        return px.bar(title='Selecione um valor')
    # Pandas
    df_agg = (
        df_file.dropna(subset=["Mes"]).groupby(["Mes"], as_index=False)[metrica_escolhida].sum().sort_values('Mes')
        )
    # 1 Grafico ( Plotly Express )
    fig = px.line(df_agg, x="Mes", y=metrica_escolhida, markers=True, line_shape='spline', text=metrica_escolhida)
    fig.update_traces(texttemplate='%{text:,.0f}',textposition='top center')
    fig.update_layout( xaxis_title='Dias do mes', yaxis_title=metrica_escolhida)


    # 2 Grafico com todos os valores
                                # Tratamento
    cols_metricas = ["Total_volume", "Ticket _Closed", "Ticket_Transfers", "Ticket_Skips", "Production_H","Meeting_H", "Coaching_H","Break_H","Produc_handle_t", "Transf_handle_t", "Skip_handle_t"]

    df_file[cols_metricas] = df_file[cols_metricas].apply(pd.to_numeric, errors="coerce").fillna(0)
    # Grafico Pnadas
    df_rep_name_details = (
        df_file.dropna(subset=["Rep_name"]).groupby("Rep_name", as_index=False)[cols_metricas].sum().sort_values("Rep_name")
        )
    colunas_tabela = ["Rep_name"] + cols_metricas
    valores_celulas = [df_rep_name_details["Rep_name"]] + [
        df_rep_name_details[col].map(lambda v: f"{v:,.0f}") for col in cols_metricas
    ]

    # 2 Grafico ( Plotly Express )
    rowEvenColor = 'lightgrey'
    rowOddColor = 'white'
    cores_header = [
    "#131313",  # Rep_name
    "#3d5aa8",  # Volume
    "#3d5aa8",  # Ticket _Closed
    "#3d5aa8",  # Ticket_Transfers
    "#3d5aa8",  # Ticket_Skips
    "#286933",  # prod_H
    "#286933",  # meet_H
    "#286933",  # coaching_H
    "#286933",  # Break_H
    ] + ["#727422"] * (len(colunas_tabela) - 4)

    valores_celulas_bold = [[f"<b>{v}</b>" for v in coluna] for coluna in valores_celulas]
    alinhamento_colunas = ["left"] + ["center"] * (len(colunas_tabela) - 1)
    
    fig_tabela = go.Figure(data=[go.Table(
        header=dict(
            values= colunas_tabela,
                    fill_color= cores_header,
                    font=dict(color="white", size = 15),
                    align= alinhamento_colunas ),
            cells=dict(
                values= valores_celulas_bold,
                 fill_color = [[rowOddColor,rowEvenColor,rowOddColor, rowEvenColor,rowOddColor, rowEvenColor]*5],
                #fill_color="#d7d7d8",
                font = dict(color = cores_header, size = 14),
                align=["left" , "center"]
                ))
                     ])
    fig_tabela.update_layout(
        title="Detalhes por Representante",
        margin=dict(t=40, b=10, l=0, r=0),
        height=490)

    return fig, fig_tabela

# ------------------------- Runner ---------------------------------------
if __name__ == '__main__':
    app.run(debug=True)
    