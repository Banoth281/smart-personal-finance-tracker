from pathlib import Path
import random
from datetime import date, timedelta
import pandas as pd

random.seed(42)
merchants = [
    ("Tesco Groceries", -65), ("Dundee Rent", -750), ("Scottish Power Energy", -90),
    ("Stagecoach Bus", -18), ("Netflix Subscription", -11), ("Local Cafe", -8),
    ("Employer Salary", 2400), ("Amazon Purchase", -45), ("Unexpected Electronics", -850),
]
rows = []
for i in range(180):
    merchant, base = random.choice(merchants)
    rows.append({
        "date": date.today() - timedelta(days=random.randint(0, 89)),
        "description": merchant,
        "amount": round(base * random.uniform(0.85, 1.15), 2),
    })
Path("data").mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv("data/sample_transactions.csv", index=False)
print("Created data/sample_transactions.csv with 180 transactions")

