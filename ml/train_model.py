import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib, os

def generate_synthetic(num_students=1200, subjects=None, seed=42):
    np.random.seed(seed)
    rows = []
    for sid in range(num_students):
        for subj in subjects:
            avg_score = np.clip(np.random.normal(70, 15), 20, 100)
            last_score = np.clip(avg_score + np.random.normal(0, 12), 0, 100)
            time_spent = max(0.5, np.random.normal(4, 2))
            missed = np.random.poisson(1)
            diff = np.clip(np.random.randint(1,6) + (100 - avg_score)/40, 1, 5)
            weak = int((last_score < 60) or (avg_score < 65))
            rows.append({
                "student_id": sid,
                "subject": subj,
                "avg_score": avg_score,
                "last_score": last_score,
                "time_spent": time_spent,
                "missed": missed,
                "difficulty": diff,
                "weak": weak
            })
    return pd.DataFrame(rows)

def prepare_features(df):
    df2 = pd.get_dummies(df, columns=["subject"], prefix="subj")
    X = df2.drop(columns=["student_id","weak"])
    y = df2["weak"]
    return X, y

def main():
    subjects = ["Math","Physics","Chemistry","English","ComputerScience"]
    df = generate_synthetic(num_students=1500, subjects=subjects)
    X, y = prepare_features(df)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestClassifier(n_estimators=150, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    print("Classification report:")
    print(classification_report(y_test, preds))
    os.makedirs("ml", exist_ok=True)
    joblib.dump({"model": model, "features": list(X.columns)}, "ml/model.pkl")
    print("Saved model with feature names to ml/model.pkl")

if __name__ == '__main__':
    main()
