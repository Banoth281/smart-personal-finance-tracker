# Smart Personal Finance & Bill Tracker

A privacy-first daily finance application that imports bank CSV files, cleans and categorises transactions, detects duplicate or unusual payments, stores validated data in PostgreSQL and presents interactive spending analytics in Streamlit.

## Features

- CSV ingestion with schema and type validation
- Rule-based transaction categorisation
- Idempotent transaction identifiers
- Duplicate and unusual-payment detection
- Income, spending and cash-flow KPIs
- Category and monthly trend visualisations
- PostgreSQL persistence and Docker deployment
- Automated pytest and GitHub Actions checks

## Quick start

```powershell
Copy-Item .env.example .env
docker compose up --build -d
docker compose exec dashboard python -m src.generate_sample
docker compose exec dashboard python -c "from src.pipeline import load_csv; print(load_csv('data/sample_transactions.csv'))"
```

Open http://localhost:8501

## Expected CSV format

```csv
date,description,amount
2026-08-01,Tesco Groceries,-48.50
2026-08-01,Employer Salary,2400.00
```

Positive amounts are income and negative amounts are expenses.


## Working Application Screenshots

### Personal Finance Dashboard
![Personal Finance Dashboard](docs/images/finance-dashboard.png)

### Unusual Payment Detection
![Payment Alerts](docs/images/payment-alerts.png)

### Categorised Recent Transactions
![Recent Transactions](docs/images/recent-transactions.png)
