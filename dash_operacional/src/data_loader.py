from pathlib import Path
import pandas as pd
from src.config import (
    ABA_EXCEL,
    ARQUIVO_EXCEL,
    COL_CLOSED,
    COL_SKIPS,
    COL_TOTAL,
    COL_TRANSF,
    COLS_METRICAS,
)


def carregar_dados(base_dir: Path):
    caminho = base_dir / ARQUIVO_EXCEL
    df = pd.read_excel(caminho, sheet_name=ABA_EXCEL)

    df["Date"] = pd.to_datetime(df["Date"])
    df["Mes"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df["week_end"] = df["Date"].dt.to_period("W-SAT").dt.end_time.dt.normalize()
    df["Dia_Semana"] = df["Date"].dt.day_name()

    for col in [COL_CLOSED, COL_TRANSF, COL_SKIPS]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df[COL_TOTAL] = df[COL_CLOSED] + df[COL_TRANSF] + df[COL_SKIPS]

    extras = [c for c in COLS_METRICAS if c not in (COL_TOTAL, COL_CLOSED, COL_TRANSF, COL_SKIPS)]
    df[extras] = df[extras].apply(pd.to_numeric, errors="coerce").fillna(0)

    kpis = {
        "volume": df[COL_TOTAL].sum(),
        "closed": df[COL_CLOSED].sum(),
        "transfers": df[COL_TRANSF].sum(),
        "skips": df[COL_SKIPS].sum(),
    }

    reps = sorted(df["Rep_name"].dropna().unique().tolist())
    opcoes_rep = ["Todos"] + reps
    return df, kpis, opcoes_rep
