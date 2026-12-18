# Olist E-Commerce KPIs — MySQL

**Script:** [olist_ecommerce.sql](olist_ecommerce.sql) · **Case study:** https://sadigzadehabib.github.io/portfolio/#d-olist

## Goal
Give analysts and dashboards one clean, indexed fact table for the Olist Brazilian e-commerce dataset, instead of re-joining and re-cleaning raw tables for every question.

## Pipeline

```
order_customer_dataset ─┐
order_dataset ──────────┼─► *_cleaned tables ─► fact_orders_min ─► 4 reporting views
order_items_dataset ────┘
```

1. **customer_cleaned** — one row per `customer_unique_id` (earliest `customer_id`); PK + indexes on unique id, state, city.
2. **order_cleaned** — key columns only; timestamps cast to `DATE`; PK + indexes on customer and purchase date.
3. **order_item_cleaned** — `GREATEST(x, 0)` guards on price and freight; composite PK `(order_id, order_item_id)`.
4. **fact_orders_min** — items rolled up in a CTE, joined to orders and customers, with derived `days_to_deliver`, `delay_days`, `gross_order_value`, `item_count`; indexed on date and state.

## Views

| View | Purpose |
|---|---|
| `v_monthly_kpis` | Orders, revenue, average order value, average days to deliver, late-delivery rate by month |
| `v_top_state_by_month` | Highest-revenue state each month (`ROW_NUMBER() OVER (PARTITION BY month ...)`) |
| `v_city_revenue` | Revenue and order count by state and city |
| `v_recent_orders` | Rolling 90-day slice of the fact table for monitoring |

## How to run
1. Load the [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) into a MySQL 8 schema named `olist` (tables `order_customer_dataset`, `order_dataset`, `order_items_dataset`).
2. Run `olist_ecommerce.sql`.
3. Query the views, e.g. `SELECT * FROM v_monthly_kpis ORDER BY month_start;`

**Skills shown:** data cleaning in SQL, dimensional modelling, CTEs, window functions, views, indexing.
