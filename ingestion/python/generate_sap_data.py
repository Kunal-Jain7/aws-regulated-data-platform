
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUTPUT_DIR = Path("data/sap_extracts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)

customers = [
    {
        "customer_id": f"CUST{i:04d}",
        "customer_name": f"Customer {i}",
        "city": random.choice(["Bangalore", "Mumbai", "Delhi", "Pune"]),
        "country": "India",
    }
    for i in range(1, 21)
]

transactions = [
    {
        "transaction_id": f"TXN{i:05d}",
        "customer_id": random.choice(customers)["customer_id"],
        "amount": round(random.uniform(1000, 50000), 2),
        "currency": "INR",
        "transaction_date": (
            datetime.now(timezone.utc) - timedelta(days=random.randint(0, 30))
        ).date().isoformat(),
    }
    for i in range(1, 101)
]

inventory = [
    {
        "product_id": f"PROD{i:04d}",
        "warehouse_id": random.choice(["WH001", "WH002", "WH003"]),
        "quantity": random.randint(0, 500),
        "last_updated": datetime.now(timezone.utc).isoformat(),
    }
    for i in range(1, 31)
]


def write_csv(filename, records):
    path = OUTPUT_DIR / filename

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {path}: {len(records)} records")


if __name__ == "__main__":
    write_csv("customers.csv", customers)
    write_csv("sales_transactions.csv", transactions)
    write_csv("inventory.csv", inventory)
