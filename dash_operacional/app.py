from pathlib import Path
from dash import Dash
from src.callbacks import registrar_callbacks
from src.data_loader import carregar_dados
from src.layout import criar_layout

BASE_DIR = Path(__file__).resolve().parent

df_file, kpis, opcoes_rep = carregar_dados(BASE_DIR)

app = Dash(__name__)
app.layout = criar_layout(kpis, opcoes_rep)
registrar_callbacks(app, df_file)

if __name__ == "__main__":
    app.run(debug=True)
