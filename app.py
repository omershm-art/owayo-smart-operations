"""
app.py — owayo Smart Operations Dashboard
AI-driven supply chain & customer satisfaction analysis.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

from data_loader import get_processed_data
from analysis import (
    get_kpis,
    get_delay_by_country,
    get_top_delay_bottlenecks,
    get_cancellation_by_product_type,
    get_sport_type_popularity,
    get_critical_feedback,
)
from ai_insights import generate_ai_roadmap


# ─────────────────────────── Page Config ───────────────────────────
st.set_page_config(
    page_title="owayo Smart Operations",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────── owayo Brand Colors ────────────────────
OWAYO_BLUE = "#003B73"
OWAYO_BLUE_LIGHT = "#0074D9"
OWAYO_ORANGE = "#FF6B35"
OWAYO_ORANGE_LIGHT = "#FFA06E"
OWAYO_WHITE = "#FFFFFF"
OWAYO_DARK = "#0A1628"
OWAYO_GRAY = "#1E2A3A"
OWAYO_ACCENT = "#00D4AA"

# ─────────────────────────── Custom CSS ────────────────────────────
st.markdown(f"""
<style>
    /* --- Global --- */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    .stApp {{
        background: linear-gradient(135deg, {OWAYO_DARK} 0%, #0F2137 50%, #132D4A 100%);
        font-family: 'Inter', sans-serif;
    }}

    /* --- Header --- */
    .main-header {{
        background: linear-gradient(135deg, {OWAYO_BLUE} 0%, {OWAYO_BLUE_LIGHT} 100%);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border: 1px solid rgba(255,255,255,0.08);
        box-shadow: 0 8px 32px rgba(0, 59, 115, 0.4);
    }}
    .main-header h1 {{
        color: {OWAYO_WHITE};
        font-size: 2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }}
    .main-header p {{
        color: rgba(255,255,255,0.75);
        font-size: 1rem;
        margin: 0.4rem 0 0 0;
        font-weight: 300;
    }}
    .header-badge {{
        background: {OWAYO_ORANGE};
        color: white;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }}

    /* --- KPI Cards --- */
    .kpi-card {{
        background: linear-gradient(145deg, {OWAYO_GRAY} 0%, rgba(30,42,58,0.6) 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 1.6rem;
        text-align: center;
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 8px 30px rgba(0,116,217,0.15);
    }}
    .kpi-icon {{
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }}
    .kpi-value {{
        font-size: 2.4rem;
        font-weight: 800;
        margin: 0.3rem 0;
        background: linear-gradient(135deg, {OWAYO_BLUE_LIGHT}, {OWAYO_ACCENT});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}
    .kpi-label {{
        font-size: 0.85rem;
        color: rgba(255,255,255,0.55);
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    .kpi-delta {{
        font-size: 0.8rem;
        margin-top: 0.4rem;
        font-weight: 600;
    }}
    .kpi-delta.negative {{
        color: #FF6B6B;
    }}
    .kpi-delta.positive {{
        color: {OWAYO_ACCENT};
    }}

    /* --- Section Headers --- */
    .section-header {{
        color: {OWAYO_WHITE};
        font-size: 1.35rem;
        font-weight: 700;
        margin: 2rem 0 1rem 0;
        padding-bottom: 0.6rem;
        border-bottom: 2px solid {OWAYO_ORANGE};
        display: inline-block;
    }}

    /* --- AI Card --- */
    .ai-card {{
        background: linear-gradient(145deg, rgba(0,59,115,0.3) 0%, rgba(0,116,217,0.1) 100%);
        border: 1px solid rgba(0,116,217,0.25);
        border-radius: 16px;
        padding: 2rem;
        margin-top: 1rem;
        box-shadow: 0 4px 24px rgba(0,116,217,0.1);
    }}
    .ai-card h3 {{
        color: {OWAYO_ACCENT};
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 1rem;
    }}

    /* --- Bottleneck Table --- */
    .bottleneck-card {{
        background: linear-gradient(145deg, {OWAYO_GRAY} 0%, rgba(30,42,58,0.5) 100%);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 1.2rem;
    }}
    .bottleneck-card h4 {{
        color: {OWAYO_ORANGE};
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    /* --- General Streamlit overrides --- */
    [data-testid="stMetric"] {{
        background: transparent;
    }}
    .stMarkdown p, .stMarkdown li {{
        color: rgba(255,255,255,0.85);
    }}
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
        color: {OWAYO_WHITE};
    }}
    .stMarkdown strong {{
        color: {OWAYO_BLUE_LIGHT};
    }}
    .stMarkdown hr {{
        border-color: rgba(255,255,255,0.1);
    }}

    /* Expander */
    [data-testid="stExpander"] {{
        background: {OWAYO_GRAY};
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
    }}

    /* Hide default decoration */
    header[data-testid="stHeader"] {{
        background: transparent;
    }}

    /* Footer */
    .footer {{
        text-align: center;
        color: rgba(255,255,255,0.25);
        font-size: 0.75rem;
        margin-top: 3rem;
        padding: 1rem;
    }}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────── Load Data ─────────────────────────────
data = get_processed_data()

orders_shipments = data["orders_shipments"]
orders_full = data["orders_full"]
products = data["products"]
reviews_products = data["reviews_products"]
reviews = data["reviews"]

# ─────────────────────────── Analysis ──────────────────────────────
kpis = get_kpis(orders_shipments, reviews)
delay_by_country = get_delay_by_country(orders_shipments)
top_delays = get_top_delay_bottlenecks(orders_shipments)
cancel_by_type = get_cancellation_by_product_type(orders_full)
sport_popularity = get_sport_type_popularity(products)
critical_feedback = get_critical_feedback(reviews_products)

# ─────────────────────────── Header ────────────────────────────────
st.markdown("""
<div class="main-header">
    <div>
        <h1>⚙️ owayo Smart Operations</h1>
        <p>AI-Driven Supply Chain & Customer Satisfaction Intelligence</p>
    </div>
    <div class="header-badge">LIVE DASHBOARD</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────── KPI Row ───────────────────────────────
col1, col2, col3 = st.columns(3)

with col1:
    delta_text = f"⬆ {kpis['cancelled_count']} cancelled orders" if kpis['cancelled_count'] > 0 else ""
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">📦</div>
        <div class="kpi-label">Avg Shipping Delay</div>
        <div class="kpi-value">{kpis['avg_delay']} days</div>
        <div class="kpi-delta negative">across {len(delay_by_country)} countries</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    rate_class = "positive" if kpis['success_rate'] >= 70 else "negative"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">✅</div>
        <div class="kpi-label">Order Success Rate</div>
        <div class="kpi-value">{kpis['success_rate']}%</div>
        <div class="kpi-delta {rate_class}">{kpis['total_orders'] - kpis['cancelled_count']} of {kpis['total_orders']} orders</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-icon">🚨</div>
        <div class="kpi-label">Active Issues</div>
        <div class="kpi-value">{kpis['active_issues']}</div>
        <div class="kpi-delta negative">{kpis['critical_reviews_count']} critical reviews + {kpis['cancelled_count']} cancellations</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────── Charts Row ────────────────────────────
st.markdown('<div class="section-header">📊 Operational Analytics</div>', unsafe_allow_html=True)

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    fig_delay = px.bar(
        delay_by_country,
        x="Country",
        y="Avg Delay (days)",
        title="Shipping Delays by Country",
        color="Avg Delay (days)",
        color_continuous_scale=[OWAYO_BLUE_LIGHT, OWAYO_ORANGE, "#FF4444"],
        text="Avg Delay (days)",
    )
    fig_delay.update_traces(
        textposition="outside",
        textfont_size=12,
        textfont_color="white",
        marker_line_width=0,
    )
    fig_delay.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.8)", family="Inter"),
        title_font=dict(size=16, color="white"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        coloraxis_showscale=False,
        margin=dict(t=50, b=40, l=40, r=20),
        height=400,
    )
    st.plotly_chart(fig_delay, use_container_width=True, key="delay_chart")

with chart_col2:
    fig_sport = px.pie(
        sport_popularity,
        values="Product Count",
        names="SportType",
        title="Product Catalog by Sport Type",
        color_discrete_sequence=[
            OWAYO_BLUE_LIGHT, OWAYO_ORANGE, OWAYO_ACCENT,
            "#8B5CF6", "#F43F5E", "#FBBF24", "#34D399",
        ],
        hole=0.42,
    )
    fig_sport.update_traces(
        textposition="inside",
        textinfo="label+percent",
        textfont_size=12,
        marker_line_width=2,
        marker_line_color=OWAYO_DARK,
    )
    fig_sport.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="rgba(255,255,255,0.8)", family="Inter"),
        title_font=dict(size=16, color="white"),
        legend=dict(font=dict(color="rgba(255,255,255,0.7)")),
        margin=dict(t=50, b=20, l=20, r=20),
        height=400,
    )
    st.plotly_chart(fig_sport, use_container_width=True, key="sport_chart")

# ─────────────────────────── Bottlenecks ───────────────────────────
st.markdown('<div class="section-header">🔍 Top 3 Bottlenecks</div>', unsafe_allow_html=True)

bn_col1, bn_col2 = st.columns(2)

with bn_col1:
    st.markdown('<div class="bottleneck-card"><h4>🌍 Longest Shipping Delays by Country</h4></div>', unsafe_allow_html=True)
    if len(top_delays) > 0:
        for i, row in top_delays.iterrows():
            bar_width = min(int((row["Avg Delay (days)"] / top_delays["Avg Delay (days)"].max()) * 100), 100)
            st.markdown(f"""
            <div style="margin: 0.6rem 0; padding: 0.6rem 1rem;
                        background: rgba(255,255,255,0.03); border-radius: 8px;
                        border-left: 3px solid {OWAYO_ORANGE};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: rgba(255,255,255,0.9); font-weight: 600;">{row['Country']}</span>
                    <span style="color: {OWAYO_ORANGE}; font-weight: 700;">{row['Avg Delay (days)']} days</span>
                </div>
                <div style="margin-top: 0.4rem; background: rgba(255,255,255,0.05); border-radius: 4px; height: 6px;">
                    <div style="width: {bar_width}%; height: 100%;
                                background: linear-gradient(90deg, {OWAYO_ORANGE}, #FF4444);
                                border-radius: 4px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

with bn_col2:
    st.markdown('<div class="bottleneck-card"><h4>📦 Highest Cancellation Rate by Product Type</h4></div>', unsafe_allow_html=True)
    if len(cancel_by_type) > 0:
        for i, row in cancel_by_type.iterrows():
            bar_width = min(int((row["Cancellation Rate (%)"] / cancel_by_type["Cancellation Rate (%)"].max()) * 100), 100)
            st.markdown(f"""
            <div style="margin: 0.6rem 0; padding: 0.6rem 1rem;
                        background: rgba(255,255,255,0.03); border-radius: 8px;
                        border-left: 3px solid {OWAYO_BLUE_LIGHT};">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="color: rgba(255,255,255,0.9); font-weight: 600;">{row['Type']}</span>
                    <span style="color: {OWAYO_BLUE_LIGHT}; font-weight: 700;">{row['Cancellation Rate (%)']}%</span>
                </div>
                <div style="margin-top: 0.4rem; background: rgba(255,255,255,0.05); border-radius: 4px; height: 6px;">
                    <div style="width: {bar_width}%; height: 100%;
                                background: linear-gradient(90deg, {OWAYO_BLUE_LIGHT}, #6366F1);
                                border-radius: 4px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────── AI Section ────────────────────────────
st.markdown('<div class="section-header">🤖 AI Executive Recommendations</div>', unsafe_allow_html=True)

with st.spinner("Generating AI-powered strategic roadmap…"):
    roadmap = generate_ai_roadmap(top_delays, cancel_by_type, critical_feedback)

st.markdown(f"""
<div class="ai-card">
    <h3>🧠 Strategic Roadmap — Powered by AI</h3>
</div>
""", unsafe_allow_html=True)

st.markdown(roadmap)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────── Critical Feedback ─────────────────────
with st.expander(f"⚠️ Critical Customer Feedback ({len(critical_feedback)} reviews rated 1-2 stars)", expanded=False):
    if len(critical_feedback) > 0:
        display_df = critical_feedback.rename(columns={
            "ReviewID": "Review #",
            "ProductID": "Product #",
            "Rating": "⭐ Rating",
            "Comment": "💬 Comment",
            "Type": "Product Type",
            "SportType": "Sport",
        })
        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=400,
        )
    else:
        st.info("No critical feedback found — great news! 🎉")

# ─────────────────────────── Footer ────────────────────────────────
st.markdown("""
<div class="footer">
    <span>owayo Smart Operations • Built for PM Portfolio • Data-Driven Decision Making</span>
</div>
""", unsafe_allow_html=True)
