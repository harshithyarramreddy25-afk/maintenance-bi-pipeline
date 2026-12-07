import numpy as np
import pandas as pd

np.random.seed(42)

# ---------- 1. Aircraft table ----------
n_aircraft = 30
aircraft = pd.DataFrame({
    "aircraft_id": [f"AC{i:03d}" for i in range(1, n_aircraft + 1)],
    "aircraft_type": np.random.choice(["A320", "A350", "B747", "A380"], size=n_aircraft),
    "age_years": np.random.randint(3, 26, size=n_aircraft),
})

# ---------- 2. Maintenance table ----------
n_events = 5000
task_types = ["Inspection", "Repair", "Overhaul", "Component swap"]

start = pd.Timestamp("2023-01-01")
end = pd.Timestamp("2026-11-30")
n_days = (end - start).days
dates = start + pd.to_timedelta(np.random.randint(0, n_days + 1, size=n_events), unit="D")

task = np.random.choice(task_types, size=n_events, p=[0.4, 0.3, 0.1, 0.2])

base_cost = {"Inspection": 1500, "Repair": 6000, "Overhaul": 40000, "Component swap": 12000}
cost = np.array([base_cost[t] for t in task]) * np.random.lognormal(0, 0.3, size=n_events)

maintenance = pd.DataFrame({
    "event_id": np.arange(1, n_events + 1),
    "aircraft_id": np.random.choice(aircraft["aircraft_id"], size=n_events),
    "maintenance_date": dates,
    "task_type": task,
    "flight_hours": np.random.randint(50, 801, size=n_events),
    "maintenance_cost": cost.round(2),
    "component_replaced": np.random.choice([True, False], size=n_events, p=[0.3, 0.7]),
})

# ---------- 3. Make the data messy ----------
# about 3% missing costs
missing_idx = maintenance.sample(frac=0.03, random_state=1).index
maintenance.loc[missing_idx, "maintenance_cost"] = np.nan

# a few negative and extreme costs
bad_idx = maintenance.sample(n=10, random_state=2).index
maintenance.loc[bad_idx[:5], "maintenance_cost"] = -999
maintenance.loc[bad_idx[5:], "maintenance_cost"] = 5_000_000

# about 2% duplicate rows
duplicates = maintenance.sample(frac=0.02, random_state=3)
maintenance = pd.concat([maintenance, duplicates], ignore_index=True)

# ---------- 4. Save ----------
aircraft.to_csv("data/aircraft.csv", index=False)
maintenance.to_csv("data/maintenance.csv", index=False)
print("Saved", len(aircraft), "aircraft and", len(maintenance), "events")