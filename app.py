import time
import math
import hashlib
from datetime import datetime, timedelta, timezone
from urllib.parse import quote_plus

import streamlit as st
import feedparser
import yaml
import yfinance as yf

# ---------- Page setup ----------
st.set_page_config(
    page_title="Morning Pulse",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Helpers ----------
def load_sources():
    try:
        with open("sources.yaml", "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except FileNotFoundError:
        data = {}

    # Defaults if file missing/empty
    defaults = {
        "general": [
            "https://news.google.com/rss?hl=en-CA&gl=CA&ceid=CA:en",
            "https://www.apnews.com/apf-topnews?output=rss",
            "https://feeds.bbci.co.uk/news/rss.xml",
        ],
        "tech": [
            "https://news.google.com/rss/headlines/section/technology?hl=en&gl=CA&ceid=CA:en",
            "https://feeds.arstechnica.com/arstechnica/index/",
            "https://www.theverge.com/rss/index.xml",
            "https://feeds.feedburner.com/Techcrunch",
            "https://www.wired.com/feed/rss",
        ],
        "economy_finance": [
            "https://news.google.com/rss/search?q=economy%20OR%20inflation%20OR%20interest%20rates&hl=en-CA&gl=CA&ceid=CA:en",
            "https://www.reuters.com/finance/rss",
            "https://www.ft.com/?format=rss",  # FT headline feed (may show summaries)
            "https://www.cnbc.com/id/100003114/device/rss/rss.html",
        ],
        "robotics_ai": [
            "https://news.google.com/rss/search?q=robotics%20OR%20robots%20OR%20robot%20%22IEEE%20Spectrum%22&hl=en-CA&gl=CA&ceid=CA:en",
            "https://spectrum.ieee.org/rss/robotics",
            "https://www.roboticsbusinessreview.com/feed/",
            "https://www.nature.com/subjects/robotics.rss",
        ],
    }
    # Merge defaults (do not overwrite user's custom)
    for k, v in defaults.items():
        if k not in data or not isinstance(data[k], list) or len(data[k]) == 0:
            data[k] = v
    # Other config defaults
    data.setdefault("watchlist", ["NVDA", "AAPL", "MSFT", "TSLA", "BTC-USD", "ETH-USD", "^GSPC", "^IXIC"])
    data.setdefault("items_per_feed", 8)
    return data

def human_time_ago(dt: datetime) -> str:
    if not isinstance(dt, datetime):
        return ""
    now = datetime.now(timezone.utc)
    diff = now - dt.astimezone(timezone.utc)
    seconds = int(diff.total_seconds())
    if seconds < 60:
        return f"{seconds}s ago"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes}m ago"
    hours = minutes // 60
    if hours < 24:
        return f"{hours}h ago"
    days = hours // 24
    if days < 7:
        return f"{days}d ago"
    weeks = days // 7
    if weeks < 5:
        return f"{weeks}w ago"
    months = days // 30
    if months < 12:
        return f"{months}mo ago"
    years = days // 365
    return f"{years}y ago"

def parse_dt(entry):
    # Try various fields from feedparser
    for key in ("published_parsed", "updated_parsed", "created_parsed"):
        if key in entry and entry[key]:
            try:
                return datetime(*entry[key][:6], tzinfo=timezone.utc)
            except Exception:
                pass
    # Some feeds put a timestamp-like string in 'published'/'updated'
    for key in ("published", "updated"):
        if key in entry:
            try:
                # Let feedparser parse into time struct first
                parsed = feedparser._parse_date(entry[key])
                if parsed:
                    return datetime(*parsed[:6], tzinfo=timezone.utc)
            except Exception:
                continue
    return None

@st.cache_data(show_spinner=False, ttl=60*5)
def fetch_feed(url: str, max_items: int = 8):
    try:
        d = feedparser.parse(url)
        items = []
        for e in d.entries[: max_items * 2]:  # grab extras in case of missing dates
            dt = parse_dt(e) or datetime.now(timezone.utc)
            items.append({
                "title": e.get("title", "(no title)"),
                "link": e.get("link", ""),
                "source": d['feed'].get("title", ""),
                "published": dt,
                "summary": e.get("summary", ""),
            })
        return items[:max_items]
    except Exception as ex:
        return []

def get_all_articles(feed_urls, max_items, max_age_hours=None):
    articles = []
    seen = set()
    for url in feed_urls:
        for item in fetch_feed(url, max_items=max_items):
            key = hashlib.md5((item["title"] + item["link"]).encode("utf-8")).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            if max_age_hours is not None:
                if item["published"] and (datetime.now(timezone.utc) - item["published"]).total_seconds() > max_age_hours * 3600:
                    continue
            articles.append(item)
    # Sort newest first
    articles.sort(key=lambda x: x["published"] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
    return articles

def fetch_quote(ticker: str):
    try:
        t = yf.Ticker(ticker)
        info = t.history(period="2d", interval="1d")
        if info is None or info.empty:
            return None
        latest = info.tail(1)["Close"].iloc[0]
        if len(info) >= 2:
            prev = info["Close"].iloc[0]
        else:
            prev = latest
        change = latest - prev
        pct = (change / prev) * 100 if prev else 0.0
        return {"ticker": ticker, "price": float(latest), "change": float(change), "pct": float(pct)}
    except Exception:
        return None

@st.cache_data(show_spinner=False, ttl=60)
def fetch_quotes(tickers):
    out = []
    for tk in tickers:
        q = fetch_quote(tk.strip())
        if q:
            out.append(q)
    return out

def metric_delta_str(change, pct):
    sign = "▲" if change >= 0 else "▼"
    return f"{sign} {change:+.2f} ({pct:+.2f}%)"

# ---------- Load config ----------
cfg = load_sources()

# ---------- Sidebar ----------
st.sidebar.title("⚙️ Settings")

default_watch = cfg.get("watchlist", [])
watchlist_csv = st.sidebar.text_input("Watchlist (comma-separated tickers)", value=", ".join(default_watch))
watchlist = [w.strip() for w in watchlist_csv.split(",") if w.strip()]

items_per_feed = st.sidebar.slider("Articles per source", min_value=3, max_value=15, value=int(cfg.get("items_per_feed", 8)), step=1)
max_age_opt = st.sidebar.selectbox("Show items from the last…", options=["24 hours", "12 hours", "6 hours", "All time"], index=0)
max_age_hours = None if max_age_opt == "All time" else int(max_age_opt.split()[0])

st.sidebar.markdown("---")
st.sidebar.write("**Feeds** (edit `sources.yaml` to customize):")
st.sidebar.caption("You can also paste extra RSS URLs below (one per line).")
extra_feeds = st.sidebar.text_area("Extra RSS URLs", value="")

if st.sidebar.button("Refresh now"):
    st.cache_data.clear()

st.sidebar.markdown("---")
st.sidebar.caption("Dark mode is on by default. Change theme in `.streamlit/config.toml`.")

# ---------- Header ----------
st.markdown("# 🌓 Morning Pulse")
st.caption("A fast, dark, personal 'morning dashboard' for tech • economy/finance • robotics • general news")

# ---------- Markets snapshot ----------
st.subheader("Markets snapshot")
quotes = fetch_quotes(watchlist)
if not quotes:
    st.info("No quotes fetched yet. Check your internet connection or adjust the watchlist.")
else:
    cols = st.columns(min(len(quotes), 6) or 1)
    for i, q in enumerate(quotes[:6]):
        with cols[i % len(cols)]:
            st.metric(label=q["ticker"], value=f'{q["price"]:.2f}', delta=metric_delta_str(q["change"], q["pct"]))

    if len(quotes) > 6:
        with st.expander("More tickers"):
            for q in quotes[6:]:
                st.metric(label=q["ticker"], value=f'{q["price"]:.2f}', delta=metric_delta_str(q["change"], q["pct"]))

# ---------- News Sections ----------
sections = [
    ("🔥 Top & General", cfg["general"]),
    ("💻 Tech", cfg["tech"]),
    ("💹 Economy & Finance", cfg["economy_finance"]),
    ("🤖 Robotics & AI", cfg["robotics_ai"]),
]

tabs = st.tabs([s[0] for s in sections])

for tab, (label, feeds) in zip(tabs, sections):
    with tab:
        articles = get_all_articles(feeds + [u.strip() for u in extra_feeds.splitlines() if u.strip()], max_items=items_per_feed, max_age_hours=max_age_hours)
        if not articles:
            st.warning("No articles found right now. Try changing the time window or refreshing.")
            continue
        for a in articles:
            # Each article block
            pub = human_time_ago(a["published"]) if a["published"] else ""
            source = f" · {a['source']}" if a.get("source") else ""
            st.markdown(f"**[{a['title']}]({a['link']})**  \n<span style='opacity:0.7;font-size:0.9em'>{pub}{source}</span>", unsafe_allow_html=True)
            # Optional summary preview (truncated)
            if a.get("summary"):
                sm = a["summary"]
                if len(sm) > 240:
                    sm = sm[:240].rsplit(" ", 1)[0] + "…"
                with st.expander("Summary", expanded=False):
                    st.write(sm, unsafe_allow_html=True)
            st.divider()

# ---------- Footer ----------
now_local = datetime.now().strftime("%Y-%m-%d %H:%M")
st.caption(f"Last updated: {now_local}.  •  Tip: pin this tab as your browser home or add the start script to system startup.")
