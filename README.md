# Habib Sadigzade — Data Analyst Portfolio

**Live site:** https://sadigzadehabib.github.io/portfolio/ &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/habib-sadigzade) &nbsp;·&nbsp; [Résumé (PDF)](resume/Habib_Sadigzade_Resume.pdf)

Toronto-based Data Analyst with 2+ years of experience in **SQL, Python, Power BI and advanced Excel**. I clean and validate data people can trust, build models that answer business questions, and turn results into dashboards and clear recommendations.

## Case studies

| Project | What it does | Key result | Stack |
|---|---|---|---|
| [Apartment Safety Score, Toronto](projects/apartment-safety-score/) | Weighted 0–100 safety score for Toronto rental buildings from City registration data | **3,507 buildings** ranked across 9 regions; 97.5% of raw records kept | Python, Pandas, Scikit-learn, Seaborn, Tableau |
| [Telecom Churn Prediction](projects/telecom-churn-prediction/) | Four classifiers compared to flag at-risk Orange Telecom customers | XGBoost: **94.3% accuracy**, 0.91 ROC AUC, 80 of 97 churners caught | Python, Scikit-learn, XGBoost |
| [Automated Data-Quality Pipeline](projects/olist-data-quality-pipeline/) | 41 rules validate, clean and load 1.55M raw Olist rows into SQLite, with a report and a quality gate, scheduled in GitHub Actions | Join coverage **75.6% → 99.7%**; 98.7% of orders certified; **8.9 s** per run | Python, Pandas, SQLite, Pytest, GitHub Actions |
| [Market KPI Monitor & Alerts](projects/market-kpi-monitor/) | Weekday job: USD/CAD, WTI, Brent, Henry Hub KPIs, alert rules, one-page brief, Slack/Teams webhook | **298** alerts backtested 2024–2026; flagged the Jan 2026 gas spike **3 trading days** before the peak | Python, Pandas, GitHub Actions, webhooks |
| [Olist E-Commerce KPIs](projects/olist-ecommerce-sql/) | MySQL pipeline: cleaned tables → fact table → 4 reporting views | 5 monthly KPIs incl. AOV and late-delivery rate | MySQL, CTEs, window functions, views |

## Experience

- **AI Application Developer (Contract)**, JA Baku, Toronto — Mar–Jun 2026. Python/FastAPI backend with 150+ endpoints and LLM-powered conversational workflows.
- **Data Analyst (Contract)**, Synthify Inc, Waterloo — Jul 2025–Feb 2026. Analysed 100,000+ customer records; SQL data validation; Power BI dashboards for KPIs and capacity planning.
- **Data Analyst**, Azerbaijan State Oil and Industry University — Dec 2021–Jun 2023. Financial and operational analysis, variance analysis, data quality.

## Education & certifications

- IBM Data Analyst Professional Certificate (2025)
- Graduate Certificate, Business Analytics — Seneca Polytechnic (2025)
- Graduate Certificate, Mobile App Development — Centennial College (2024)
- Bachelor's in System Engineering — Azerbaijan State Oil Academy (2021)

## Repository layout

```
.
├── index.html                  # the whole site (inline CSS + JS, no build step)
├── assets/                     # favicon, social preview image, charts used in case studies
│   └── charts/
├── projects/
│   ├── apartment-safety-score/     # Jupyter notebook + README
│   ├── telecom-churn-prediction/   # Jupyter notebook + README
│   ├── olist-ecommerce-sql/        # MySQL script + README
│   ├── olist-data-quality-pipeline/  # automated validation pipeline: code, tests, latest report
│   └── market-kpi-monitor/         # scheduled KPI brief + alerts: code, tests, latest brief
├── resume/                     # résumé as PDF and DOCX
├── PROFILE.md                  # candidate profile: summary, proof points, STAR one-liners, LinkedIn About
├── .github/workflows/          # Pages deploy + scheduled runs of the two automation projects
└── .nojekyll                   # serve files as-is on GitHub Pages
```

## Run locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

Deployed with GitHub Pages from the `main` branch root.

## Contact

sadigzadehabib@gmail.com · [LinkedIn](https://www.linkedin.com/in/habib-sadigzade)
