import re
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import accuracy_score, classification_report


def preprocess(text):
    text = str(text).lower()
    text = re.sub(r"\d+", " num ", text)      # numbers ko ek common token banao
    text = re.sub(r"[^a-z\s]", " ", text)     # punctuation hatao
    return re.sub(r"\s+", " ", text).strip()  # extra spaces hatao


df = pd.read_csv("data/expenses.csv")
df["clean"] = df["sentence"].apply(preprocess)

X_train, X_test, y_train, y_test = train_test_split(
    df["clean"],
    df["category"],
    test_size=0.2,
    random_state=42,
    stratify=df["category"],   # har category dono sets mein proportionally aaye
)

model = make_pipeline(
    TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),   # single words + do-word pairs (jaise "bill ka")
    LogisticRegression(max_iter=1000, class_weight="balanced")  # imbalance ko handle karne ke liye ,
)
model.fit(X_train, y_train)
pred = model.predict(X_test)

print("Train size:", len(X_train), "| Test size:", len(X_test))
print("Accuracy:", round(accuracy_score(y_test, pred), 3))
print()
print(classification_report(y_test, pred))

from sklearn.model_selection import cross_val_score, StratifiedKFold

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(model, df["clean"], df["category"], cv=cv)
print("CV scores:", scores.round(3))
print("CV mean:", round(scores.mean(), 3))

errors = pd.DataFrame({
    "sentence": df.loc[X_test.index, "sentence"],
    "actual": y_test,
    "predicted": pred,
})
print(errors[errors["actual"] != errors["predicted"]].to_string())
from sklearn.model_selection import cross_val_score, StratifiedKFold

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

vectorizers = {
    "word (1,2)": TfidfVectorizer(ngram_range=(1, 2)),
    "char_wb (2,5)": TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
}

for name, vec in vectorizers.items():
    pipe = make_pipeline(vec, LogisticRegression(max_iter=1000, class_weight="balanced"))
    scores = cross_val_score(pipe, df["clean"], df["category"], cv=cv)
    print(f"{name}: CV mean {scores.mean():.3f} | folds {scores.round(3)}")

import joblib
import os
os.makedirs("model", exist_ok=True)
joblib.dump(model, "model/expense_model.pkl")

# model = Pipeline ya TF-IDF + LogisticRegression, jo train_model.py mein bana hai
joblib.dump(model, "model/expense_model.pkl")
print("Model saved!")

from sklearn.pipeline import Pipeline

model = Pipeline([
    ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5))),
    ("clf", LogisticRegression(class_weight="balanced", max_iter=1000)),
])
model.fit(X_train, y_train)


