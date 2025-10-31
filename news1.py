"""
Streamlit App: Fetch Recent News for All F&O Stocks (1 Week, 1 Month, 3 Months, 6 Months)
USING GOOGLE NEWS API (Custom Search API)

✅ You must create a Google Custom Search API key and Search Engine ID (CX)
Guide: https://developers.google.com/custom-search/v1/overview

✅ Save this file as: streamlit_fn_o_news.py
✅ Run using: streamlit run streamlit_fn_o_news.py
✅ Push this file to GitHub

NOTE: Google News API does NOT directly give date-filtered results, so this script manually filters by published date returned in the API results if available.
"""

import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta

# -------------------------
# CONFIG
# -------------------------
st.set_page_config(page_title="F&O Stocks News Fetcher", layout="wide")
st.title("📰 F&O Stocks – Recent News Fetcher (Google Custom Search API)")

st.markdown("""
This Streamlit app fetches **recent news for all F&O stocks** using **Google Custom Search API**.
You can filter news by:
- 1 Week
- 1 Month
- 3 Months
- 6 Months

### ✅ Requirements
1. Google API Key
2. Google Custom Search Engine ID (CX)
""")

# -------------------------
# API Inputs
# -------------------------
api_key = st.text_input("Enter your Google API Key", type="password")
cx = st.text_input("Enter your Search Engine ID (CX)")

# -------------------------
# Load NSE F&O stock list
# (Static list – can be replaced with NSE API if needed)
# -------------------------
fno_stocks = [
    "RELIANCE", "HDFCBANK", "ICICIBANK", "INFY", "TCS", "HDFC", "SBIN", "KOTAKBANK", "LT", "ITC",
    "AXISBANK", "BAJFINANCE", "MARUTI", "HCLTECH", "WIPRO", "HDFCLIFE", "ULTRACEMCO", "ASIANPAINT",
    "SUNPHARMA", "TITAN", "NESTLEIND", "BAJAJFINSV", "TECHM", "ONGC", "POWERGRID", "NTPC", "JSWSTEEL",
    "TATAMOTORS", "ADANIPORTS", "GRASIM", "SBILIFE", "EICHERMOT", "BRITANNIA", "HINDALCO"
]

# -------------------------
# Date Filters
# -------------------------
filter_choice = st.selectbox(
    "Select News Time Range", [
        "Last 1 Week", "Last 1 Month", "Last 3 Months", "Last 6 Months"
    ]
)

# Convert filter to days
filter_days_map = {
    "Last 1 Week": 7,
    "Last 1 Month": 30,
    "Last 3 Months": 90,
    "Last 6 Months": 180
}

max_days = filter_days_map[filter_choice]
cutoff_date = datetime.utcnow() - timedelta(days=max_days)

# -------------------------
# Google API Fetch Function
# -------------------------
def fetch_news(stock):
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": api_key,
        "cx": cx,
        "q": f"{stock} stock news",
        "num": 10
    }

    response = requests.get(url, params=params)
    if response.status_code != 200:
        return []

    data = response.json()
    items = data.get("items", [])

    cleaned_news = []
    for item in items:
        published = item.get("pagemap", {}).get("newsarticle", [{}])[0].get("datepublished", None)

        # If date exists, filter
        if published:
            try:
                pub_date = datetime.fromisoformat(published.replace("Z", ""))
                if pub_date < cutoff_date:
                    continue
            except:
                pass  # Ignore invalid date

        cleaned_news.append({
            "Stock": stock,
            "Title": item.get("title"),
            "Link": item.get("link"),
            "Snippet": item.get("snippet"),
            "Published": published
        })

    return cleaned_news

# -------------------------
# Fetch News Button
# -------------------------
if st.button("Fetch News for All F&O Stocks"):
    if not api_key or not cx:
        st.error("❌ Please enter API Key and CX ID first.")
    else:
        all_news = []
        progress = st.progress(0)

        for i, stock in enumerate(fno_stocks):
            news_list = fetch_news(stock)
            all_news.extend(news_list)
            progress.progress((i + 1) / len(fno_stocks))

        if all_news:
            df = pd.DataFrame(all_news)
            st.success(f"✅ Fetched {len(df)} news articles after filtering!")
            st.dataframe(df, height=500)

            # Download button
            csv = df.to_csv(index=False)
            st.download_button(
                label="Download News CSV",
                data=csv,
                file_name="fn_o_news.csv",
                mime="text/csv"
            )
        else:
            st.warning("⚠ No news found with selected filters.")

st.caption("This tool is for educational purpose only. Does not provide financial advice.")
