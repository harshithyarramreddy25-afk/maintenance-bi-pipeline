import pandas as pd
from etl.etl import clean


def make_df():
    return pd.DataFrame({
        "event_id": [1, 1, 2, 3],
        "aircraft_id": ["AC001", "AC001", "AC002", "AC003"],
        "maintenance_date": ["2024-01-01", "2024-01-01", "2024-02-01", "2024-03-01"],
        "task_type": ["Repair"] * 4,
        "flight_hours": [100, 100, 200, 300],
        "maintenance_cost": [1000.0, 1000.0, -999.0, None],
        "component_replaced": [True, True, False, False],
    })


def test_clean_removes_duplicates_and_fixes_costs():
    out = clean(make_df())
    assert out["event_id"].is_unique
    assert (out["maintenance_cost"] >= 0).all()
    assert out["maintenance_cost"].notna().all()
