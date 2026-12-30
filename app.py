"""Streamlit Self-Service Clustering Tool for Small Businesses."""

import streamlit as st

from clustering import get_numeric_columns, load_csv, run_kmeans_clustering

st.set_page_config(
    page_title="Self-Service Business Clustering Tool",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Self-Service Clustering Tool for Small Businesses")
st.markdown(
    "Upload your business spreadsheet (CSV), pick the numeric columns you want to compare, "
    "choose how many groups (clusters) to create, and download your labeled file—no coding required."
)

uploaded_file = st.file_uploader("1. Upload a CSV file", type=["csv"])

if uploaded_file is None:
    st.info(
        "👆 Upload a CSV file to get started. You can test with `data/kirana_stores_300.csv` "
        "or try `data/faulty_non_numeric.csv` / `data/faulty_empty.csv` to see error handling."
    )
    st.stop()

try:
    df = load_csv(uploaded_file)
except ValueError as err:
    st.error(f"❌ {err}")
    st.stop()

numeric_cols = get_numeric_columns(df)
if not numeric_cols:
    st.error(
        "❌ No numeric columns found in this CSV. "
        "Please upload a file with at least one numeric column (e.g., sales, footfall, store size)."
    )
    st.stop()

st.success(f"✅ Loaded **{len(df)}** rows and **{len(df.columns)}** columns.")

with st.expander("Preview uploaded data (first 10 rows)"):
    st.dataframe(df.head(10), use_container_width=True)

col1, col2 = st.columns([2, 1])

with col1:
    selected_cols = st.multiselect(
        "2. Select numeric columns for clustering",
        options=numeric_cols,
        default=numeric_cols,
        help="Only numeric columns are listed. Missing values are safely filled with the column median.",
    )

with col2:
    max_k = min(10, len(df))
    n_clusters = st.slider(
        "3. Choose number of clusters (k)",
        min_value=2,
        max_value=max(2, max_k),
        value=min(3, max_k),
        help="How many groups to divide your data into.",
    )

if not selected_cols:
    st.warning("⚠️ Please select at least one numeric column to run clustering.")
    st.stop()

try:
    result = run_kmeans_clustering(df, selected_cols, n_clusters)
except ValueError as err:
    st.error(f"❌ {err}")
    st.stop()

if result.missing_filled_count > 0:
    st.info(
        f"ℹ️ Safely handled **{result.missing_filled_count}** missing value(s) "
        "using median imputation before scaling."
    )

st.subheader("4. Cluster Sizes")
st.bar_chart(result.cluster_counts)

st.subheader("5. Cluster Quality & Justification")
m1, m2 = st.columns(2)
m1.metric(
    "Silhouette Score",
    f"{result.silhouette:.3f}" if result.silhouette is not None else "N/A",
    help="Ranges from -1 to +1. Higher values mean stores/items in the same cluster are more similar to each other.",
)
m2.metric(
    "Inertia (Within-Cluster Sum of Squares)",
    f"{result.inertia:,.1f}",
    help="Lower inertia means tighter, more compact clusters.",
)

st.subheader("6. Average Profile per Cluster")
st.dataframe(result.cluster_profile, use_container_width=True)

st.subheader("7. Download Labeled CSV")
csv_bytes = result.labeled_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download CSV with Cluster Labels",
    data=csv_bytes,
    file_name="clustered_output.csv",
    mime="text/csv",
)
