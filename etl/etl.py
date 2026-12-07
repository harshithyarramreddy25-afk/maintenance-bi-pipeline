import logging
import pandas as pd
from sqlalchemy import create_engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("etl")

AIRCRAFT_CSV = "data/aircraft.csv"
MAINTENANCE_CSV = "data/maintenance.csv"
DB_URL = "sqlite:///data/warehouse.db"
MAX_VALID_COST = 500_000


def extract():
    aircraft = pd.read_csv(AIRCRAFT_CSV)
    maintenance = pd.read_csv(MAINTENANCE_CSV)
    log.info("Extracted %d aircraft and %d maintenance rows", len(aircraft), len(maintenance))
    return aircraft, maintenance


def clean(maintenance):
    df = maintenance.copy()

    before = len(df)
    df = df.drop_duplicates()
    log.info("Removed %d duplicate rows", before - len(df))

    df["maintenance_date"] = pd.to_datetime(df["maintenance_date"], errors="coerce")
    df = df.dropna(subset=["aircraft_id", "maintenance_date"])

    invalid = (df["maintenance_cost"] < 0) | (df["maintenance_cost"] > MAX_VALID_COST)
    log.info("Set %d invalid costs (negative or too large) to missing", invalid.sum())
    df.loc[invalid, "maintenance_cost"] = float("nan")

    df["cost_imputed"] = df["maintenance_cost"].isna()
    median_by_task = df.groupby("task_type")["maintenance_cost"].transform("median")
    df["maintenance_cost"] = df["maintenance_cost"].fillna(median_by_task)
    log.info("Imputed %d missing costs with the median per task type", df["cost_imputed"].sum())
    return df


def transform(aircraft, maintenance):
    fact = maintenance.copy()
    fact["year"] = fact["maintenance_date"].dt.year
    fact["month"] = fact["maintenance_date"].dt.month
    fact["date_id"] = fact["maintenance_date"].dt.strftime("%Y%m%d").astype(int)
    fact["cost_per_flight_hour"] = (fact["maintenance_cost"] / fact["flight_hours"]).round(2)
    fact = fact.drop(columns=["maintenance_date"])

    dates = pd.DataFrame({"date": pd.to_datetime(fact["date_id"].astype(str).unique(), format="%Y%m%d")})
    dim_date = pd.DataFrame({
        "date_id": dates["date"].dt.strftime("%Y%m%d").astype(int),
        "date": dates["date"].dt.date.astype(str),
        "year": dates["date"].dt.year,
        "month": dates["date"].dt.month,
        "quarter": dates["date"].dt.quarter,
    }).sort_values("date_id")

    return fact, aircraft.copy(), dim_date


def validate(fact, dim_aircraft):
    assert fact["event_id"].is_unique, "event_id must be unique"
    assert fact["maintenance_cost"].notna().all(), "costs must not be missing"
    assert (fact["maintenance_cost"] >= 0).all(), "costs must not be negative"
    assert fact["aircraft_id"].isin(dim_aircraft["aircraft_id"]).all(), "unknown aircraft_id"
    assert (fact["flight_hours"] > 0).all(), "flight_hours must be positive"
    log.info("Validation passed for %d rows", len(fact))


def load(fact, dim_aircraft, dim_date):
    engine = create_engine(DB_URL)
    fact.to_sql("fact_maintenance", engine, if_exists="replace", index=False)
    dim_aircraft.to_sql("dim_aircraft", engine, if_exists="replace", index=False)
    dim_date.to_sql("dim_date", engine, if_exists="replace", index=False)
    log.info("Loaded fact_maintenance, dim_aircraft, dim_date into the warehouse")


def run():
    aircraft, maintenance = extract()
    maintenance = clean(maintenance)
    fact, dim_aircraft, dim_date = transform(aircraft, maintenance)
    validate(fact, dim_aircraft)
    load(fact, dim_aircraft, dim_date)


if __name__ == "__main__":
    run()
