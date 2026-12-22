<img width="2028" height="547" alt="Captura de tela 2026-12-22 113119" src="https://github.com/user-attachments/assets/26d11b76-6af0-4a5f-a528-9d688c5e0d90" />
<img width="2543" height="1352" alt="Captura de tela 2026-12-22 113218" src="https://github.com/user-attachments/assets/e3e954bf-0f5f-41c3-9136-c86af1c328c1" />
<img width="2547" height="1354" alt="Captura de tela 2026-12-22 113203" src="https://github.com/user-attachments/assets/bbfec17c-9c30-4e02-806e-984b7d32d700" />

# Ireland Operations — Showcase Dash
Version 3.2 - Next update - new graphics and analises, translating some variable words ( PT TO ENG )


An interactive, single-file operational dashboard built with **Dash**, **Plotly**, and **pandas**, designed for executive exhibition of Ireland-based operational data (`base_operacional_irlanda_2027-v3.xlsx`, `Base_Dados` sheet). It combines dynamic KPI cards, a sticky sidebar of synchronized filters, time-series and categorical visuals, a detailed representative table, and a satellite-streets map for `town_IE`.

---

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Imports & Libraries](#imports--libraries)
- [Data Schema & Preprocessing](#data-schema--preprocessing)
- [Global Filters & Synchronization](#global-filters--synchronization)
- [Dashboards & Visualizations](#dashboards--visualizations)
  - [KPI Cards](#kpi-cards)
  - [Tab 1 — Overview & Table](#tab-1--overview--table)
  - [Tab 2 — Ireland Map (`town_IE`)](#tab-2--ireland-map-town_ie)
- [Geolocation & `town_IE` Handling](#geolocation--town_ie-handling)
- [Running Locally](#running-locally)
- [Limitations & Next Steps](#limitations--next-steps)

---

## Architecture Overview

The app follows a **single-file** architecture driven by a central callback (`update_dashboard`) that updates both the KPI strip and the active tab whenever any filter or tab changes:

1. **Ingestion & cleaning:** reads the Excel workbook, parses dates, derives time buckets (`Mes`, `week_end`, `Dia_Semana`), coerces metric columns to numeric values, and computes `Total_volume`.
2. **Schema resolution:** resolves column names case-insensitively and trims whitespace (`resolver_coluna`).
3. **Presentation layer:** high-contrast dark blue canvas (`#1f5d9b`) with a subtle grid, rounded cards, a sticky filter rail, and tab navigation (`dcc.Tabs`).

---

## Imports & Libraries

| Library / Module | Role in the Project |
| :--- | :--- |
| `dash` (`Dash`, `html`, `dcc`, `callback`, `Output`, `Input`) | Reactive web framework for layout, interactive controls (dropdowns, date range picker, tabs), and callbacks. |
| `pandas` | Excel ingestion (via `openpyxl`), date parsing, grouping, sorting, and numeric formatting. |
| `plotly.express` | Fast donut/pie chart generation (`px.pie`) for `Team_group` share. |
| `plotly.graph_objects` | Custom BI area-line chart (`go.Scatter`), executive table (`go.Table`), and map (`go.Scattermap`). |
| `hashlib` | Standard-library utility kept for deterministic fallback logic where needed. |
| `unicodedata` | Unicode normalization (stripping diacritics such as *Dún Laoghaire*) for consistent lookups in `COORDENADAS_IE`. |

---

## Data Schema & Preprocessing

* **Input file:** `base_operacional_irlanda_2027-v3.xlsx` (`Base_Dados` sheet).
* **Derived time columns:**
  * `Mes`: month start timestamp (`dt.to_period("M").dt.to_timestamp()`).
  * `week_end`: Saturday week-ending date (`dt.to_period("W-SAT").dt.end_time.dt.normalize()`).
  * `Dia_Semana`: weekday name (`Monday` through `Sunday`, ordered chronologically).
* **Volume metrics:** `Ticket _Closed`, `Ticket_Transfers`, and `Ticket_Skips` coerced to numeric (`fillna(0)`) and summed into `Total_volume`.
* **Operational & handling-time metrics (when present):** `Production_H`, `Meeting_H`, `Coaching_H`, `Break_H`, `Produc_handle_t`, `Transf_handle_t`, and `Skip_handle_t`. Missing columns default to `0` so the table remains resilient.

---

## Global Filters & Synchronization

The sticky right-hand filter panel stays in place and drives **both tabs** consistently:

* **Metric:** `Total_volume`, `Ticket _Closed`, `Ticket_Transfers`, or `Ticket_Skips`.
* **Rep Names:** filter by representative (`Todos` or a specific rep).
* **Date Range:** `Date` bounds (`start_date` / `end_date`).
* **Time (Grouping):** `Mes`, `week_end`, or `Dia_Semana`.
* **County / City (`town_IE`) / Queue:** dynamically populated via `opcoes_filtro` with whitespace normalization (`.str.strip()`).

---

## Dashboards & Visualizations

### KPI Cards
A responsive top row displaying four cards computed from the filtered `df_base` slice:
* **Volume** (`Total_volume`)
* **Closed** (`Ticket _Closed`)
* **Transfers** (`Ticket_Transfers`)
* **Skips** (`Ticket_Skips`)

### Tab 1 — Overview & Table
1. **BI Line Chart (`go.Scatter`):**
   * Clean white card (`#ffffff`) with a soft area fill (`fill="tozeroy"`), spline curve, and outlined markers.
   * Visible numeric data labels (`mode="lines+markers+text"`, `uniformtext`, `cliponaxis=False`).
   * Dotted horizontal **period average** line (`add_hline`) and `hovermode="x unified"`.
2. **Pie / Donut Chart (`px.pie`):**
   * Focused on `Team_group` (`hole=0.35`), showing percentage, label, and value for the selected metric.
3. **Representative Table (`go.Table`):**
   * Aggregates `cols_metricas` by `Rep_name`.
   * Domain-coded headers, alternating row fills (`white` / `lightgrey`), bold cell values, and a centered bold title.

### Tab 2 — Ireland Map (`town_IE`)
* **Single *Satellite + Streets* Map (`go.Scattermap`):**
  * Uses `style="white-bg"` with raster layers from **Esri World Imagery** (satellite), **World Transportation** (roads/highways), and **World Boundaries and Places** (borders/labels), requiring no paid Mapbox token.
  * Markers are scaled by percentile (`rank(pct=True)`) and colored with the `Turbo` scale according to the chosen metric.

---

## Geolocation & `town_IE` Handling

* Localities are matched against `COORDENADAS_IE` after `_normalizar_town` strips accents, commas, and extra spaces.
* Unmatched `town_IE` values **are not plotted in the ocean**; they are excluded from the map markers and surfaced in a warning banner so you can curate coordinates cleanly.

---

## Running Locally

1. Install dependencies:
   ```bash
   pip install dash pandas plotly openpyxl
