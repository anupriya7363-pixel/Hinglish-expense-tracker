import pandas as pd

df = pd.read_csv("data/expenses.csv")
print(df.shape)
print(df["category"].value_counts())
print(df.isna().sum())