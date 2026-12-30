# User Guide: Self-Service Clustering Tool

**Who is this for?** Small business owners (kirana stores, retail shops, wholesalers) who want to group their stores, customers, or products using a spreadsheet—without writing any code.

## Step-by-Step Instructions

1. **Open the App**
   Run the tool in your browser (your IT/setup person or you can launch it with `streamlit run app.py`).

2. **Upload Your CSV File**
   Click **Browse files** under **1. Upload a CSV file** and select your `.csv` spreadsheet (for example, `data/kirana_stores_300.csv`).
   - *Note:* If your file is empty or has no number columns, the tool will show a clear red error message explaining what to fix.

3. **Pick the Columns to Compare**
   Under **2. Select numeric columns for clustering**, choose the numbers that matter for grouping—such as `store_size`, `daily_footfall`, `average_bill`, and `monthly_sales`.
   - *Missing values?* Don't worry—if a few cells are blank, the tool safely fills them using the middle (median) value so your file still works.

4. **Choose the Number of Groups (Clusters)**
   Use the **3. Choose number of clusters (k)** slider to pick how many groups you want (for example, `3` for Small, Medium, and Large stores).

5. **Review the Results**
   - **Cluster Sizes (Bar Chart):** Shows how many stores/items landed in each group.
   - **Average Profile per Cluster:** Shows the average `store_size`, `daily_footfall`, `average_bill`, and `monthly_sales` for each group so you can understand what each group represents.

6. **Download Your Labeled File**
   Click **⬇️ Download CSV with Cluster Labels**. You will get `clustered_output.csv` with a new `cluster_label` column (`1`, `2`, `3`, etc.) added at the end, ready to open in Excel or Google Sheets.
