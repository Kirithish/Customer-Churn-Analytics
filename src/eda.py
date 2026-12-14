"""Churn rate by segment: summary table and charts."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports/figures"
SEGMENTS = {
    "Contract": "Contract type", "TenureGroup": "Tenure",
    "InternetService": "Internet service", "PaymentMethod": "Payment method",
    "TechSupport": "Tech support", "OnlineSecurity": "Online security",
    "SeniorCitizen": "Senior citizen",
}


def save(name):
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=150)
    plt.close()


def main():
    df = pd.read_csv(ROOT / "data/processed/churn_clean.csv")
    sns.set_theme(style="whitegrid")
    average = df["ChurnFlag"].mean() * 100
    tables = []

    for col, title in SEGMENTS.items():
        g = df.groupby(col)["ChurnFlag"].agg(customers="size", churned="sum")
        g["churn_rate_pct"] = (g["churned"] / g["customers"] * 100).round(1)
        tables.append(g.reset_index().rename(columns={col: "value"}).assign(segment=title))

        plt.figure(figsize=(8, 4))
        ax = sns.barplot(x=g["churn_rate_pct"], y=g.index, color="#3b6ea8")
        ax.bar_label(ax.containers[0], fmt="%.1f%%", padding=3)
        ax.axvline(average, ls="--", color="grey", label=f"Average {average:.1f}%")
        ax.set(title=f"Churn rate by {title.lower()}", xlabel="Churn rate (%)", ylabel="")
        ax.set_xlim(0, g["churn_rate_pct"].max() * 1.2)
        ax.legend(loc="lower right")
        save(f"churn_by_{col.lower()}.png")

    cols = ["segment", "value", "customers", "churned", "churn_rate_pct"]
    pd.concat(tables)[cols].to_csv(ROOT / "reports/results/segment_summary.csv", index=False)

    plt.figure(figsize=(8, 4))
    ax = sns.histplot(df, x="MonthlyCharges", hue="Churn", bins=30,
                      stat="density", common_norm=False, element="step")
    ax.set(title="Monthly charges: churned vs retained", xlabel="Monthly charges")
    save("monthly_charges.png")
    print("Charts and segment summary saved")


if __name__ == "__main__":
    main()
