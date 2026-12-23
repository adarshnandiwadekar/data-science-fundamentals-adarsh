"""Generate a reproducible e-commerce orders dataset for Data Science labs."""

from __future__ import annotations

import csv
from datetime import datetime, timedelta
from pathlib import Path
import random

SEED = 42
NUM_ROWS = 250

REGIONS = ["North", "South", "East", "West"]
CATEGORIES = ["Electronics", "Apparel", "Home & Kitchen", "Books", "Fitness"]
PAYMENT_METHODS = ["Credit Card", "UPI", "Debit Card", "Net Banking", "Wallet"]
CUSTOMER_TIERS = ["Bronze", "Silver", "Gold", "Platinum"]

PRICE_RANGES = {
    "Electronics": (45.0, 650.0),
    "Apparel": (15.0, 140.0),
    "Home & Kitchen": (20.0, 280.0),
    "Books": (8.0, 55.0),
    "Fitness": (18.0, 220.0),
}

REVIEW_TEMPLATES = {
    5: [
        "Excellent quality and fast delivery!",
        "Exceeded expectations, works great.",
        "Best purchase this year, highly recommend.",
    ],
    4: [
        "Good value for the price.",
        "Solid product, arrived on time.",
        "Happy with the purchase overall.",
    ],
    3: [
        "Average quality, meets basic needs.",
        "Okay product, packaging could be better.",
        "Decent for the price paid.",
    ],
    2: [
        "Delivery was delayed and item felt cheap.",
        "Not great, had minor issues out of the box.",
    ],
    1: [
        "Very disappointed, stopped working quickly.",
        "Poor quality, requested a return.",
    ],
}


def generate_orders(output_path: Path, num_rows: int = NUM_ROWS, seed: int = SEED) -> None:
    """Create a deterministic CSV dataset with mixed data types and realistic imperfections."""
    rng = random.Random(seed)
    start_date = datetime(2026, 1, 1)

    rows: list[dict[str, object]] = []
    for idx in range(1, num_rows + 1):
        order_id = f"ORD-{1000 + idx}"
        order_date = (start_date + timedelta(days=rng.randint(0, 179))).strftime("%Y-%m-%d")
        region = rng.choices(REGIONS, weights=[0.30, 0.25, 0.25, 0.20], k=1)[0]
        category = rng.choices(CATEGORIES, weights=[0.28, 0.24, 0.20, 0.16, 0.12], k=1)[0]
        tier = rng.choices(CUSTOMER_TIERS, weights=[0.40, 0.30, 0.20, 0.10], k=1)[0]
        payment = rng.choice(PAYMENT_METHODS)

        low_p, high_p = PRICE_RANGES[category]
        unit_price = round(rng.uniform(low_p, high_p), 2)
        quantity = rng.choices([1, 2, 3, 4, 5], weights=[0.50, 0.25, 0.13, 0.08, 0.04], k=1)[0]

        tier_discount = {"Bronze": 0.0, "Silver": 5.0, "Gold": 10.0, "Platinum": 15.0}[tier]
        discount_pct = tier_discount if rng.random() < 0.7 else 0.0

        gross = unit_price * quantity
        order_total = round(gross * (1.0 - discount_pct / 100.0), 2)

        shipping_days = max(1, int(round(rng.gauss(4.2, 1.6))))
        satisfaction = rng.choices([1, 2, 3, 4, 5], weights=[0.06, 0.10, 0.22, 0.35, 0.27], k=1)[0]
        is_returned = satisfaction <= 2 and rng.random() < 0.65

        # Introduce realistic missing values (~6% missing age, ~8% missing review)
        customer_age: int | str = "" if rng.random() < 0.06 else rng.randint(19, 68)
        review_text = "" if rng.random() < 0.08 else rng.choice(REVIEW_TEMPLATES[satisfaction])

        rows.append(
            {
                "order_id": order_id,
                "order_date": order_date,
                "region": region,
                "category": category,
                "customer_tier": tier,
                "customer_age": customer_age,
                "payment_method": payment,
                "quantity": quantity,
                "unit_price": unit_price,
                "discount_pct": discount_pct,
                "order_total": order_total,
                "shipping_days": shipping_days,
                "satisfaction_score": satisfaction,
                "is_returned": is_returned,
                "review_text": review_text,
            }
        )

    # Add 3 duplicate rows to practice deduplication in the lab
    rows.extend(rows[:3])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "data" / "ecommerce_orders.csv"
    generate_orders(target)
    print(f"Generated dataset at {target}")
