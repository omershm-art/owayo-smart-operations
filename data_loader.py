"""
data_loader.py — Load, clean, and merge owayo operational data from Part3.xlsx
"""

import streamlit as st
import pandas as pd
import os


EXCEL_PATH = os.path.join(os.path.dirname(__file__), "Part3.xlsx")


@st.cache_data(show_spinner="Loading data from Excel…")
def load_raw_sheets():
    """Read the key sheets from Part3.xlsx into DataFrames."""
    sheets = {}
    for name in ["ORDERS", "SHIPMENTS", "PRODUCTS", "REVIEWS", "CARTITEMS"]:
        df = pd.read_excel(EXCEL_PATH, sheet_name=name, engine="openpyxl")
        sheets[name] = df
    return sheets


@st.cache_data(show_spinner="Processing data…")
def get_processed_data():
    """Return all merged and enriched DataFrames needed by the dashboard."""
    sheets = load_raw_sheets()

    orders = sheets["ORDERS"].copy()
    shipments = sheets["SHIPMENTS"].copy()
    products = sheets["PRODUCTS"].copy()
    reviews = sheets["REVIEWS"].copy()
    cart_items = sheets["CARTITEMS"].copy()

    # --- Clean date columns with errors='coerce' ---
    orders["Date"] = pd.to_datetime(orders["Date"], errors="coerce")
    shipments["ShipmentDate"] = pd.to_datetime(shipments["ShipmentDate"], errors="coerce")
    shipments["EstimatedArrivalDate"] = pd.to_datetime(shipments["EstimatedArrivalDate"], errors="coerce")

    # --- Calculate Shipping_Delay (days) ---
    shipments["Shipping_Delay"] = (
        shipments["EstimatedArrivalDate"] - shipments["ShipmentDate"]
    ).dt.days

    # --- Clean SportType (some values have _x000D_\n artifacts) ---
    products["SportType"] = products["SportType"].str.replace(
        r"_x000D_\\n|_x000D_|\r|\n", "", regex=True
    ).str.strip()

    products["Type"] = products["Type"].str.strip()

    # --- Merge 1: Orders ↔ Shipments (left join to keep all orders) ---
    orders_shipments = orders.merge(
        shipments[["OrderID", "ShipmentDate", "EstimatedArrivalDate", "Shipping_Delay"]],
        on="OrderID",
        how="left",
    )

    # --- Merge 2: Orders → CartItems → Products (to get product info per order) ---
    # First, link cart items to products
    cart_products = cart_items.merge(
        products[["ProductID", "Type", "SportType", "Price"]],
        on="ProductID",
        how="left",
    )

    # Then link orders to cart_products via CartID
    orders_full = orders_shipments.merge(
        cart_products[["CartID", "ProductID", "Type", "SportType", "Price"]],
        on="CartID",
        how="left",
    )

    # --- Merge 3: Reviews ↔ Products (for product-level review analysis) ---
    reviews_products = reviews.merge(
        products[["ProductID", "Type", "SportType"]],
        on="ProductID",
        how="left",
    )

    return {
        "orders": orders,
        "shipments": shipments,
        "products": products,
        "reviews": reviews,
        "orders_shipments": orders_shipments,
        "orders_full": orders_full,
        "reviews_products": reviews_products,
    }
