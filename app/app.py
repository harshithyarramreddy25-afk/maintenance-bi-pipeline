import plotly.express as px
from dash import Dash, dcc, html, Input, Output

from app.metrics import (
    load_data, filter_by_type, kpis, monthly_cost, cost_by_task, top_aircraft
)

df = load_data()
type_options = ["All"] + sorted(df["aircraft_type"].unique())

app = Dash(__name__)
app.title = "Maintenance BI Dashboard"

CARD_STYLE = {
    "flex": "1", "padding": "16px", "margin": "8px",
    "border": "1px solid #d9dee5", "borderRadius": "10px",
    "textAlign": "center", "backgroundColor": "#f7f9fc",
}


def kpi_card(title, value_id):
    return html.Div([
        html.Div(title, style={"fontSize": "14px", "color": "#555"}),
        html.Div(id=value_id, style={"fontSize": "28px", "fontWeight": "bold"}),
    ], style=CARD_STYLE)


app.layout = html.Div([
    html.H1("Aircraft Maintenance Dashboard"),
    html.Label("Aircraft type"),
    dcc.Dropdown(options=type_options, value="All", id="type-filter",
                 clearable=False, style={"maxWidth": "300px"}),
    html.Div([
        kpi_card("Total cost (EUR)", "kpi-total"),
        kpi_card("Maintenance events", "kpi-events"),
        kpi_card("Cost per flight hour (EUR)", "kpi-cph"),
        kpi_card("Overhaul share", "kpi-overhaul"),
    ], style={"display": "flex", "marginTop": "16px"}),
    dcc.Graph(id="chart-month"),
    html.Div([
        dcc.Graph(id="chart-task", style={"flex": "1"}),
        dcc.Graph(id="chart-top", style={"flex": "1"}),
    ], style={"display": "flex"}),
], style={"maxWidth": "1200px", "margin": "auto", "padding": "20px",
          "fontFamily": "Arial, sans-serif"})


@app.callback(
    Output("kpi-total", "children"),
    Output("kpi-events", "children"),
    Output("kpi-cph", "children"),
    Output("kpi-overhaul", "children"),
    Output("chart-month", "figure"),
    Output("chart-task", "figure"),
    Output("chart-top", "figure"),
    Input("type-filter", "value"),
)
def update(aircraft_type):
    d = filter_by_type(df, aircraft_type)
    k = kpis(d)

    fig_month = px.line(monthly_cost(d), x="period", y="maintenance_cost",
                        title="Monthly maintenance cost", template="plotly_white")
    fig_task = px.bar(cost_by_task(d), x="task_type", y="maintenance_cost",
                      title="Total cost by task type", template="plotly_white")
    fig_top = px.bar(top_aircraft(d), x="aircraft_id", y="maintenance_cost",
                     title="Top 10 aircraft by total cost", template="plotly_white")

    return (
        f"{k['total_cost']:,.0f}",
        f"{k['events']:,}",
        f"{k['cost_per_hour']:,.2f}",
        f"{k['overhaul_share']:.1f}%",
        fig_month, fig_task, fig_top,
    )


if __name__ == "__main__":
    app.run(debug=True)