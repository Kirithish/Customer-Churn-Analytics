# Customer Churn Analytics

Which telecom customers leave, what is linked to it, and whom to contact first.
Built with Python, SQL (SQLite) and scikit-learn, with a Power BI build guide.

## Key results
| Metric | Value |
|---|---|
| Customers | 7,043 |
| Churn rate | 26.5% (1,869 customers) |
| Monthly charges lost to churn | 139,131 (30.5% of total) |
| Active customers flagged high risk | 666 (52,602 in monthly charges) |

## Findings
- **Contract:** month-to-month customers churn at 42.7%, against 11.3% (one year) and 2.8% (two year).
- **Tenure:** 47.4% churn in the first 12 months, 9.5% after 48 months.
- **Riskiest large segment:** month-to-month, fiber optic, electronic check (60.4% of 1,307 customers).
- **Revenue:** month-to-month fiber customers account for about 72% of the monthly charges lost.
- **Support services:** customers with internet but no tech support churn at 41.6%, against 15.2% with it.

![Churn by contract](reports/figures/churn_by_contract.png)
![Churn by tenure](reports/figures/churn_by_tenuregroup.png)

## Recommendations
These are based on associations in the data, so each should be A/B tested first.

1. Offer month-to-month customers an incentive to move to a one-year contract.
2. Add a structured onboarding and check-in programme for the first year.
3. Investigate fiber optic pricing and service quality.
4. Trial bundled tech support and online security for high-risk customers.
5. Encourage automatic payment in place of electronic check.

## Model
80/20 stratified split with 5-fold cross-validation on the training data.

| Model | CV ROC-AUC | Test ROC-AUC | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| Logistic Regression | 0.846 | 0.841 | 0.738 | 0.504 | 0.783 | 0.614 |
| Random Forest | 0.845 | 0.841 | 0.765 | 0.540 | 0.778 | 0.637 |

Logistic regression is used for scoring: its ROC-AUC matches the random forest and it is simpler to explain.
The random forest has somewhat better precision and F1.
Classes are weighted to favour recall, so about half of the customers flagged by the default threshold do not churn.

`risk_score` ranks customers and is not a calibrated probability.
Bands: Low (up to 0.4), Medium (0.4 to 0.7), High (above 0.7). About 63% of the High band actually churned.

![Drivers](reports/figures/churn_drivers.png)

## Run it
```bash
pip install -r requirements.txt
python run_all.py
```

## Structure
```
data/          raw and cleaned data
src/           cleaning, EDA, SQL runner, model
sql/           analysis queries (CTE and window function included)
powerbi/       dashboard build guide with DAX measures
reports/       charts and result tables
```

## Data
[Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn), an IBM sample dataset shared on Kaggle.
The only missing values were 11 blank `TotalCharges` for customers with zero tenure, set to 0.

## Limitations
- A single snapshot with no dates, so it cannot show when customers will leave.
- Sample data, and the findings are correlations, not proof of cause.

## Author
Kirithish Kathiresan
