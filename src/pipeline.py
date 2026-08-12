import hashlib
import os
import re
from pathlib import Path

import pandas as pd

CATEGORY_RULES = {
    "Housing": r"rent|mortgage|council tax",
    "Groceries": r"tesco|aldi|lidl|asda|sainsbury|grocery",
    "Transport": r"uber|train|bus|fuel|petrol",
    "Utilities": r"energy|electric|gas|water|broadband|mobile",
    "Subscriptions": r"netflix|spotify|prime|subscription",
    "Dining": r"restaurant|cafe|coffee|kfc|mcdonald",
    "Income": r"salary|payroll|refund",
}


def categorise(description: str) -> str:
    value = description.lower()
    for category, pattern in CATEGORY_RULES.items():
        if re.search(pattern, value):
            return category
    return "Other"


def transform(df: pd.DataFrame) -> pd.DataFrame:
    required = {"date", "description", "amount"}
    missing = required - set(df.columns.str.lower())
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    out = df.rename(columns=str.lower)[["date", "description", "amount"]].copy()
    out["transaction_date"] = pd.to_datetime(out.pop("date"), errors="raise").dt.date
    out["amount"] = pd.to_numeric(out["amount"], errors="raise").round(2)
    out["description"] = out["description"].astype(str).str.strip()
    out["category"] = out["description"].map(categorise)
    out["transaction_type"] = out["amount"].map(lambda x: "income" if x > 0 else "expense")
    keys = out.astype(str).agg("|".join, axis=1)
    out["transaction_id"] = keys.map(lambda x: hashlib.sha256(x.encode()).hexdigest()[:20])
    out["is_duplicate"] = out.duplicated(["transaction_date", "description", "amount"], keep=False)
    expenses = out.loc[out.amount < 0, "amount"].abs()
    threshold = max(float(expenses.quantile(0.95)) if not expenses.empty else 0, 500)
    out["is_unusual"] = (out.amount < 0) & (out.amount.abs() >= threshold)
    return out


def load_csv(path: str | Path, database_url: str | None = None) -> int:
    from sqlalchemy import create_engine, text

    clean = transform(pd.read_csv(path))
    engine = create_engine(database_url or os.environ["DATABASE_URL"])
    rows = clean.to_dict("records")
    statement = text("""
        INSERT INTO transactions
        (transaction_id, transaction_date, description, amount, category,
         transaction_type, is_duplicate, is_unusual)
        VALUES (:transaction_id, :transaction_date, :description, :amount, :category,
                :transaction_type, :is_duplicate, :is_unusual)
        ON CONFLICT (transaction_id) DO NOTHING
    """)
    with engine.begin() as connection:
        result = connection.execute(statement, rows)
    return result.rowcount
