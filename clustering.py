"""Core Pandas and Scikit-Learn clustering logic for the self-service tool."""

from __future__ import annotations

from dataclasses import dataclass
from typing import IO, Union

import numpy as np
import pandas as pd
from pandas.errors import EmptyDataError, ParserError
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


@dataclass
class ClusteringResult:
    """Container for clustered data and evaluation metrics."""

    labeled_df: pd.DataFrame
    cluster_counts: pd.Series
    cluster_profile: pd.DataFrame
    silhouette: float | None
    inertia: float
    missing_filled_count: int


def load_csv(file_or_path: Union[str, IO[bytes], IO[str]]) -> pd.DataFrame:
    """Read a CSV file safely and validate that it is non-empty and has data."""
    try:
        df = pd.read_csv(file_or_path)
    except EmptyDataError as exc:
        raise ValueError("The uploaded CSV file is empty. Please upload a file with data.") from exc
    except ParserError as exc:
        raise ValueError("Could not parse the CSV file. Please check that it is a valid CSV.") from exc
    except Exception as exc:
        raise ValueError(f"Failed to read CSV file: {exc}") from exc

    if df.empty or len(df.columns) == 0:
        raise ValueError("The uploaded CSV file has no rows or columns.")

    return df


def get_numeric_columns(df: pd.DataFrame) -> list[str]:
    """Return a list of numeric column names from the DataFrame."""
    return df.select_dtypes(include=[np.number]).columns.tolist()


def run_kmeans_clustering(
    df: pd.DataFrame,
    selected_columns: list[str],
    n_clusters: int,
    random_state: int = 42,
) -> ClusteringResult:
    """Impute missing values, scale features, run KMeans, and attach cluster labels."""
    if not selected_columns:
        raise ValueError("Please select at least one numeric column for clustering.")

    if n_clusters < 2:
        raise ValueError("Number of clusters must be at least 2.")

    if len(df) < n_clusters:
        raise ValueError(
            f"Not enough rows ({len(df)}) for {n_clusters} clusters. "
            f"Please choose {len(df)} or fewer clusters."
        )

    work_df = df[selected_columns].copy()
    missing_filled_count = int(work_df.isna().sum().sum())

    # Safe missing-value handling: fill NaNs with column median
    for col in selected_columns:
        if work_df[col].isna().all():
            raise ValueError(f"Column '{col}' contains only missing values and cannot be used.")
        if work_df[col].isna().any():
            work_df[col] = work_df[col].fillna(work_df[col].median())

    # Standardize features so large-scale columns (e.g., monthly_sales) do not dominate
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(work_df)

    # Fit KMeans
    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init="auto")
    labels = kmeans.fit_predict(scaled_features) + 1  # 1-indexed for business users

    labeled_df = df.copy()
    labeled_df["cluster_label"] = labels

    cluster_counts = (
        labeled_df["cluster_label"]
        .value_counts()
        .sort_index()
        .rename_axis("Cluster")
    )

    cluster_profile = (
        labeled_df.groupby("cluster_label")[selected_columns]
        .mean()
        .round(2)
        .rename_axis("Cluster")
    )

    silhouette: float | None = None
    if 2 <= n_clusters < len(df):
        silhouette = float(silhouette_score(scaled_features, labels))

    return ClusteringResult(
        labeled_df=labeled_df,
        cluster_counts=cluster_counts,
        cluster_profile=cluster_profile,
        silhouette=silhouette,
        inertia=float(kmeans.inertia_),
        missing_filled_count=missing_filled_count,
    )
