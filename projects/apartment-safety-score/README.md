# Apartment Safety Score — Toronto

**Notebook:** [apartment-safety-score-in-toronto.ipynb](apartment-safety-score-in-toronto.ipynb) · **Case study:** https://sadigzadehabib.github.io/portfolio/#d-apartment

## Question
Which Toronto rental apartment buildings are the safest, and which are most at risk? There is no standard way to rank buildings on safety compliance.

## Data
City of Toronto Apartment Building Registration dataset: 3,597 buildings, 70 columns.

## Method
1. **Selection & cleaning** — kept 21 safety-relevant columns; filled missing Yes/No fields with "NO" and counts with 0; inferred sprinkler test records from sprinkler presence; dropped rows missing postal code or year built → **3,507 buildings**.
2. **Feature engineering** — mapped postal prefixes (M1–M9) to Toronto regions; computed building age and 25-year age groups; encoded Yes/No as 1/0; min-max scaled elevator count (inverted, since elevators are a risk in a fire).
3. **Weighted Safety Score (0–100)** across 13 factors:

| Factor | Weight |
|---|---|
| Approved fire-safety plan | 18% |
| Fire alarm, sprinkler system, exterior fire escape, emergency power | 10% each |
| Sprinkler test records, emergency-power test records, fire-alarm test records, fire-pump flow test records, heating equipment status, TSSA test records, barrier-free entrance | 5% each |
| Elevators (inverted, normalised) | 2% |

## Findings
- Scores are bimodal (clusters at ~0.3–0.5 and ~0.6–0.8); observed range 1.9 to 94.9.
- Newest buildings (1–25 years) average **~0.72**; buildings aged 76–175 years drop to **~0.45–0.54**; 200+ year-old buildings recover to ~0.68.
- **Scarborough** has the highest regional average (~0.68); Etobicoke and West Toronto / York are lowest (~0.53–0.57).

![Average safety score by building age group](../../assets/charts/apt-by-age.png)

## Recommendations
1. Target inspections and upgrade incentives at mid-aged buildings (76–175 years).
2. Study what Scarborough does differently and apply it to lower-scoring regions.
3. Encourage landlords to upgrade fire-safety features to push scores above 0.8.

**Stack:** Python, Pandas, Scikit-learn (MinMaxScaler), Matplotlib, Seaborn; results exported to CSV for Tableau.
