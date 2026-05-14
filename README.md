# 🏦 Bank Loan Insights – Streamlit Web App

Interactive dashboard for **38,576 bank loan records** built with Python + Streamlit + Plotly.

## Project Structure

```
bank_loan_app/
├── app.py                  ← Main Streamlit app
├── requirements.txt        ← Python dependencies
├── data/
│   └── financial_loan.csv  ← Dataset (38,576 rows × 24 columns)
└── assets/
    ├── bank_logo.jpg
    ├── summary.jpg
    ├── overview.jpg
    └── details.jpg
```

## How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
streamlit run app.py
```

The app opens at **http://localhost:8501** in your browser.

---

## Dashboard Pages

| Tab | Content |
|-----|---------|
| 📊 Summary | KPIs, Good/Bad Loan metrics, Loan Status donut chart |
| 📈 Overview | Monthly trend, Grade, Purpose, State map, Term split |
| 🔍 Details | Interest rate & DTI distributions, scatter plots, raw data |

## Sidebar Filters (all pages)
- Loan Status (All / Fully Paid / Charged Off / Current)
- Grade (A–G)
- Term (36 / 60 months)
- Purpose (Debt consolidation, credit card, etc.)
- Issue Year range

## Key Stats
- **Total Records:** 38,576
- **Good Loans:** ~86.9% (Fully Paid + Current)
- **Bad Loans:** ~13.8% (Charged Off)
- **Avg Interest Rate:** 12.05%
- **Avg DTI:** 13.33%
- **Total Funded:** ~$435M

## Tech Stack
- Python 3.x
- Streamlit (web framework)
- Plotly (interactive charts)
- Pandas (data processing)
