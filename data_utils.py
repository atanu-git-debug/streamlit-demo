"""Pandas-based data preparation and analysis helpers."""

import pandas as pd


def records_to_dataframe(records):
    """Convert database records into a DataFrame."""
    return pd.DataFrame(records)


def get_consumption_summary(df):
    """Return aggregate consumption and billing metrics."""
    if df.empty:
        return {
            "total_bills": 0,
            "total_units": 0,
            "average_units": 0,
            "total_revenue": 0,
            "highest": None,
            "lowest": None,
        }

    highest = df.loc[df["Units Consumed"].idxmax()]
    lowest = df.loc[df["Units Consumed"].idxmin()]

    return {
        "total_bills": len(df),
        "total_units": round(df["Units Consumed"].sum(), 2),
        "average_units": round(df["Units Consumed"].mean(), 2),
        "total_revenue": round(df["Bill (Rs.)"].sum(), 2),
        "highest": highest,
        "lowest": lowest,
    }


def get_category_distribution(df):
    """Return customer counts grouped by consumption category."""
    if df.empty:
        return pd.Series(dtype="int64")
    return df["Category"].value_counts()


def records_to_csv(records):
    """Convert records into UTF-8 CSV bytes for Streamlit download."""
    return records_to_dataframe(records).to_csv(index=False).encode("utf-8")
