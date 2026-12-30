"""Generate 5 datasets (3 good business CSVs + 2 deliberately faulty CSVs) for testing."""

from pathlib import Path
import numpy as np
import pandas as pd


def generate_kirana_dataset(n_stores: int = 300, seed: int = 42) -> pd.DataFrame:
    """Create a realistic synthetic dataset of ~300 kirana stores across 3 natural segments."""
    rng = np.random.default_rng(seed)
    segment_sizes = [110, 120, 70]
    zones = ["North", "South", "East", "West", "Central"]

    rows = []
    store_idx = 1

    configs = [
        (220, 45, 75, 18, 160, 35),
        (520, 90, 180, 35, 310, 55),
        (1100, 180, 360, 60, 540, 90),
    ]

    for count, (sz_m, sz_s, ff_m, ff_s, bl_m, bl_s) in zip(segment_sizes, configs):
        sizes = np.clip(rng.normal(sz_m, sz_s, count), 100, 2000).round(0)
        footfalls = np.clip(rng.normal(ff_m, ff_s, count), 20, 600).round(0)
        avg_bills = np.clip(rng.normal(bl_m, bl_s, count), 60, 1000).round(2)
        noise = rng.normal(1.0, 0.08, count)
        monthly_sales = (footfalls * avg_bills * 30 * noise).round(2)

        for i in range(count):
            rows.append(
                {
                    "store_id": f"KIR-{store_idx:03d}",
                    "store_name": f"Kirana Store {store_idx}",
                    "city_zone": rng.choice(zones),
                    "store_size": sizes[i],
                    "daily_footfall": footfalls[i],
                    "average_bill": avg_bills[i],
                    "monthly_sales": monthly_sales[i],
                }
            )
            store_idx += 1

    df = pd.DataFrame(rows).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    for col in ["store_size", "daily_footfall", "average_bill", "monthly_sales"]:
        missing_idx = rng.choice(df.index, size=max(1, int(0.03 * len(df))), replace=False)
        df.loc[missing_idx, col] = np.nan
    return df


def generate_customer_dataset(n_customers: int = 250, seed: int = 101) -> pd.DataFrame:
    """Create a synthetic dataset of 250 retail customers."""
    rng = np.random.default_rng(seed)
    ages = np.clip(rng.normal(35, 11, n_customers), 18, 70).round(0)
    annual_income = np.clip(rng.normal(480000, 180000, n_customers), 120000, 1500000).round(-3)
    spending_score = np.clip(rng.normal(52, 24, n_customers), 1, 100).round(0)
    visits_per_month = np.clip(rng.normal(6, 3, n_customers), 1, 20).round(0)

    return pd.DataFrame(
        {
            "customer_id": [f"CUST-{i:03d}" for i in range(1, n_customers + 1)],
            "age": ages,
            "annual_income": annual_income,
            "spending_score": spending_score,
            "visits_per_month": visits_per_month,
        }
    )


def generate_product_dataset(n_products: int = 200, seed: int = 202) -> pd.DataFrame:
    """Create a synthetic dataset of 200 store products."""
    rng = np.random.default_rng(seed)
    categories = ["Staples", "Snacks", "Beverages", "Personal Care", "Dairy"]
    unit_price = np.clip(rng.lognormal(mean=4.2, sigma=0.7, size=n_products), 10, 1200).round(2)
    units_sold = np.clip(rng.normal(180, 95, n_products), 5, 600).round(0)
    profit_margin_pct = np.clip(rng.normal(18, 6, n_products), 4, 45).round(1)
    stock_days = np.clip(rng.normal(14, 7, n_products), 1, 60).round(0)

    return pd.DataFrame(
        {
            "product_id": [f"PROD-{i:03d}" for i in range(1, n_products + 1)],
            "category": rng.choice(categories, size=n_products),
            "unit_price": unit_price,
            "units_sold_monthly": units_sold,
            "profit_margin_pct": profit_margin_pct,
            "stock_days": stock_days,
        }
    )


def main() -> None:
    data_dir = Path(__file__).parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # 1. Kirana stores (300 rows)
    kirana_df = generate_kirana_dataset(300)
    kirana_path = data_dir / "kirana_stores_300.csv"
    kirana_df.to_csv(kirana_path, index=False)

    # 2. Retail customers (250 rows)
    cust_df = generate_customer_dataset(250)
    cust_path = data_dir / "customer_segments_250.csv"
    cust_df.to_csv(cust_path, index=False)

    # 3. Store products (200 rows)
    prod_df = generate_product_dataset(200)
    prod_path = data_dir / "product_inventory_200.csv"
    prod_df.to_csv(prod_path, index=False)

    # 4. Faulty file: no numeric columns
    faulty_df = pd.DataFrame(
        {
            "store_id": ["KIR-X1", "KIR-X2", "KIR-X3"],
            "owner_name": ["Ramesh", "Suresh", "Mahesh"],
            "city_zone": ["North", "South", "East"],
            "notes": ["Closed", "Renovating", "New"],
        }
    )
    faulty_path = data_dir / "faulty_non_numeric.csv"
    faulty_df.to_csv(faulty_path, index=False)

    # 5. Faulty file: empty CSV
    empty_path = data_dir / "faulty_empty.csv"
    empty_path.write_text("", encoding="utf-8")

    print("Generated 5 datasets:")
    for p in [kirana_path, cust_path, prod_path, faulty_path, empty_path]:
        print(f"- {p}")


if __name__ == "__main__":
    main()
