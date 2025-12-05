# sales_analysis.py
"""
CSV sales analysis utilities.
Minimal dependencies, uses stdlib only. Designed for clarity.
"""

import csv
from collections import defaultdict
from datetime import datetime
from typing import Dict, List, Tuple


def read_sales_csv(path: str) -> List[Dict]:
    """
    Read CSV file and return list of records.
    Expected header: date,amount,product,customer,region
    date should be parseable by datetime.fromisoformat or '%Y-%m-%d %H:%M:%S'
    """
    rows: List[Dict] = []
    with open(path, newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            raw_date = r.get('date', '').strip()
            if not raw_date:
                continue
            try:
                dt = datetime.fromisoformat(raw_date)
            except Exception:
                dt = datetime.strptime(raw_date, "%Y-%m-%d %H:%M:%S")
            amount = float(r.get('amount', 0))
            rows.append({
                'date': dt,
                'amount': amount,
                'product': r.get('product', '').strip(),
                'customer': r.get('customer', '').strip(),
                'region': r.get('region', '').strip()
            })
    return rows


def total_count_and_amount(rows: List[Dict]) -> Tuple[int, float]:
    """Return total number of transactions and the total amount."""
    count = len(rows)
    total = sum(r['amount'] for r in rows)
    return count, total


def aggregate_by_quarter(rows: List[Dict]) -> Dict[str, float]:
    """Sum amounts grouped by year-quarter (e.g. '2023-Q1')."""
    out = defaultdict(float)
    for r in rows:
        y = r['date'].year
        m = r['date'].month
        q = (m - 1) // 3 + 1
        key = f"{y}-Q{q}"
        out[key] += r['amount']
    return dict(out)


def aggregate_by_product(rows: List[Dict]) -> Dict[str, float]:
    """Sum amounts grouped by product name."""
    out = defaultdict(float)
    for r in rows:
        out[r['product']] += r['amount']
    return dict(out)


def top_customers(rows: List[Dict], top_n: int = 3) -> List[Tuple[str, float]]:
    """Return top N customers by total spend."""
    totals = defaultdict(float)
    for r in rows:
        totals[r['customer']] += r['amount']
    sorted_items = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    return sorted_items[:top_n]


def monthly_totals(rows: List[Dict]) -> Dict[str, float]:
    """Return month-wise totals formatted as 'YYYY-MM'."""
    out = defaultdict(float)
    for r in rows:
        key = r['date'].strftime("%Y-%m")
        out[key] += r['amount']
    # sort by month for nicer printing
    return dict(sorted(out.items()))


def print_report(rows: List[Dict]) -> None:
    """Print a readable summary of the analyses to console."""
    print("=== Sales Report ===")
    count, total = total_count_and_amount(rows)
    print(f"Total transactions: {count}")
    print(f"Total amount: {total:.2f}\n")

    print("By quarter:")
    for k, v in sorted(aggregate_by_quarter(rows).items()):
        print(f"  {k}: {v:.2f}")
    print()

    print("By product (top first):")
    for p, amt in sorted(aggregate_by_product(rows).items(), key=lambda kv: kv[1], reverse=True):
        print(f"  {p}: {amt:.2f}")
    print()

    print("Top customers:")
    for c, amt in top_customers(rows, 5):
        print(f"  {c}: {amt:.2f}")
    print()

    print("Monthly totals:")
    for m, v in monthly_totals(rows).items():
        print(f"  {m}: {v:.2f}")


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_data/sales.csv"
    data = read_sales_csv(path)
    print_report(data)
