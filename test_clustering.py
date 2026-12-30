"""Automated tests for good and faulty CSV files (Test Evidence)."""

from pathlib import Path
import pytest

from clustering import get_numeric_columns, load_csv, run_kmeans_clustering

DATA_DIR = Path(__file__).parent / "data"


def test_good_kirana_file():
    """Verify clustering works end-to-end on the 300-row kirana dataset."""
    df = load_csv(DATA_DIR / "kirana_stores_300.csv")
    assert len(df) == 300

    numeric_cols = get_numeric_columns(df)
    assert set(["store_size", "daily_footfall", "average_bill", "monthly_sales"]).issubset(
        set(numeric_cols)
    )

    result = run_kmeans_clustering(
        df,
        selected_columns=["store_size", "daily_footfall", "average_bill", "monthly_sales"],
        n_clusters=3,
    )
    assert "cluster_label" in result.labeled_df.columns
    assert result.labeled_df["cluster_label"].nunique() == 3
    assert result.missing_filled_count > 0
    assert result.silhouette is not None and result.silhouette > 0.3


def test_faulty_non_numeric_file():
    """Verify a non-numeric CSV has no numeric columns and raises ValueError if clustered."""
    df = load_csv(DATA_DIR / "faulty_non_numeric.csv")
    numeric_cols = get_numeric_columns(df)
    assert numeric_cols == []

    with pytest.raises(ValueError, match="at least one numeric column"):
        run_kmeans_clustering(df, selected_columns=numeric_cols, n_clusters=2)


def test_faulty_empty_file():
    """Verify an empty CSV raises a clear ValueError."""
    with pytest.raises(ValueError, match="empty"):
        load_csv(DATA_DIR / "faulty_empty.csv")
