# owayo Smart Operations 🏭⚙️

> **AI-Driven Supply Chain & Customer Satisfaction Dashboard**

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=for-the-badge&logo=plotly&logoColor=white)

---

## The Problem

**High cancellation rates and shipping uncertainty** are eroding customer trust and operational efficiency.

Logistics data lives in spreadsheets, customer reviews sit in a separate database, and product performance insights require manual SQL queries. There is no single view that connects *what's failing* in operations to *why customers are unhappy*.

## The Solution

An **AI-driven dashboard** that merges supply chain data (orders, shipments) with customer feedback (reviews, product ratings) to **prioritize operational fixes based on customer impact**.

The tool automatically:
1. 📊 Calculates shipping delays and cancellation rates across countries/products
2. 🔍 Identifies the top 3 bottlenecks by geography and product type
3. 🤖 Generates a strategic roadmap using AI (Google Gemini) in **Problem → Evidence → Action** format
4. ⚠️ Surfaces critical customer feedback (1-2 star reviews) linked to product categories

---

## Product Thinking & Impact

> *I built this to solve the gap between logistics data and customer satisfaction. By identifying that 20% of negative reviews in Germany are linked to a specific shipping delay bottleneck, we can prioritize carrier negotiations over product changes. This shifts the team from reactive firefighting to data-driven prioritization.*

---

## Dashboard Features

| Feature | Description |
|---|---|
| **KPI Cards** | Avg Shipping Delay, Order Success Rate (%), Active Issues |
| **Delay Bar Chart** | Shipping delays broken down by destination country |
| **Sport Popularity** | Donut chart of product catalog by sport type |
| **Bottleneck Analysis** | Top 3 countries by delay + Top 3 product types by cancellation rate |
| **AI Recommendations** | Google Gemini-powered 3-point strategic roadmap |
| **Critical Feedback** | Expandable table of all 1-2 star reviews |

---

## Tech Stack

- **Frontend**: Streamlit (wide layout, dark theme, custom CSS)
- **Data Processing**: Pandas + OpenPyXL
- **Visualizations**: Plotly Express (interactive charts)
- **AI Layer**: Google Gemini with structured prompting
- **Data Source**: Excel workbook (`Part3.xlsx`) with 15 operational tables

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd project-AI
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your API key

Edit `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-api-key-here"
```

> **Note:** The dashboard works gracefully without an API key — it will display static, data-driven insights as a fallback.

### 4. Run the dashboard

```bash
streamlit run app.py
```

---

## Data Architecture

```
ORDERS (1,500 records)
  ├── → SHIPMENTS (via OrderID) → Shipping_Delay calculation
  ├── → CARTITEMS (via CartID)
  │       └── → PRODUCTS (via ProductID) → Type, SportType
  └── Status tracking (Delivered, Cancelled, Pending, etc.)

REVIEWS (1,800 records)
  └── → PRODUCTS (via ProductID) → Rating + Comment analysis
```

---

## Project Structure

```
project-AI/
├── app.py              # Main Streamlit dashboard
├── data_loader.py      # Data loading, cleaning & merging
├── analysis.py         # KPIs, bottlenecks & critical feedback
├── ai_insights.py      # Google Gemini integration + silent fallback
├── Part3.xlsx          # Source data (15 sheets)
├── requirements.txt    # Python dependencies
├── .streamlit/
│   └── secrets.toml    # API key configuration
└── README.md           # This file
```

---

## License

This project is part of a Product Manager portfolio demonstration.

---

*Built with ❤️ by a data-driven PM who believes operations and customer experience are two sides of the same coin.*
