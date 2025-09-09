# backend/modules/ml_utils.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
import joblib
import os
import uuid

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

def auto_train(df: pd.DataFrame, target: str, problem_type: str = None):
    # Basic automatic model trainer: detects type and trains RandomForest
    df = df.copy()
    df = df.dropna(subset=[target])
    y = df[target]
    X = df.drop(columns=[target])
    # simple encoding: keep numeric only, encode categoricals
    X_proc = pd.get_dummies(X.select_dtypes(include=['number','object','bool']), drop_first=True)
    if problem_type is None:
        # determine automatically
        if y.dtype.kind in 'biufc' and y.nunique() > 10:
            problem_type = "regression"
        else:
            problem_type = "classification"
    X_train, X_test, y_train, y_test = train_test_split(X_proc, y, test_size=0.2, random_state=42)
    if problem_type == "classification":
        le = LabelEncoder()
        y_train_enc = le.fit_transform(y_train.astype(str))
        y_test_enc = le.transform(y_test.astype(str))
        model = RandomForestClassifier(n_estimators=50, random_state=42)
        model.fit(X_train, y_train_enc)
        score = model.score(X_test, y_test_enc)
        model_id = str(uuid.uuid4())
        path = os.path.join(MODEL_DIR, f"{model_id}.pkl")
        joblib.dump({"model": model, "le": le, "cols": X_proc.columns.tolist()}, path)
        return {"model_id": model_id, "task": "classification", "score": float(score), "path": path}
    else:
        model = RandomForestRegressor(n_estimators=50, random_state=42)
        model.fit(X_train, y_train)
        score = model.score(X_test, y_test)
        model_id = str(uuid.uuid4())
        path = os.path.join(MODEL_DIR, f"{model_id}.pkl")
        joblib.dump({"model": model, "cols": X_proc.columns.tolist()}, path)
        return {"model_id": model_id, "task": "regression", "score": float(score), "path": path}

def explain_model_importances(model_meta):
    data = joblib.load(model_meta["path"])
    model = data["model"]
    cols = data.get("cols", [])
    importances = []
    for c, imp in zip(cols, model.feature_importances_):
        importances.append((c, float(imp)))
    # top 10
    top10 = sorted(importances, key=lambda x: x[1], reverse=True)[:10]
    text_explain = "Top features: " + ", ".join([f"{c} ({imp:.3f})" for c, imp in top10])
    return {"feature_importances": top10, "explanation_text": text_explain}
