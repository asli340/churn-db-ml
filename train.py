"""Read from PostgreSQL, preprocess, train, evaluate, write results back."""
import time
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from db import engine

QUERY = """
SELECT * FROM customers
JOIN services USING (customer_id)
JOIN contracts USING (customer_id)
ORDER BY customer_id
"""
JSON_QUERY = "SELECT doc FROM customers_json ORDER BY customer_id"

def timed(fn, n=10):
    start = time.perf_counter()
    for _ in range(n):
        fn()
    return (time.perf_counter() - start) / n

t_rel = timed(lambda: pd.read_sql(QUERY, engine))
t_json = timed(lambda: pd.json_normalize(pd.read_sql(JSON_QUERY, engine)["doc"]))
print(f"Relational JOIN: {t_rel*1000:.0f} ms | JSONB: {t_json*1000:.0f} ms")

df = pd.read_sql(QUERY, engine)
X = df.drop(columns=["customer_id", "churn"])
y = (df["churn"] == "Yes").astype(int)
numeric = ["senior_citizen", "tenure", "monthly_charges", "total_charges"]
categorical = [c for c in X.columns if c not in numeric]
prep = ColumnTransformer([
    ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeric),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

models = {
    "LogisticRegression": LogisticRegression(max_iter=1000),
    "RandomForest": RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=42),
}
results, fitted = [], {}
for name, model in models.items():
    pipe = Pipeline([("prep", prep), ("model", model)])
    start = time.perf_counter()
    pipe.fit(X_train, y_train)
    seconds = time.perf_counter() - start
    pred = pipe.predict(X_test)
    fitted[name] = pipe
    results.append(dict(model_name=name, accuracy=accuracy_score(y_test, pred),
                        precision_score=precision_score(y_test, pred),
                        recall=recall_score(y_test, pred), f1=f1_score(y_test, pred),
                        train_seconds=seconds))
metrics = pd.DataFrame(results)
print(metrics.round(3).to_string(index=False))

best = metrics.loc[metrics["f1"].idxmax(), "model_name"]
proba = fitted[best].predict_proba(X)[:, 1]
out = pd.DataFrame({"customer_id": df["customer_id"], "model_name": best,
                    "churn_probability": proba, "predicted_churn": proba >= 0.5,
                    "is_test": df.index.isin(X_test.index)})
with engine.begin() as con:
    con.exec_driver_sql("TRUNCATE predictions, model_metrics")
    out.to_sql("predictions", con, if_exists="append", index=False)
    metrics.to_sql("model_metrics", con, if_exists="append", index=False)
print(f"Best model: {best}; {len(out)} predictions saved")
