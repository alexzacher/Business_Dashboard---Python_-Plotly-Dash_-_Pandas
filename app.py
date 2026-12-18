from dash import Dash, html, dcc, callback, Output, Input
import pandas as pd
import plotly.express as px
import numpy as np

#Leitura do Arquivo.
df_file = pd.read_excel("base_operacional_irlanda_2027-v3.xlsx", sheet_name='Base_Dados')

# -----------------------------------  Date ----------------------------------------------
#Tratamento de DATA.
df_file['Data'] = pd.to_datetime(df_file['Data'])

# 2. Coluna de Mês (.dt)
df_file["Mes"] = df_file["Data"].dt.to_period("M").dt.to_timestamp()
# 3. Coluna week_end
df_file["week_end"] = df_file["Data"].dt.to_period("W-SAT").dt.end_time.dt.normalize()
# 4. Dia da semana em string (ex.: "Monday", "Tuesday"...)
df_file["Dia_Semana"] = df_file["Data"].dt.day_name()

# -----------------------------------  Layout ----------------------------------------------
app = Dash(__name__)
app.layout = html.Div([
    html.H1('Titulo do Dash'),
    html.Div([
        html.Label('Titulo do Dropdown'),
        dcc.Dropdown(
            id='metrica_dropdown',
            value='Volume',
            options=["Volume", "Transfers", "Skips" ],
            clearable=False
        )
    ]),
    dcc.Graph(id='oi')
])

@callback(
Output('oi', 'figure'),
Input("metrica_dropdown", "value")
 )



def update_g1(metrica_escolhida):
    if not metrica_escolhida:
        return px.bar(title='Selecione um valor')
    #Data frame
    df_agg = (
        df_file.dropna(subset=["county_IE"]).groupby("county_IE", as_index=False)[metrica_escolhida].sum().sort_values(metrica_escolhida, ascending=False)
        )
    #Qual grafico usar para o data frame
    fig = px.bar(df_agg, x='county_IE', y= metrica_escolhida, title=metrica_escolhida)
    fig.update_layout(xaxis_title='Condado', yaxis_title=metrica_escolhida)

    return fig

if __name__ == '__main__':
    app.run(debug=True)