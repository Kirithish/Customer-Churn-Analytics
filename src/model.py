"""Predict churn, rank the drivers and score active customers."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import (StratifiedKFold, cross_val_predict,
                                     cross_val_score, train_test_split)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "reports/results"
SEED = 42


def main():
    df = pd.read_csv(ROOT / "data/processed/churn_clean.csv")
    X = df.drop(columns=["customerID", "Churn", "ChurnFlag", "TenureGroup"])
    y = df["ChurnFlag"]
    num = ["tenure", "MonthlyCharges", "TotalCharges"]
    cat = [c for c in X.columns if c not in num]
    prep = ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(drop="if_binary", handle_unknown="ignore"), cat)])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=SEED)
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
    models = {
        "Logistic Regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(
            n_estimators=300, min_samples_leaf=5, class_weight="balanced",
            random_state=SEED),
    }

    metrics = {}
    for name, clf in models.items():
        pipe = make_pipeline(prep, clf)
        cv_auc = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="roc_auc").mean()
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_test)
        metrics[name] = {
            "cv_roc_auc": cv_auc,
            "test_roc_auc": roc_auc_score(y_test, pipe.predict_proba(X_test)[:, 1]),
            "accuracy": accuracy_score(y_test, pred),
            "precision": precision_score(y_test, pred),
            "recall": recall_score(y_test, pred),
            "f1": f1_score(y_test, pred)}
    metrics = {m: {k: round(float(v), 3) for k, v in d.items()} for m, d in metrics.items()}
    (RES / "model_metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))

    # Logistic regression is used for explanation and scoring
    final = make_pipeline(prep, models["Logistic Regression"]).fit(X_train, y_train)
    ConfusionMatrixDisplay.from_estimator(
        final, X_test, y_test, display_labels=["Stayed", "Churned"], cmap="Blues")
    plt.tight_layout()
    plt.savefig(ROOT / "reports/figures/confusion_matrix.png", dpi=150)
    plt.close()

    # Permutation importance: drop in ROC-AUC when one column is shuffled
    imp = permutation_importance(final, X_test, y_test, scoring="roc_auc",
                                 n_repeats=20, random_state=SEED)
    top = pd.Series(imp.importances_mean, index=X.columns).sort_values().tail(10)
    top.plot.barh(figsize=(8, 5), color="#3b6ea8")
    plt.title("What the model relies on most")
    plt.xlabel("Drop in test ROC-AUC when shuffled")
    plt.tight_layout()
    plt.savefig(ROOT / "reports/figures/churn_drivers.png", dpi=150)
    plt.close()

    # Out-of-fold scores: each customer is scored by a model that did not train on them
    prob = cross_val_predict(make_pipeline(prep, models["Logistic Regression"]),
                             X, y, cv=cv, method="predict_proba")[:, 1]
    scores = df[["customerID", "Contract", "tenure", "MonthlyCharges", "Churn"]].copy()
    scores["risk_score"] = prob.round(3)
    scores["risk_band"] = pd.cut(prob, [0, 0.4, 0.7, 1], labels=["Low", "Medium", "High"])
    scores.to_csv(RES / "customer_risk_scores.csv", index=False)


if __name__ == "__main__":
    main()
