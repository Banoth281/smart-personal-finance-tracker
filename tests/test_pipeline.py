import pandas as pd
from src.pipeline import categorise, transform


def test_categories():
    assert categorise("Tesco weekly shop") == "Groceries"
    assert categorise("Employer Salary") == "Income"


def test_transform_flags_duplicates_and_unusual_payment():
    df = pd.DataFrame({
        "date": ["2026-08-01", "2026-08-01", "2026-08-02"],
        "description": ["Tesco", "Tesco", "Electronics"],
        "amount": [-50, -50, -900],
    })
    out = transform(df)
    assert out.is_duplicate.sum() == 2
    assert out.is_unusual.sum() == 1

