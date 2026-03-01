import joblib
import pandas as pd

MODEL_PATH = "ml/model.pkl"

def load_model():
    bundle = joblib.load(MODEL_PATH)
    return bundle["model"], bundle["features"]

def build_feature_rows(student_inputs, subjects_list):
    rows = []
    for entry in student_inputs:
        row = {
            "avg_score": entry.get("avg_score", 70),
            "last_score": entry.get("last_score", 70),
            "time_spent": entry.get("time_spent", 3.0),
            "missed": entry.get("missed", 0),
            "difficulty": entry.get("difficulty", 3)
        }
        for subj in subjects_list:
            row[f"subj_{subj}"] = 1 if subj == entry["subject"] else 0
        rows.append(row)
    return pd.DataFrame(rows)

def predict_weakness(student_inputs, subjects_list):
    model, feature_names = load_model()
    X = build_feature_rows(student_inputs, subjects_list)
    # add missing cols and reorder
    for col in feature_names:
        if col not in X.columns:
            X[col] = 0
    X = X[feature_names]
    probs = model.predict_proba(X)[:, 1]
    # attach probs to student_inputs order
    results = []
    for inp, p in zip(student_inputs, probs):
        results.append({"subject": inp["subject"], "weak_prob": float(p)})
    return results
