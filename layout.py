from dash import Dash, Input, Output, callback, dcc, html
import plotly.express as px

# 1. Instância do app
app = Dash(__name__)

# 2. Layout: cabeçalho + barra de filtros + área do gráfico
app.layout = html.Div(
    [
        html.H1(children="Business Dashboard"),
        # Contêiner de filtro: agrupa rótulo e controle para estilizar junto
        html.Div(
            [
                html.Label("Filtro principal:"),
                dcc.Dropdown(
                    id="metrica-dropdown",  # Referenciado pelo Input do callback
                    options=["Volume", "Transfers", "Skips"],
                    value="Volume",
                    clearable=False,  # Impede deixar o valor em None por acidente
                ),
            ],
            style={"width": "320px", "marginBottom": "16px"},
                ),
        dcc.Graph(
            id="oi",  # Referenciado pelo Output do callback
            config={"displaylogo": False},  # Limpa o logo do Plotly na barra superior
        ),
    ],
    style={"padding": "24px"},
)


# 3. Callback: liga o filtro (Input) ao gráfico (Output)
@callback(
    Output("oi", "figure"),# Output('oi', 'figure') diz QUAL propriedade de QUAL componente será atualizada (a figura do gráfico 'oi').
    Input("metrica-dropdown", "value"), # ele observa o 'value' do dropdown e dispara a função quando muda (e na carga inicial).
)
def update_g1(metrica_escolhida): # O parâmetro da função recebe o valor atual do Input
    # Guarda simples: garante um fallback caso o callback receba valor vazio
    if not metrica_escolhida:
        return px.bar(title="Selecione um filtro para visualizar")

    # Aqui entra sua agregação no DataFrame (ex.: groupby por Mes ou Team_group)
    fig = px.bar(x=["Equipe A", "Equipe B"], y=[10, 20], title=metrica_escolhida)
    fig.update_layout(xaxis_title="Categoria", yaxis_title=metrica_escolhida)
    return fig # O retorno vai direto para Output('oi', 'figure').


# 4. Execução local
if __name__ == "__main__":
    app.run(debug=True)