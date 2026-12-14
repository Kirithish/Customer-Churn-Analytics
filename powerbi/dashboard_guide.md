# Power BI dashboard build guide

Load `data/processed/churn_clean.csv` (Get data > Text/CSV) and name the table `churn`.

## DAX measures
```DAX
Total Customers = COUNTROWS(churn)
Churned Customers = SUM(churn[ChurnFlag])
Churn Rate % = DIVIDE([Churned Customers], [Total Customers])
Monthly Revenue = SUM(churn[MonthlyCharges])
Revenue Lost = CALCULATE([Monthly Revenue], churn[ChurnFlag] = 1)
Revenue Lost % = DIVIDE([Revenue Lost], [Monthly Revenue])
```
Format `Churn Rate %` and `Revenue Lost %` as percentages.

To sort tenure groups correctly, add this column, then select `TenureGroup` > Sort by column > `TenureSort`:
```DAX
TenureSort =
SWITCH(churn[TenureGroup], "0-12 months", 1, "13-24 months", 2, "25-48 months", 3, 4)
```

## Page 1: Overview
- Cards: Total Customers, Churned Customers, Churn Rate %, Revenue Lost
- Bar: Churn Rate % by Contract
- Column: Churn Rate % by TenureGroup
- Donut: Revenue Lost by InternetService
- Slicers: Contract, InternetService, SeniorCitizen

## Page 2: Drivers
- Bars: Churn Rate % by PaymentMethod, TechSupport, OnlineSecurity
- Matrix: Contract x InternetService, value Churn Rate %, with colour formatting

## Page 3: Retention list
- Import `reports/results/customer_risk_scores.csv` and relate it to `churn` on `customerID`
- Table: customerID, Contract, tenure, MonthlyCharges, risk_score (from the risk table)
- Filters (from the risk table): Churn = "No", risk_band = "High"

Check: the cards should show 7,043 customers, 1,869 churned and a 26.5% churn rate.
