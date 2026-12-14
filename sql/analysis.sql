-- SQLite. Table "customers" is loaded from data/processed/churn_clean.csv

-- name: overall_kpis
SELECT COUNT(*) AS customers,
       SUM(ChurnFlag) AS churned,
       ROUND(100.0 * AVG(ChurnFlag), 2) AS churn_rate_pct,
       ROUND(SUM(MonthlyCharges * ChurnFlag), 2) AS monthly_revenue_lost,
       ROUND(100.0 * SUM(MonthlyCharges * ChurnFlag) / SUM(MonthlyCharges), 2) AS revenue_lost_pct
FROM customers;

-- name: churn_by_contract
SELECT Contract, COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct,
       ROUND(SUM(MonthlyCharges * ChurnFlag), 2) AS monthly_revenue_lost
FROM customers GROUP BY Contract ORDER BY churn_rate_pct DESC;

-- name: churn_by_tenure
SELECT TenureGroup, COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers GROUP BY TenureGroup ORDER BY MIN(tenure);

-- name: top_risk_segments
SELECT Contract, InternetService, PaymentMethod, COUNT(*) AS customers,
       ROUND(100.0 * AVG(ChurnFlag), 1) AS churn_rate_pct
FROM customers
GROUP BY Contract, InternetService, PaymentMethod
HAVING COUNT(*) >= 100
ORDER BY churn_rate_pct DESC LIMIT 5;

-- name: revenue_lost_rank
WITH lost AS (
    SELECT InternetService, Contract,
           SUM(MonthlyCharges * ChurnFlag) AS revenue_lost
    FROM customers GROUP BY InternetService, Contract)
SELECT InternetService, Contract, ROUND(revenue_lost, 2) AS monthly_revenue_lost,
       RANK() OVER (ORDER BY revenue_lost DESC) AS loss_rank
FROM lost ORDER BY loss_rank;
