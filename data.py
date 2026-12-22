from dash import Dash, html, dcc, callback, Output, Input
import hashlib
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import unicodedata

# ----------------------------------- Leitura do Arquivo ---------------------------------
df_file = pd.read_excel("base_operacional_irlanda_2027-v3.xlsx", sheet_name="Base_Dados")

# -----------------------------  Data processing ------------------------------
df_file["Date"] = pd.to_datetime(df_file["Date"], errors="coerce")
df_file["Mes"] = df_file["Date"].dt.to_period("M").dt.to_timestamp()
df_file["week_end"] = df_file["Date"].dt.to_period("W-SAT").dt.end_time.dt.normalize()
df_file["Dia_Semana"] = df_file["Date"].dt.day_name()

for_closed = "Ticket _Closed"
for_transf = "Ticket_Transfers"
for_skips = "Ticket_Skips"

for x in [for_closed, for_transf, for_skips]:
    df_file[x] = pd.to_numeric(df_file[x], errors="coerce").fillna(0)

df_file["Total_volume"] = df_file[for_closed] + df_file[for_transf] + df_file[for_skips]

cols_metricas = [
    "Total_volume", "Ticket _Closed", "Ticket_Transfers", "Ticket_Skips",
    "Production_H", "Meeting_H", "Coaching_H", "Break_H",
    "Produc_handle_t", "Transf_handle_t", "Skip_handle_t",
]
for col in cols_metricas:
    if col in df_file.columns:
        df_file[col] = pd.to_numeric(df_file[col], errors="coerce").fillna(0)
    else:
        df_file[col] = 0

col_map = {c.strip().lower(): c for c in df_file.columns}

def resolver_coluna(nome_esperado):
    return col_map.get(nome_esperado.strip().lower())

def opcoes_filtro(coluna):
    real = resolver_coluna(coluna)
    if not real:
        return ["Todos"]
    serie = df_file[real].dropna().astype(str).str.strip()
    serie = serie[serie != ""]
    valores = sorted(serie.unique().tolist())
    return ["Todos"] + valores

opcoes_rep = opcoes_filtro("Rep_name")
opcoes_county = opcoes_filtro("county_IE")
opcoes_city = opcoes_filtro("town_IE")
opcoes_queue = opcoes_filtro("queue")

data_min = df_file["Date"].min()
data_max = df_file["Date"].max()

opcoes_time = [
    {"label": "Mensal (Mês)", "value": "Mes"},
    {"label": "Semanal (Week End)", "value": "week_end"},
    {"label": "Dia da Semana", "value": "Dia_Semana"},
]

# ------------------------------- Coordenadas (town_IE) -------------------------------
def _normalizar_town(nome):
    texto = unicodedata.normalize("NFKD", str(nome))
    texto = "".join(ch for ch in texto if not unicodedata.combining(ch))
    return " ".join(texto.lower().replace(",", " ").split())

COORDENADAS_IE = {
    "abbeyfeale": (52.3833, -9.3000),
    "arklow": (52.7928, -6.1422),
    "ardee": (53.8625, -6.5403),
    "athenry": (53.2975, -8.7444),
    "athlone": (53.4239, -7.9407),
    "athy": (52.9917, -6.9819),
    "ballina": (54.1158, -9.1556),
    "ballinasloe": (53.3275, -8.2178),
    "ballybay": (54.1250, -6.9028),
    "ballymote": (54.0850, -8.5175),
    "ballyshannon": (54.5014, -8.1878),
    "blessington": (53.1700, -6.5333),
    "bray": (53.2009, -6.1110),
    "buncrana": (55.1333, -7.4500),
    "bundoran": (54.4778, -8.2806),
    "callan": (52.5458, -7.3944),
    "carlow": (52.8408, -6.9261),
    "castlecomer": (52.8056, -7.2111),
    "charleville": (52.3553, -8.6837),
    "clonmel": (52.3550, -7.7039),
    "clones": (54.1786, -7.2325),
    "cootehill": (54.0722, -7.0806),
    "cork": (51.8985, -8.4756),
    "drogheda": (53.7179, -6.3561),
    "dun laoghaire": (53.2940, -6.1359),
    "dundalk": (54.0000, -6.4000),
    "dungarvan": (52.0889, -7.6250),
    "dunleer": (53.8333, -6.3958),
    "ennis": (52.8436, -8.9864),
    "ennistymon": (52.9389, -9.2944),
    "galway": (53.2707, -9.0568),
    "galway city": (53.2707, -9.0568),
    "gorey": (52.6747, -6.2925),
    "greystones": (53.1408, -6.0631),
    "kells": (53.7250, -6.8792),
    "kilbeggan": (53.3681, -7.5000),
    "kilkee": (52.6792, -9.6444),
    "kilkenny": (52.6541, -7.2448),
    "killarney": (52.0599, -9.5044),
    "kilmallock": (52.4000, -8.5750),
    "kilrush": (52.6389, -9.4861),
    "kinnegad": (53.4556, -7.1056),
    "lanesborough": (53.6722, -7.9917),
    "letterkenny": (54.9566, -7.7204),
    "limerick": (52.6638, -8.6267),
    "limerick city": (52.6638, -8.6267),
    "listowel": (52.4458, -9.4847),
    "loughrea": (53.1969, -8.5667),
    "mallow": (52.1358, -8.6417),
    "mullingar": (53.5245, -7.3381),
    "naas": (53.2158, -6.6669),
    "navan": (53.6528, -6.6814),
    "nenagh": (52.8619, -8.1967),
    "newbridge": (53.1817, -6.7969),
    "rathkeale": (52.5250, -8.9361),
    "sligo": (54.2667, -8.4833),
    "sligo town": (54.2667, -8.4833),
    "strandhill": (54.2722, -8.5972),
    "swords": (53.4597, -6.2181),
    "tallaght": (53.2878, -6.3731),
    "tipperary town": (52.4733, -8.1583),
    "tralee": (52.2713, -9.6999),
    "tuam": (53.5167, -8.8500),
    "tullamore": (53.2739, -7.4945),
    "tullow": (52.7972, -6.7361),
    "waterford": (52.2593, -7.1101),
    "westport": (53.8000, -9.5167),
    "wexford": (52.3383, -6.4617),
    "wicklow town": (52.9750, -6.0444),
}

def obter_lat_lon(town_nome):
    chave = _normalizar_town(town_nome)
    if chave in COORDENADAS_IE:
        return COORDENADAS_IE[chave], True
    return (None, None), False

# -------------------------------  Layout STYLEs -------------------------------
estilo_card = {
    "flex": "1",
    "minWidth": "180px",
    "backgroundColor": "#eeeeee",
    "border": "1px solid #d9e2ec",
    "borderRadius": "10px",
    "padding": "18px",
    "textAlign": "center",
    "boxShadow": "0 2px 6px rgba(15, 23, 42, 0.4)",
}

estilo_painel_filtros = {
    "flex": "0 0 280px",
    "backgroundColor": "#ffffff",
    "border": "1px solid #d9e2ec",
    "borderRadius": "10px",
    "padding": "18px",
    "boxShadow": "0 2px 6px rgba(15, 23, 42, 0.15)",
    "position": "sticky",
    "top": "24px",
    "display": "flex",
    "flexDirection": "column",
    "gap": "8px",
}

estilo_grafico_card = {
    "minWidth": 100,
    "borderRadius": "10px",
    "overflow": "hidden",
    "border": "1px solid #cbd5e1",
    "boxShadow": "0 4px 12px rgba(15, 23, 42, 0.22)",
}

estilo_tab = {
    "backgroundColor": "#154370",
    "color": "#e2e8f0",
    "border": "1px solid rgba(255,255,255,0.22)",
    "padding": "10px 18px",
    "fontWeight": "600",
    "borderRadius": "8px 8px 0 0",
}

estilo_tab_ativa = {
    "backgroundColor": "#ffffff",
    "color": "#0f172a",
    "border": "1px solid #ffffff",
    "padding": "10px 18px",
    "fontWeight": "700",
    "borderRadius": "8px 8px 0 0",
}
# -----------------------------------  Layout ----------------------------------------------
app = Dash(__name__)
app.layout = html.Div([
    html.Div([
        html.H1("Operation Ireland — Showcase Dash - by ( Alexandre Zacher )", style={"color": "#ffffff", "marginTop": 0, "marginBottom": "4px"}),
        html.Div(
            "Executive view synchronized by filters • Tab 1: Performance & Table • Tab 2: Satellite Map (town_IE)",
            style={"color": "#dbeafe", "fontSize": "14px", "marginBottom": "14px"},
        ),
    ]),

    # KPI Cards dinâmicos
    html.Div(id="kpi_cards", style={
        "display": "flex",
        "gap": "16px",
        "flexWrap": "wrap",
        "marginBottom": "18px",
    }),

    html.Div([
        # Coluna principal com Tabs
        html.Div([
            dcc.Tabs(
                id="tabs_principais",
                value="tab_visao",
                children=[
                    dcc.Tab(label="Visão Geral & Tabela", value="tab_visao", style=estilo_tab, selected_style=estilo_tab_ativa),
                    dcc.Tab(label="Mapa Irlanda (town_IE)", value="tab_mapa", style=estilo_tab, selected_style=estilo_tab_ativa),
                ],
                style={"marginBottom": "12px"},
            ),
            html.Div(id="conteudo_tab", style={"display": "flex", "flexDirection": "column", "gap": "16px"}),
        ], style={"flex": "1", "minWidth": 0}),

        # Painel lateral de filtros (compartilhado entre as abas)
        html.Div([
            html.H2("Filtros", style={"marginTop": 0}),
            html.Label("Métrica", style={"fontWeight": "bold"}),
            dcc.Dropdown(
                id="metrica_dropdown",
                value="Total_volume",
                options=["Total_volume", "Ticket _Closed", "Ticket_Transfers", "Ticket_Skips"],
                clearable=False,
            ),
            html.Label("Rep Names", style={"fontWeight": "bold", "marginTop": "8px", "display": "block"}),
            dcc.Dropdown(
                id="rep_dropdown",
                value="Todos",
                options=opcoes_rep,
                clearable=False,
            ),
            html.Label("Date Range (Início / Fim)", style={"fontWeight": "bold", "marginTop": "8px"}),
            dcc.DatePickerRange(
                id="date_range_picker",
                min_date_allowed=data_min,
                max_date_allowed=data_max,
                start_date=data_min,
                end_date=data_max,
                display_format="YYYY-MM-DD",
                style={"width": "100%"},
            ),
            html.Label("Time (Agrupamento)", style={"fontWeight": "bold", "marginTop": "8px"}),
            dcc.Dropdown(
                id="time_dropdown",
                value="Mes",
                options=opcoes_time,
                clearable=False,
            ),
            html.Label("County", style={"fontWeight": "bold", "marginTop": "8px"}),
            dcc.Dropdown(
                id="county_dropdown",
                value="Todos",
                options=opcoes_county,
                clearable=False,
            ),
            html.Label("City (town_IE)", style={"fontWeight": "bold", "marginTop": "8px"}),
            dcc.Dropdown(
                id="city_dropdown",
                value="Todos",
                options=opcoes_city,
                clearable=False,
            ),
            html.Label("Queue", style={"fontWeight": "bold", "marginTop": "8px"}),
            dcc.Dropdown(
                id="queue_dropdown",
                value="Todos",
                options=opcoes_queue,
                clearable=False,
            ),
        ], style=estilo_painel_filtros),
    ], style={
        "display": "flex",
        "gap": "20px",
        "alignItems": "flex-start",
        "width": "100%",
    }),
], style={
    "padding": "24px",
    "minHeight": "100vh",
    "fontFamily": "Arial, sans-serif",
    "backgroundColor": "#1f5d9b",
    "backgroundImage": (
        "linear-gradient(to right, rgba(15, 23, 42, 0.04) 1px, transparent 1px), "
        "linear-gradient(to bottom, rgba(15, 23, 42, 0.04) 1px, transparent 1px)"
    ),
    "backgroundSize": "24px 24px",
})

# ----------------------------- Callback | Def --------------------------------
@callback(
    [
        Output("kpi_cards", "children"),
        Output("conteudo_tab", "children"),
    ],
    [
        Input("tabs_principais", "value"),
        Input("metrica_dropdown", "value"),
        Input("date_range_picker", "start_date"),
        Input("date_range_picker", "end_date"),
        Input("time_dropdown", "value"),
        Input("rep_dropdown", "value"),
        Input("county_dropdown", "value"),
        Input("city_dropdown", "value"),
        Input("queue_dropdown", "value"),
    ],
)
def update_dashboard(
    tab_ativa,
    metrica_escolhida,
    start_date,
    end_date,
    time_escolhido,
    rep_escolhido,
    county_escolhido,
    city_escolhido,
    queue_escolhido,
):
    if not metrica_escolhida:
        return [], html.Div("Selecione uma métrica.", style={"color": "#ffffff"})

    # 1) Base filtrada
    df_base = df_file.dropna(subset=["Rep_name"]).copy()
    if start_date:
        df_base = df_base[df_base["Date"] >= pd.to_datetime(start_date)]
    if end_date:
        df_base = df_base[df_base["Date"] <= pd.to_datetime(end_date)]

    filtros = {
        "Rep_name": rep_escolhido,
        "county_IE": county_escolhido,
        "town_IE": city_escolhido,
        "queue": queue_escolhido,
    }
    for nome_col, valor in filtros.items():
        real_col = resolver_coluna(nome_col)
        if real_col and valor and valor != "Todos":
            df_base = df_base[df_base[real_col].astype(str).str.strip() == str(valor).strip()]

    # 2) KPI cards
    cards = [
        html.Div([
            html.Div("Volume", style={"fontSize": "20px", "color": "#0e0f0f"}),
            html.Div(f"{df_base['Total_volume'].sum():,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),
        html.Div([
            html.Div("Closed", style={"fontSize": "20px", "color": "#5a6772"}),
            html.Div(f"{df_base[for_closed].sum():,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),
        html.Div([
            html.Div("Transfers", style={"fontSize": "20px", "color": "#5a6772"}),
            html.Div(f"{df_base[for_transf].sum():,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),
        html.Div([
            html.Div("Skips", style={"fontSize": "20px", "color": "#5a6772"}),
            html.Div(f"{df_base[for_skips].sum():,.0f}", style={"fontSize": "30px", "fontWeight": "700", "marginTop": "8px"}),
        ], style=estilo_card),
    ]

    # ---------------- ABA 2: MAPA ÚNICO ESTILO SATELLITE-STREETS (town_IE) ----------------
    if tab_ativa == "tab_mapa":
        col_town = resolver_coluna("town_IE")
        if not col_town:
            return cards, html.Div("Coluna town_IE não encontrada no Excel.", style={"color": "#ffffff"})

        df_geo = df_base.assign(_town=df_base[col_town].fillna("Desconhecido").astype(str).str.strip())
        coords_info = df_geo["_town"].map(obter_lat_lon)
        df_geo["_lat"] = coords_info.map(lambda x: x[0][0])
        df_geo["_lon"] = coords_info.map(lambda x: x[0][1])
        estimados = int((~coords_info.map(lambda x: x[1])).sum())

        df_town = (
            df_geo.groupby(["_town", "_lat", "_lon"], as_index=False)[metrica_escolhida]
            .sum()
            .sort_values(metrica_escolhida, ascending=False)
        )

        fig_mapa_sat = go.Figure(go.Scattermap(
            lat=df_town["_lat"],
            lon=df_town["_lon"],
            text=df_town["_town"],
            customdata=df_town[metrica_escolhida],
            mode="markers+text",
            textposition="top center",
            textfont=dict(size=12, color="#ffffff"),
            marker=dict(
                size=df_town[metrica_escolhida].rank(pct=True) * 24 + 12,
                color=df_town[metrica_escolhida],
                colorscale="Turbo",
                colorbar=dict(title=metrica_escolhida),
                opacity=0.92,
            ),
            hovertemplate="<b>%{text}</b><br>" + metrica_escolhida + ": %{customdata:,.0f}<extra></extra>",
        ))

        fig_mapa_sat.update_layout(
            title=dict(
                text=f"<b>Irlanda — {metrica_escolhida} por town_IE (Satellite + Streets)</b>",
                x=0.5,
                xanchor="center",
                font=dict(color="#ffffff", size=18),
            ),
            paper_bgcolor="#164675",
            font=dict(color="#ffffff"),
            margin=dict(t=56, b=16, l=16, r=16),
            height=760,
            map=dict(
                style="white-bg",
                center=dict(lat=53.35, lon=-7.8),
                zoom=6.2,
                layers=[
                    dict(
                        sourcetype="raster",
                        source=[
                            "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                        ],
                        below="traces",
                    ),
                    dict(
                        sourcetype="raster",
                        source=[
                            "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Transportation/MapServer/tile/{z}/{y}/{x}"
                        ],
                        opacity=0.85,
                    ),
                    dict(
                        sourcetype="raster",
                        source=[
                            "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}"
                        ],
                        opacity=0.9,
                    ),
                ],
            ),
        )

        aviso_coords = (
            html.Div(
                "Map of Ireland",
                style={"color": "#fde68a", "fontSize": "13px", "padding": "0 4px"},
            )
            if estimados > 0
            else None
        )

        conteudo_mapa = [
            *([aviso_coords] if aviso_coords else []),
            dcc.Graph(figure=fig_mapa_sat, style=estilo_grafico_card),
        ]
        return cards, conteudo_mapa

    # ---------------- ABA 1: VISÃO GERAL (LINE BI + PIE + TABLE) ----------------
    eixo_tempo = time_escolhido if time_escolhido in {"Mes", "week_end", "Dia_Semana"} else "Mes"
    df_agg = (
        df_base.dropna(subset=[eixo_tempo])
        .groupby([eixo_tempo], as_index=False)[metrica_escolhida]
        .sum()
    )
    if eixo_tempo == "Dia_Semana":
        ordem_dias = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        df_agg[eixo_tempo] = pd.Categorical(df_agg[eixo_tempo], categories=ordem_dias, ordered=True)
        df_agg = df_agg.sort_values(eixo_tempo)
    else:
        df_agg = df_agg.sort_values(eixo_tempo)

    eixo_formatado = (
        df_agg[eixo_tempo].dt.strftime("%b %Y")
        if eixo_tempo == "Mes"
        else df_agg[eixo_tempo].dt.strftime("%d %b")
        if eixo_tempo == "week_end"
        else df_agg[eixo_tempo].astype(str)
    )
    media_periodo = float(df_agg[metrica_escolhida].mean()) if not df_agg.empty else 0.0

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=eixo_formatado,
        y=df_agg[metrica_escolhida],
        mode="lines+markers+text",
        name=metrica_escolhida,
        line=dict(color="#0f4c81", width=3, shape="spline"),
        marker=dict(size=9, color="#ffffff", line=dict(color="#0f4c81", width=2.5)),
        fill="tozeroy",
        fillcolor="rgba(15, 76, 129, 0.12)",
        text=[f"{v:,.0f}" for v in df_agg[metrica_escolhida]],
        textposition="top center",
        textfont=dict(size=11, color="#0f172a", family="Arial, sans-serif"),
        cliponaxis=False,
        hovertemplate="<b>%{x}</b><br>" + metrica_escolhida + ": %{y:,.0f}<extra></extra>",
    ))

    if not df_agg.empty:
        fig_line.add_hline(
            y=media_periodo,
            line_dash="dot",
            line_color="#64748b",
            line_width=1.5,
            annotation_text=f"Média: {media_periodo:,.0f}",
            annotation_position="top left",
            annotation_font=dict(size=11, color="#475569"),
        )

    fig_line.update_layout(
        template="plotly_white",
        title=dict(
            text=f"<b>{metrica_escolhida}</b> <span style='font-size:13px;color:#475569;font-weight:400'>por {eixo_tempo}</span>",
            x=0.02,
            xanchor="left",
            font=dict(color="#0f172a", size=18),
        ),
        paper_bgcolor="#ffffff",
        plot_bgcolor="#ffffff",
        hovermode="x unified",
        uniformtext=dict(minsize=10, mode="show"),
        margin=dict(t=68, b=36, l=48, r=24),
        height=410,
        showlegend=False,
    )
    fig_line.update_xaxes(showgrid=False, linecolor="#cbd5e1", tickfont=dict(color="#334155", size=12))
    fig_line.update_yaxes(showgrid=True, gridcolor="#e2e8f0", zeroline=False, tickformat=",.0f", tickfont=dict(color="#334155", size=12))

    col_team = resolver_coluna("Team_group")
    if col_team:
        df_team = (
            df_base.assign(_team=df_base[col_team].fillna("Sem Team").astype(str).str.strip())
            .groupby("_team", as_index=False)[metrica_escolhida]
            .sum()
            .sort_values(metrica_escolhida, ascending=False)
        )
        fig_pie = px.pie(df_team, names="_team", values=metrica_escolhida, hole=0.35)
        fig_pie.update_traces(textposition="inside", textinfo="percent+label+value")
        titulo_pie = "<b>Team Groups | ireland </b>"
    else:
        fig_pie = go.Figure()
        titulo_pie = "<b>Team_group não encontrado no Excel</b>"

    fig_pie.update_layout(
        title=dict(text=titulo_pie, x=0.5, xanchor="center"),
        paper_bgcolor="#1f5d9b",
        font=dict(color="#ffffff"),
        legend=dict(font=dict(color="#ffffff")),
        margin=dict(t=52, b=24, l=16, r=16),
        height=410,
    )

    df_rep_name_details = (
        df_base.groupby("Rep_name", as_index=False)[cols_metricas]
        .sum()
        .sort_values("Rep_name")
    )
    colunas_tabela = ["Rep_name"] + cols_metricas
    valores_celulas = [df_rep_name_details["Rep_name"]] + [
        df_rep_name_details[col].map(lambda v: f"{v:,.0f}") for col in cols_metricas
    ]
    cores_header = [
        "#131313", "#3d5aa8", "#3d5aa8", "#3d5aa8", "#3d5aa8",
        "#286933", "#286933", "#286933", "#286933", "#727422", "#727422", "#727422",
    ]
    alinhamento_colunas = ["left"] + ["center"] * (len(colunas_tabela) - 1)
    n_rows = max(len(df_rep_name_details), 1)
    cores_linhas = ["white" if i % 2 == 0 else "lightgrey" for i in range(n_rows)]
    valores_celulas_bold = [[f"<b>{v}</b>" for v in coluna] for coluna in valores_celulas]

    fig_tabela = go.Figure(data=[go.Table(
        header=dict(
            values=[f"<b>{c}</b>" for c in colunas_tabela],
            fill_color=cores_header,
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
        title=dict(text="<b>Detalhes por Representante</b>", x=0.5, xanchor="center", font=dict(color="#ffffff", size=18)),
        margin=dict(t=52, b=16, l=16, r=16),
        height=490,
        paper_bgcolor="#1f5d9b",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff"),
    )

    conteudo_visao = [
        html.Div([
            dcc.Graph(figure=fig_line, style={"flex": "1.6", "minWidth": 260, **estilo_grafico_card}),
            dcc.Graph(figure=fig_pie, style={"flex": "1", "minWidth": 260, **estilo_grafico_card}),
        ], style={"display": "flex", "gap": "16px", "flexWrap": "wrap"}),
        dcc.Graph(figure=fig_tabela, style={"minWidth": 100, **estilo_grafico_card}),
    ]
    return cards, conteudo_visao

# ------------------------- Runner ---------------------------------------
if __name__ == "__main__":
    app.run(debug=True)