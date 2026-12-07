-- name: 1. Top 3 aircraft by total maintenance cost
SELECT
    aircraft_id,
    ROUND(SUM(maintenance_cost), 0) AS total_cost
FROM fact_maintenance
GROUP BY aircraft_id
ORDER BY total_cost DESC
LIMIT 3;

-- name: 2. Cost per flight hour by aircraft type
SELECT
    a.aircraft_type,
    COUNT(*) AS events,
    ROUND(SUM(f.maintenance_cost) / SUM(f.flight_hours), 2) AS cost_per_flight_hour
FROM fact_maintenance f
INNER JOIN dim_aircraft a ON f.aircraft_id = a.aircraft_id
GROUP BY a.aircraft_type
ORDER BY cost_per_flight_hour DESC;

-- name: 3. Task types with average cost above 10000 (HAVING)
SELECT
    task_type,
    ROUND(AVG(maintenance_cost), 0) AS avg_cost
FROM fact_maintenance
GROUP BY task_type
HAVING AVG(maintenance_cost) > 10000
ORDER BY avg_cost DESC;

-- name: 4. Monthly cost with running total (window function)
WITH monthly AS (
    SELECT
        year,
        month,
        SUM(maintenance_cost) AS monthly_cost
    FROM fact_maintenance
    GROUP BY year, month
)
SELECT
    year,
    month,
    ROUND(monthly_cost, 0) AS monthly_cost,
    ROUND(SUM(monthly_cost) OVER (ORDER BY year, month), 0) AS running_total
FROM monthly
ORDER BY year, month
LIMIT 12;

-- name: 5. Month-over-month change (LAG)
WITH monthly AS (
    SELECT
        year,
        month,
        SUM(maintenance_cost) AS monthly_cost
    FROM fact_maintenance
    GROUP BY year, month
)
SELECT
    year,
    month,
    ROUND(monthly_cost, 0) AS monthly_cost,
    ROUND(monthly_cost - LAG(monthly_cost) OVER (ORDER BY year, month), 0) AS change_vs_prev_month
FROM monthly
ORDER BY year, month
LIMIT 12;

-- name: 6. Most expensive event per aircraft (ROW_NUMBER)
SELECT aircraft_id, event_id, task_type, maintenance_cost
FROM (
    SELECT
        aircraft_id,
        event_id,
        task_type,
        maintenance_cost,
        ROW_NUMBER() OVER (
            PARTITION BY aircraft_id
            ORDER BY maintenance_cost DESC
        ) AS rn
    FROM fact_maintenance
) ranked
WHERE rn = 1
ORDER BY maintenance_cost DESC
LIMIT 10;

-- name: 7. Aircraft with above-average total cost (CTE)
WITH totals AS (
    SELECT aircraft_id, SUM(maintenance_cost) AS total_cost
    FROM fact_maintenance
    GROUP BY aircraft_id
)
SELECT aircraft_id, ROUND(total_cost, 0) AS total_cost
FROM totals
WHERE total_cost > (SELECT AVG(total_cost) FROM totals)
ORDER BY total_cost DESC;

-- name: 8. Aircraft with no overhaul (LEFT JOIN ... IS NULL)
SELECT a.aircraft_id, a.aircraft_type
FROM dim_aircraft a
LEFT JOIN (
    SELECT DISTINCT aircraft_id
    FROM fact_maintenance
    WHERE task_type = 'Overhaul'
) o ON a.aircraft_id = o.aircraft_id
WHERE o.aircraft_id IS NULL;