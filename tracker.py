import json
import pandas as pd
from datetime import date, timedelta
from pathlib import Path
from predict import predict_category

EXPENSE_FILE = Path("data/user_expenses.csv")
BUDGET_FILE = Path("data/budgets.json")
COLUMNS = ["date", "text", "amount", "category"]
CATEGORIES = ["food", "transport", "bills", "shopping"]
DEFAULT_BUDGETS = {
    "daily": 500.0,
    "monthly": 15000.0,
    "daily_overrides": {},
    "monthly_overrides": {},
}

# ---------- Expenses ----------

def load_expenses() -> pd.DataFrame:
    if EXPENSE_FILE.exists() and EXPENSE_FILE.stat().st_size > 0:
        return pd.read_csv(EXPENSE_FILE, parse_dates=["date"])
    df = pd.DataFrame(columns=COLUMNS)
    df["date"] = pd.to_datetime(df["date"])
    return df

def save_expenses(df: pd.DataFrame) -> None:
    df = df.dropna(subset=["text", "amount"]).copy()
    df["date"] = pd.to_datetime(df["date"]).fillna(pd.Timestamp(date.today()))
    EXPENSE_FILE.parent.mkdir(exist_ok=True)
    df.to_csv(EXPENSE_FILE, index=False)

def add_expense(text: str, amount: float) -> str:
    category = predict_category(text)
    new_row = pd.DataFrame([{
        "date": pd.Timestamp(date.today()),
        "text": text,
        "amount": amount,
        "category": category,
    }])
    df = pd.concat([load_expenses(), new_row], ignore_index=True)
    save_expenses(df)
    return category

def spent_on_day(df: pd.DataFrame, day: str) -> float:
    """day format: YYYY-MM-DD"""
    if df.empty:
        return 0.0
    return float(df.loc[df["date"].dt.strftime("%Y-%m-%d") == day, "amount"].sum())

def spent_in_month(df: pd.DataFrame, month: str) -> float:
    """month format: YYYY-MM"""
    if df.empty:
        return 0.0
    return float(df.loc[df["date"].dt.strftime("%Y-%m") == month, "amount"].sum())

# ---------- Budgets ----------

def load_budgets() -> dict:
    if BUDGET_FILE.exists():
        return json.loads(BUDGET_FILE.read_text(encoding="utf-8"))
    return json.loads(json.dumps(DEFAULT_BUDGETS))

def save_budgets(budgets: dict) -> None:
    BUDGET_FILE.parent.mkdir(exist_ok=True)
    BUDGET_FILE.write_text(json.dumps(budgets, indent=2), encoding="utf-8")

def daily_budget_for(budgets: dict, day: str) -> float:
    return float(budgets["daily_overrides"].get(day, budgets["daily"]))

def monthly_budget_for(budgets: dict, month: str) -> float:
    return float(budgets["monthly_overrides"].get(month, budgets["monthly"]))

def budget_status(spent: float, budget: float, label: str) -> str | None:
    if budget <= 0:
        return None
    pct = spent / budget
    if pct >= 1:
        return f"{label} budget exceeded! You have spent ₹{spent - budget:.0f} over your budget."
    if pct >= 0.8:
        return f"Warning: You have used {pct:.0%} of your {label.lower()} budget."
    return None

def budgets_to_df(budgets: dict) -> pd.DataFrame:
    rows = [
        {"Type": "Day", "Period": "default", "Budget": budgets["daily"]},
        {"Type": "Month", "Period": "default", "Budget": budgets["monthly"]},
    ]
    rows += [{"Type": "Day", "Period": k, "Budget": v}
             for k, v in sorted(budgets["daily_overrides"].items())]
    rows += [{"Type": "Month", "Period": k, "Budget": v}
             for k, v in sorted(budgets["monthly_overrides"].items())]
    return pd.DataFrame(rows)

def df_to_budgets(df: pd.DataFrame) -> dict:
    budgets = {"daily": 500.0, "monthly": 15000.0,
               "daily_overrides": {}, "monthly_overrides": {}}
    for _, r in df.dropna(subset=["Type", "Period", "Budget"]).iterrows():
        typ = str(r["Type"]).strip()
        period = str(r["Period"]).strip()
        value = float(r["Budget"])
        if period == "default":
            budgets["daily" if typ == "Day" else "monthly"] = value
        elif typ == "Day":
            budgets["daily_overrides"][period] = value
        elif typ == "Month":
            budgets["monthly_overrides"][period] = value
    return budgets

def missing_budget_days(df: pd.DataFrame, budgets: dict) -> list[str]:
    """Earliest expense date se aaj tak, jin days ka budget set nahi hai."""
    if df.empty:
        return []
    today = date.today()
    d = df["date"].min().date()
    days = []
    while d <= today:
        if d.isoformat() not in budgets["daily_overrides"]:
            days.append(d.isoformat())
        d += timedelta(days=1)
    return days

def category_totals(df: pd.DataFrame, month: str) -> pd.DataFrame:
    """Selected month (YYYY-MM) ki category-wise total."""
    if df.empty:
        return pd.DataFrame(columns=["category", "amount"])
    month_df = df[df["date"].dt.strftime("%Y-%m") == month]
    totals = month_df.groupby("category", as_index=False)["amount"].sum()
    return totals.sort_values("amount", ascending=False)