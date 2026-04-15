import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd

# ---------- FUNCTIONS ----------
def fetch_page(url):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except:
        return None


def clean_text(text):
    blacklist = ["advertisement", "subscribe", "live", "sign in"]
    return text and len(text) > 25 and text.lower() not in blacklist


def parse_headlines(html):
    soup = BeautifulSoup(html, "html.parser")
    headlines = []

    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = tag.get_text(strip=True)
        if clean_text(text) and text not in headlines:
            headlines.append(text)

    if len(headlines) < 10:
        for tag in soup.find_all("a"):
            text = tag.get_text(strip=True)
            if clean_text(text) and text not in headlines:
                headlines.append(text)

    return headlines


def summarize(headlines):
    return " ".join(headlines[:3])


# ---------- CATEGORY ----------
category_urls = {
    "🌍 World": ["https://www.bbc.com/news", "https://edition.cnn.com"],
    "🏏 Sports": ["https://www.bbc.com/sport", "https://www.espncricinfo.com"],
    "💻 Tech": ["https://www.theverge.com/tech", "https://techcrunch.com"]
}

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="AI News Dashboard", layout="wide")

# ---------- PREMIUM CSS ----------
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.card {
    padding: 18px;
    border-radius: 12px;
    background: linear-gradient(145deg, #1f1f1f, #2a2a2a);
    margin: 10px 0;
    color: white;
    font-size: 16px;
    transition: 0.3s;
}
.card:hover {
    transform: scale(1.03);
    background: #333;
}
.title {
    text-align: center;
    font-size: 40px;
    font-weight: bold;
    color: #00c6ff;
}
.section {
    margin-top: 30px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown('<div class="title">📰  News Dashboard</div>', unsafe_allow_html=True)

# ---------- CONTROLS ----------
col1, col2, col3 = st.columns(3)

with col1:
    category = st.selectbox("📂 Category", ["🌍 World", "🏏 Sports", "💻 Tech"])

with col2:
    count = st.slider("🧮 Headlines", 1, 20, 5)

with col3:
    search_query = st.text_input("🔍 Search")

custom_urls = st.text_area("🌐 Custom URLs (optional)")

# ---------- BUTTON ----------
if st.button("🚀 Fetch News"):

    urls = category_urls[category] if not custom_urls.strip() else [u.strip() for u in custom_urls.split(",")]

    all_headlines = []

    st.markdown('<div class="section"><h3>📰 Headlines</h3></div>', unsafe_allow_html=True)

    cols = st.columns(2)

    for url in urls:
        html = fetch_page(url)

        if html:
            headlines = parse_headlines(html)

            for i, h in enumerate(headlines[:count]):
                if search_query.lower() in h.lower():
                    with cols[i % 2]:
                        st.markdown(f'<div class="card">{h}</div>', unsafe_allow_html=True)

            all_headlines.extend(headlines)

    # ---------- COMBINED ----------
    st.markdown('<div class="section"><h3>📊 Combined Headlines</h3></div>', unsafe_allow_html=True)

    unique = list(dict.fromkeys(all_headlines))

    for i, h in enumerate(unique[:10], 1):
        if search_query.lower() in h.lower():
            st.write(f"{i}. {h}")

    st.success(f"✅ Total headlines: {len(unique)}")

    # ---------- CSV ----------
    if unique:
        df = pd.DataFrame({"Headlines": unique})

        st.download_button(
            "📥 Download CSV",
            df.to_csv(index=False),
            "news.csv"
        )


    if st.button("🧠 Generate AI Summary"):
        st.info(summarize(unique)) 