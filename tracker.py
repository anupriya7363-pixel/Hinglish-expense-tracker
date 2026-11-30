import pandas as pd
from datetime import date
from pathlib import Path
from predict import predict_category
from datetime import date, timedelta

EXPENSE_FILE = Path("data/user_expenses.csv")
COLUMNS = ["date", "text", "amount", "category"]

def load_expenses() -> pd.DataFrame:
    if EXPENSE_FILE.exists():
        return pd.read_csv(EXPENSE_FILE, parse_dates=["date"])
    return pd.DataFrame(columns=COLUMNS)

def add_expense(text: str, amount: float) -> str:
    category = predict_category(text)
    row = pd.DataFrame([{
        "date": date.today().isoformat(),
        "text": text,
        "amount": amount,
        "category": category,
    }])
    EXPENSE_FILE.parent.mkdir(exist_ok=True)
    row.to_csv(EXPENSE_FILE, mode="a", header=not EXPENSE_FILE.exists(), index=False)
    return category

def totals(df: pd.DataFrame) -> tuple[float, float]:
    if df.empty:
        return 0.0, 0.0
    today = pd.Timestamp(date.today())
    today_total = df.loc[df["date"].dt.date == today.date(), "amount"].sum()
    month_total = df.loc[
        (df["date"].dt.year == today.year) & (df["date"].dt.month == today.month),
        "amount",
    ].sum()
    return float(today_total), float(month_total)

def budget_status(spent: float, budget: float) -> str | None:
    if budget <= 0:
        return None
    pct = spent / budget
    if pct >= 1:
        return f"Budget exceeded! You have spent ₹{spent - budget:.0f} over your budget."
    if pct >= 0.8:
        return f"Warning: You have used {pct:.0%} of your budget."
    return None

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