"""Clean the raw Telco churn data and add analysis columns."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    df = pd.read_csv(ROOT / "data/raw/telco_churn.csv")
    assert df["customerID"].is_unique, "Duplicate customer IDs"

    # TotalCharges is blank only for customers with tenure 0 (not billed yet)
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    assert (df.loc[df["TotalCharges"].isna(), "tenure"] == 0).all()
    df["TotalCharges"] = df["TotalCharges"].fillna(0)

    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df["ChurnFlag"] = (df["Churn"] == "Yes").astype(int)
    df["TenureGroup"] = pd.cut(
        df["tenure"], [-1, 12, 24, 48, 72],
        labels=["0-12 months", "13-24 months", "25-48 months", "49-72 months"])

    df.to_csv(ROOT / "data/processed/churn_clean.csv", index=False)
    print(f"Cleaned {len(df):,} rows")


if __name__ == "__main__":
    main()
