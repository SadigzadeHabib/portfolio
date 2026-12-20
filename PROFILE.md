# Habib Sadigzade — Candidate Profile

**Data Analyst · Toronto, ON** · [LinkedIn](https://www.linkedin.com/in/habib-sadigzade) · [Portfolio](https://sadigzadehabib.github.io/portfolio/) · sadigzadehabib@gmail.com

## Headline
Data Analyst | SQL · Python · Power BI · Excel | Turning messy data into clear decisions

## Professional summary
Data Analyst with 2+ years of experience across university finance, a SaaS customer-data team and an AI product build. Strong in SQL extraction and validation, Python (Pandas, NumPy, Scikit-learn, XGBoost) and Power BI reporting. I frame analysis around a business cost — for example choosing recall over accuracy when a missed churner is expensive — and deliver results as dashboards, reusable SQL views and plain-language recommendations. Recent backend work (FastAPI, 150+ endpoints, LLM workflows) means I can also automate the pipelines behind the reports.

## Target roles
Data Analyst · BI Analyst · Reporting / Operations Analyst · Analytics Automation — Toronto, hybrid or remote.

## Signature strengths
1. **Data you can trust** — SQL and Pandas cleaning, deduplication, validation and integrity checks (Olist pipeline, 100K+ customer records at Synthify).
2. **Analysis that answers a business question** — EDA, statistics and ML tied to a decision (churn drivers, safety scoring, capacity planning).
3. **Reporting people use** — Power BI and Tableau dashboards, KPI views, written recommendations for non-technical stakeholders.
4. **Can build, not just analyse** — Python/FastAPI backends, LLM-powered workflows, and scheduled pipelines that validate data and send alerts on their own (GitHub Actions, webhooks).

## Proof points (for résumé, LinkedIn and interviews)
| Number | Context |
|---|---|
| 100,000+ | customer records analysed for retention drivers (Synthify) |
| 150+ | API endpoints in the AI backend (JA Baku) |
| 3,507 | Toronto buildings ranked with a 13-factor weighted safety score |
| 94.3% / 0.91 | accuracy / ROC AUC of the XGBoost churn model (80 of 97 churners caught) |
| 4 views, 5 KPIs | reusable MySQL reporting layer over the Olist dataset |
| 41 rules / 1.55M rows / 8.9 s | automated data-quality pipeline; join coverage raised from 75.6% to 99.7% |
| 298 alerts, 3 days early | market KPI monitor backtest 2024–2026; flagged the Jan 2026 gas spike at $4.00 before the $30.72 peak |

## Project one-liners (STAR-ready)
- **Apartment Safety Score (Python)** — *S:* no standard way to rank Toronto rentals on safety. *T:* build a defensible score. *A:* cleaned 3,597 registry records to 3,507, engineered region and age features, weighted 13 fire/emergency/accessibility factors. *R:* found mid-aged (76–175 yr) buildings score lowest (~0.45–0.54 vs 0.72 for new builds) and Scarborough highest; recommended targeted inspections.
- **Telecom Churn (ML)** — *S:* imbalanced churn data made accuracy misleading. *T:* catch as many churners as possible. *A:* removed multicollinear features, compared 4 models with class weighting and tuned thresholds. *R:* XGBoost with 94.3% accuracy and 0.91 ROC AUC, catching 80 of 97 churners; identified international plan and 4+ service calls as top drivers.
- **Olist KPIs (SQL)** — *S:* raw marketplace tables required re-cleaning for every question. *T:* one source of truth for dashboards. *A:* built cleaned tables, an indexed fact table via CTEs, and 4 views incl. a ROW_NUMBER top-state ranking. *R:* monthly orders, revenue, AOV, delivery time and late-delivery rate available with a single query.

- **Automated Data-Quality Pipeline (Python, SQLite)** — *S:* raw Olist data had silent defects that broke joins and totals. *T:* catch them automatically before they reach a dashboard. *A:* built a pipeline with 41 declarative rules over 8 tables (1.55M rows) that quarantines, fixes or flags bad rows, loads a SQLite warehouse, writes a report and fails the run on critical errors; scheduled in GitHub Actions with 15 unit tests. *R:* found zip codes missing leading zeros in 24% of customers and 33% of sellers (join coverage 75.6% → 99.7%), 312 orders whose payments don't reconcile and 166 impossible timelines; 98.7% of orders certified as fully trusted, in 8.9 seconds per run.
- **Market KPI Monitor & Alerts (Python, automation)** — *S:* finance teams check FX and energy prices by hand every morning. *T:* automate the daily KPI check and only interrupt people when something matters. *A:* weekday job that pulls Fed and EIA data for USD/CAD, WTI, Brent and Henry Hub gas, computes 10 KPIs per series, runs z-score, threshold, 52-week and data-freshness rules, writes a brief and posts alerts by webhook; backtested every rule. *R:* 298 alerts over 2024–2026 after de-duplication cut noise by 26%; raised a high alert on Henry Hub at $4.00 three trading days before it peaked at $30.72.

## Skills
- **Query & code:** SQL/MySQL (CTEs, window functions, views, indexing), Python, FastAPI
- **Analysis & ML:** Pandas, NumPy, SciPy, Scikit-learn, XGBoost, statistical analysis, A/B testing, EDA
- **BI & visualisation:** Power BI, Tableau, Excel (PivotTables, Power Query, XLOOKUP), Matplotlib, Seaborn
- **Automation:** scheduled pipelines (GitHub Actions cron), data-quality gates, alerting via Slack/Teams webhooks, pytest
- **Ways of working:** data validation, Git/GitHub, Agile, technical documentation, stakeholder reporting

## Experience
- **AI Application Developer (Contract)** — JA Baku, Toronto · Mar 2026 – Jun 2026
- **Data Analyst (Contract)** — Synthify Inc, Waterloo · Jul 2025 – Feb 2026
- **Data Analyst** — Azerbaijan State Oil and Industry University · Dec 2021 – Jun 2023

## Education & certifications
- IBM Data Analyst Professional Certificate — Jan 2025
- Graduate Certificate, Business Analytics — Seneca Polytechnic · 2024–2025
- Graduate Certificate, Mobile App Development — Centennial College · 2023–2024
- Bachelor's in System Engineering — Azerbaijan State Oil Academy · 2017–2021

## LinkedIn "About" (ready to paste)
I'm a Toronto-based Data Analyst who turns messy data into clear decisions. Over 2+ years I've analysed financial and operational data at a university, 100,000+ customer records at a SaaS company, and most recently built LLM-powered workflows on a 150+ endpoint FastAPI backend.

My toolkit: SQL, Python (Pandas, Scikit-learn, XGBoost), Power BI, Tableau and advanced Excel. I care about data you can trust, analysis tied to a real business question, and reporting that people actually use.

Recent projects: a churn model with 94.3% accuracy, a safety score ranking 3,507 Toronto apartment buildings, an automated data-quality pipeline that validates 1.5M rows against 41 rules in under 10 seconds, and a scheduled market KPI monitor that alerts on CAD, oil and gas moves. Case studies: https://sadigzadehabib.github.io/portfolio/

Open to Data Analyst, BI Analyst and analytics-automation roles.
