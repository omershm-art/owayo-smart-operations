"""
ai_insights.py — LLM integration for Strategic Roadmap generation.
Uses Google Gemini API via st.secrets. Includes a static fallback.
"""

import streamlit as st
import pandas as pd
import google.generativeai as genai


SYSTEM_PROMPT = """You are a Senior Product Manager at owayo, a global custom sportswear company.
You are presenting to the VP of Operations. Be concise, data-driven, and strategic.
Format each point as:
**Problem →** [what's broken]
**Evidence →** [the data that proves it]
**Recommended Action →** [specific, measurable next step]
"""

USER_PROMPT_TEMPLATE = """Based on our latest operational data, generate a 3-point Strategic Roadmap to improve delivery reliability and product quality.

Here is the data summary:

### Shipping Delays by Country (Avg Days)
{delay_table}

### Cancellation Rates by Product Type
{cancellation_table}

### Sample Critical Customer Reviews (Rating 1-2)
{reviews_text}

Please provide exactly 3 strategic recommendations in the Problem → Evidence → Recommended Action format.
Each recommendation should be actionable and prioritized by customer impact.
"""


def _build_prompt(delay_df: pd.DataFrame, cancel_df: pd.DataFrame, critical_reviews: pd.DataFrame) -> str:
    """Build the user prompt from analysis DataFrames."""
    delay_table = delay_df.to_string(index=False) if len(delay_df) > 0 else "No delay data available."

    cancellation_table = cancel_df.to_string(index=False) if len(cancel_df) > 0 else "No cancellation data available."

    # Sample up to 10 critical reviews
    sample = critical_reviews.head(10)
    if len(sample) > 0:
        reviews_lines = []
        for _, row in sample.iterrows():
            product_info = f"[{row.get('Type', 'N/A')} / {row.get('SportType', 'N/A')}]"
            reviews_lines.append(f"- Rating {row['Rating']}/5 {product_info}: \"{row['Comment']}\"")
        reviews_text = "\n".join(reviews_lines)
    else:
        reviews_text = "No critical reviews found."

    return USER_PROMPT_TEMPLATE.format(
        delay_table=delay_table,
        cancellation_table=cancellation_table,
        reviews_text=reviews_text,
    )


def generate_ai_roadmap(delay_df: pd.DataFrame, cancel_df: pd.DataFrame, critical_reviews: pd.DataFrame) -> str:
    """Call Gemini to generate the Strategic Roadmap. Falls back to static insights on error."""
    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        if not api_key or api_key == "your-api-key-here":
            return _static_fallback(delay_df, cancel_df, critical_reviews)

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-flash-latest")

        user_prompt = _build_prompt(delay_df, cancel_df, critical_reviews)
        full_prompt = SYSTEM_PROMPT + "\n\n" + user_prompt

        response = model.generate_content(full_prompt)

        return response.text

    except Exception:
        # Silently fall back to static insights — no error shown to users
        return _static_fallback(delay_df, cancel_df, critical_reviews)


def _static_fallback(delay_df: pd.DataFrame, cancel_df: pd.DataFrame, critical_reviews: pd.DataFrame) -> str:
    """Generate static insights when the LLM API is unavailable."""

    # Extract top country and product type from data
    top_country = delay_df.iloc[0]["Country"] if len(delay_df) > 0 else "Unknown"
    top_delay = delay_df.iloc[0]["Avg Delay (days)"] if len(delay_df) > 0 else "N/A"
    top_product = cancel_df.iloc[0]["Type"] if len(cancel_df) > 0 else "Unknown"
    top_cancel_rate = cancel_df.iloc[0]["Cancellation Rate (%)"] if len(cancel_df) > 0 else "N/A"
    n_critical = len(critical_reviews)

    return f"""---

### 1. Shipping Reliability in {top_country}

**Problem →** Shipments to {top_country} have the longest average delay in our network.

**Evidence →** Average delay of **{top_delay} days**, significantly above the global mean.

**Recommended Action →** Negotiate SLAs with regional carriers in {top_country} and introduce a shipment-tracking notification system to manage customer expectations proactively.

---

### 2. High Cancellation Rate for {top_product}

**Problem →** The "{top_product}" product category has the highest order cancellation rate.

**Evidence →** Cancellation rate of **{top_cancel_rate}%**, indicating product-market fit or fulfillment issues.

**Recommended Action →** Conduct a root-cause analysis: audit the product listing for size/image accuracy, review return-reason data, and A/B test improved product descriptions over 4 weeks.

---

### 3. Customer Satisfaction at Risk

**Problem →** A significant volume of critical negative feedback signals systemic quality issues.

**Evidence →** **{n_critical} reviews** rated 1-2 stars across multiple product types and sport categories.

**Recommended Action →** Implement a closed-loop feedback system: auto-flag 1-2 star reviews for CS follow-up within 24 hours and feed recurring complaint themes into the quarterly product improvement sprint.
"""
