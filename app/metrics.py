import sqlite3
import pandas as pd

DB_PATH = "data/warehouse.db"

QUERY = """
SELECT
    f.event_id,
    f.aircraft_id,
    a.aircraft_type,
    f.task_type,
    f.year,
    f.month,
    f.flight_hours,
    f.maintenance_cost
FROM fact_maintenance f
INNER JOIN dim_aircraft a ON f.aircraft_id = a.aircraft_id
"""


def load_data(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query(QUERY, conn)
    conn.close()
    return df


def filter_by_type(df, aircraft_type):
    if aircraft_type == "All":
        return df
    return df[df["aircraft_type"] == aircraft_type]


def kpis(df):
    total_cost = df["maintenance_cost"].sum()
    events = len(df)
    cost_per_hour = total_cost / df["flight_hours"].sum() if events else 0
    overhaul_share = (df["task_type"] == "Overhaul").mean() * 100 if events else 0
    return {
        "total_cost": total_cost,
        "events": events,
        "cost_per_hour": cost_per_hour,
        "overhaul_share": overhaul_share,
    }


def monthly_cost(df):
    out = df.groupby(["year", "month"], as_index=False)["maintenance_cost"].sum()
    out["period"] = pd.to_datetime(dict(year=out["year"], month=out["month"], day=1))
    return out[["period", "maintenance_cost"]]


def cost_by_task(df):
    out = df.groupby("task_type", as_index=False)["maintenance_cost"].sum()
    return out.sort_values("maintenance_cost", ascending=False)


def top_aircraft(df, n=10):
    out = df.groupby("aircraft_id", as_index=False)["maintenance_cost"].sum()
    return out.sort_values("maintenance_cost", ascending=False).head(n)