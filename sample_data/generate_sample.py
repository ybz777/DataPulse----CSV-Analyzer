"""Generate sample ecommerce CSV for DataPulse."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
categories = ["Electronics", "Clothing", "Home", "Sports", "Books", "Beauty"]
regions = ["North", "South", "East", "West", "Central"]
rows = []

for i in range(1, 151):
    customer_id = "CUST-{:04d}".format(1000 + (i % 80))
    order_id = "ORD-{:05d}".format(2000 + i)
    order_date = (datetime(2024, 1, 1) + timedelta(days=random.randint(0, 364))).strftime("%Y-%m-%d")
    category = random.choice(categories)
    quantity = random.randint(1, 10)
    unit_price = round(random.uniform(5, 500), 2)
    revenue = round(quantity * unit_price, 2)
    customer_age = random.randint(18, 75) if random.random() > 0.08 else ""
    region = random.choice(regions)
    rows.append([customer_id, order_id, order_date, category, quantity, unit_price, revenue, customer_age, region])

rows.append(rows[5][:])
rows.append(rows[12][:])
rows[20][4] = 500
rows[20][6] = round(500 * rows[20][5], 2)
rows[45][6] = -150.00
rows[90][6] = 99999.99
rows[100][7] = -5

out = Path(__file__).resolve().parent / "ecommerce.csv"
with out.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(
        [
            "customer_id",
            "order_id",
            "order_date",
            "product_category",
            "quantity",
            "unit_price",
            "revenue",
            "customer_age",
            "region",
        ]
    )
    writer.writerows(rows)

print("Wrote {} rows to {}".format(len(rows), out))
