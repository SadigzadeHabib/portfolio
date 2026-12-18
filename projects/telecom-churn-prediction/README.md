# Telecom Churn Prediction — Orange Telecom

**Notebook:** [telecom-churn-prediction.ipynb](telecom-churn-prediction.ipynb) · **Case study:** https://sadigzadehabib.github.io/portfolio/#d-churn

## Question
Which customers are about to leave, and what drives it? Retaining a customer is cheaper than acquiring one, so the goal is to catch as many real churners as possible.

## Data
Orange Telecom customer activity data: 3,333 customers, 20 columns (plans, call minutes/charges by time of day, customer-service calls). No missing values; the churn class is imbalanced.

## Method
1. **EDA** — churn distribution, churn by international/voicemail plan, service-call distribution, boxplots of usage by churn.
2. **Multicollinearity** — the heatmap showed each charge column perfectly correlated with its minutes column (1.00) and voicemail plan with voicemail messages (0.96); dropped the 4 charge columns and `voice_mail_plan`, plus `state` and `area_code`.
3. **Modelling** — 80/20 train/test split; class weighting (`class_weight='balanced'`, `scale_pos_weight` for XGBoost); scaled pipelines; decision threshold lowered to 0.4 for the tree models to favour recall.

## Results (test set)

| Model | Accuracy | Precision | Recall | F1 | ROC AUC |
|---|---|---|---|---|---|
| Logistic regression (baseline) | 78.3% | 38.1% | 81.3% | 0.52 | 0.83 |
| Polynomial (degree 2) logistic regression | 84.9% | 48.5% | 82.3% | 0.61 | 0.92 |
| Random forest (threshold 0.4) | 95.1% | 88.1% | 76.3% | 0.82 | 0.91 |
| **XGBoost (threshold 0.4)** | **94.3%** | **79.2%** | **82.5%** | **0.81** | **0.91** |

**Chosen model: XGBoost** — it caught 80 of 97 churners (more than any other model) with only 21 false alarms. Missing a churner costs more than a wasted retention offer, so recall was prioritised.

![XGBoost feature importance](../../assets/charts/churn-feature-importance.png)

## Drivers & recommendations
1. **International plan** is the strongest churn signal → targeted retention offers for these customers.
2. **Customer-service calls** — churn spikes at 4+ calls → proactive follow-up after repeated support contact.
3. **Low voicemail usage / low engagement** → feature education and personalised outreach.

**Stack:** Python, Pandas, NumPy, Scikit-learn, XGBoost, Matplotlib, Seaborn.
