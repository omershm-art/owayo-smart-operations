"""
analysis.py — Bottleneck detection, KPI calculations, and critical feedback isolation.
"""

import pandas as pd


def get_kpis(orders_shipments: pd.DataFrame, reviews: pd.DataFrame) -> dict:
    """Calculate the 3 main KPI values for the dashboard."""

    # Avg Shipping Delay (only where we have shipment data)
    avg_delay = orders_shipments["Shipping_Delay"].mean()
    avg_delay = round(avg_delay, 1) if pd.notna(avg_delay) else 0.0

    # Order Success Rate — % of orders that are NOT Cancelled
    total_orders = len(orders_shipments)
    cancelled = len(orders_shipments[orders_shipments["Status"] == "Cancelled"])
    success_rate = round(((total_orders - cancelled) / total_orders) * 100, 1) if total_orders > 0 else 0.0

    # Active Issues = critical reviews (1-2 stars) + cancelled orders
    critical_reviews_count = len(reviews[reviews["Rating"] <= 2])
    active_issues = critical_reviews_count + cancelled

    return {
        "avg_delay": avg_delay,
        "success_rate": success_rate,
        "active_issues": active_issues,
        "cancelled_count": cancelled,
        "critical_reviews_count": critical_reviews_count,
        "total_orders": total_orders,
    }


def get_delay_by_country(orders_shipments: pd.DataFrame) -> pd.DataFrame:
    """Average shipping delay grouped by AddressCountry, sorted descending."""
    df = (
        orders_shipments.dropna(subset=["Shipping_Delay"])
        .groupby("AddressCountry", as_index=False)["Shipping_Delay"]
        .mean()
        .sort_values("Shipping_Delay", ascending=False)
        .round(1)
    )
    df.columns = ["Country", "Avg Delay (days)"]
    return df


def get_top_delay_bottlenecks(orders_shipments: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Top N countries with longest average shipping delay."""
    return get_delay_by_country(orders_shipments).head(top_n)


def get_cancellation_by_product_type(orders_full: pd.DataFrame, top_n: int = 3) -> pd.DataFrame:
    """Product Types with the highest cancelled-order rate."""
    df = orders_full.dropna(subset=["Type"]).copy()

    stats = df.groupby("Type").agg(
        Total=("OrderID", "count"),
        Cancelled=("Status", lambda s: (s == "Cancelled").sum()),
    ).reset_index()

    stats["Cancellation Rate (%)"] = (stats["Cancelled"] / stats["Total"] * 100).round(1)
    stats = stats.sort_values("Cancellation Rate (%)", ascending=False)

    return stats.head(top_n)


def get_sport_type_popularity(products: pd.DataFrame) -> pd.DataFrame:
    """Count of products per SportType for the pie chart."""
    df = (
        products.groupby("SportType", as_index=False)["ProductID"]
        .count()
        .rename(columns={"ProductID": "Product Count"})
        .sort_values("Product Count", ascending=False)
    )
    return df


def get_critical_feedback(reviews_products: pd.DataFrame) -> pd.DataFrame:
    """Reviews with Rating 1-2, enriched with product info."""
    critical = reviews_products[reviews_products["Rating"] <= 2].copy()
    critical = critical.sort_values("Rating", ascending=True)
    return critical[["ReviewID", "ProductID", "Rating", "Comment", "Type", "SportType"]]
