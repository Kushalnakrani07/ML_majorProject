# Short Report: Cluster Labels and Their Business Use

## What Are Cluster Labels?
Cluster labels (`1`, `2`, `3`, ...) are automatic group tags assigned by **K-Means Clustering**, an unsupervised machine learning algorithm. Unlike manual rules (e.g., "sales > ₹1,00,000"), K-Means looks at all selected business metrics together—such as `store_size`, `daily_footfall`, `average_bill`, and `monthly_sales`—after standardizing their scales, and groups similar stores into distinct segments.

## Why Standardization Matters
In retail data, `monthly_sales` (e.g., ₹2,00,000) is numerically much larger than `store_size` (e.g., 500 sq ft). Without scaling (`StandardScaler`), `monthly_sales` would dominate the distance calculation. Standardizing each column to have mean `0` and standard deviation `1` ensures every selected metric contributes fairly to the final cluster label.

## How Small Businesses Use Cluster Labels
Once `clustered_output.csv` is downloaded, a business owner can filter by `cluster_label` in Excel or Google Sheets to take targeted action:
- **Inventory & Supply:** Stock high-volume, fast-moving goods for high-footfall/large-store clusters, and compact essential packs for smaller neighborhood kirana clusters.
- **Promotions & Pricing:** Offer bulk-buy discounts to high-average-bill clusters and daily-need loyalty offers to high-footfall clusters.
- **Resource Allocation:** Prioritize distributor visits, credit limits, and cold-storage support for top-performing clusters while identifying mid-tier stores with growth potential.
