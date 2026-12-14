"""Run every named query in sql/analysis.sql and save the results."""
from pathlib import Path
import re
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    con = sqlite3.connect(":memory:")
    pd.read_csv(ROOT / "data/processed/churn_clean.csv").to_sql("customers", con, index=False)
    sql = (ROOT / "sql/analysis.sql").read_text()
    for name, query in re.findall(r"-- name: (\w+)\n(.*?;)", sql, re.S):
        result = pd.read_sql(query, con)
        result.to_csv(ROOT / f"reports/results/{name}.csv", index=False)
        print(f"\n== {name} ==\n{result.to_string(index=False)}")


if __name__ == "__main__":
    main()
