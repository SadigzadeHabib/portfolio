# Data-quality report: Olist e-commerce

Run `20261220T025755Z-f42478` · 2026-12-20 02:58 UTC · 8.9s · quality gate **PASSED**

- Raw rows read: **1,550,851** across 8 tables
- Rows loaded to the warehouse: **569,689**
- Rows quarantined: **51**; rows auto-fixed: **360,965**; rows flagged: **3,178**
- Rules: **21 of 41 passed**

## Tables

| Table | Raw rows | Loaded rows | Quarantined | Flagged |
|---|---:|---:|---:|---:|
| orders | 99,441 | 99,441 | 0 | 1,290 |
| order_items | 112,650 | 112,650 | 0 | 0 |
| payments | 103,886 | 103,877 | 9 | 0 |
| reviews | 99,224 | 99,224 | 0 | 1,603 |
| customers | 99,441 | 99,441 | 0 | 279 |
| products | 32,951 | 32,951 | 0 | 6 |
| sellers | 3,095 | 3,095 | 0 | 0 |
| geolocation | 1,000,163 | 19,010 | 42 | 0 |

## Rules

| Rule | Table | Check | Severity | Action | Failed rows | Rate |
|---|---|---|---|---|---:|---:|
| ORD-001 | orders | order_id is present and unique | critical | quarantine | 0 | 0.00% |
| ORD-002 | orders | customer_id exists in customers | critical | quarantine | 0 | 0.00% |
| ORD-003 | orders | order_status is a known value | critical | quarantine | 0 | 0.00% |
| ORD-004 | orders | approval is not before purchase | warning | flag | 0 | 0.00% |
| ORD-005 | orders | carrier hand-off is not before purchase | warning | flag | 166 | 0.17% |
| ORD-006 | orders | customer delivery is not before carrier hand-off | warning | flag | 23 | 0.02% |
| ORD-007 | orders | delivered orders have a delivery date | warning | flag | 8 | <0.01% |
| ORD-008 | orders | canceled orders have no delivery date | warning | flag | 6 | <0.01% |
| ORD-009 | orders | order has at least one line item | warning | flag | 775 | 0.78% |
| ORD-010 | orders | payments match items + freight (±R$1.00) | warning | flag | 312 | 0.31% |
| ITM-001 | order_items | (order_id, order_item_id) is unique | critical | quarantine | 0 | 0.00% |
| ITM-002 | order_items | order_id exists in orders | critical | quarantine | 0 | 0.00% |
| ITM-003 | order_items | product_id exists in products | critical | quarantine | 0 | 0.00% |
| ITM-004 | order_items | seller_id exists in sellers | critical | quarantine | 0 | 0.00% |
| ITM-005 | order_items | price is greater than zero | critical | quarantine | 0 | 0.00% |
| ITM-006 | order_items | freight is not negative | critical | quarantine | 0 | 0.00% |
| PAY-001 | payments | (order_id, payment_sequential) is unique | critical | quarantine | 0 | 0.00% |
| PAY-002 | payments | order_id exists in orders | critical | quarantine | 0 | 0.00% |
| PAY-003 | payments | payment_type is a known method | warning | quarantine | 3 | <0.01% |
| PAY-004 | payments | payment_value is greater than zero | warning | quarantine | 9 | <0.01% |
| PAY-005 | payments | installments are at least 1 | warning | fix | 2 | <0.01% |
| REV-001 | reviews | (review_id, order_id) is unique | critical | quarantine | 0 | 0.00% |
| REV-002 | reviews | order_id exists in orders | critical | quarantine | 0 | 0.00% |
| REV-003 | reviews | review_score is between 1 and 5 | critical | quarantine | 0 | 0.00% |
| REV-004 | reviews | review_id is not reused across orders | warning | flag | 1,603 | 1.62% |
| REV-005 | reviews | answer is not before review creation | warning | flag | 0 | 0.00% |
| CUS-001 | customers | customer_id is present and unique | critical | quarantine | 0 | 0.00% |
| CUS-002 | customers | customer_state is a Brazilian state code | critical | quarantine | 0 | 0.00% |
| CUS-003 | customers | zip prefix keeps its leading zero (5 digits) | warning | fix | 23,995 | 24.13% |
| CUS-004 | customers | zip prefix exists in geolocation | warning | flag | 279 | 0.28% |
| PRD-001 | products | product_id is present and unique | critical | quarantine | 0 | 0.00% |
| PRD-002 | products | product has a category | warning | fix | 610 | 1.85% |
| PRD-003 | products | category has an English translation | warning | fix | 13 | 0.04% |
| PRD-004 | products | weight is recorded and above zero | warning | flag | 6 | 0.02% |
| SEL-001 | sellers | seller_id is present and unique | critical | quarantine | 0 | 0.00% |
| SEL-002 | sellers | seller_state is a Brazilian state code | critical | quarantine | 0 | 0.00% |
| SEL-003 | sellers | seller_city is a clean city name | warning | fix | 24 | 0.78% |
| SEL-004 | sellers | zip prefix keeps its leading zero (5 digits) | warning | fix | 1,027 | 33.18% |
| GEO-001 | geolocation | row is not an exact duplicate | warning | fix | 261,831 | 26.18% |
| GEO-002 | geolocation | coordinates fall inside Brazil | critical | quarantine | 42 | <0.01% |
| GEO-003 | geolocation | city name is plain ASCII lowercase | warning | fix | 73,463 | 7.35% |

![Issues by rule](charts/issues-by-rule.png)
