"""Sahulat data analytics dashboard."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).resolve().parent
FILES = {
    "Bookings": "bookings_cleaned.csv",
    "Customers": "customers_cleaned.csv",
    "Payments": "payments_cleaned.csv",
}
RAW_FILES = {
    "Bookings": "bookings_messy.csv",
    "Customers": "customers_messy.csv",
    "Payments": "payments_messy.csv",
}
COLORS = ["#0F766E", "#14B8A6", "#F59E0B", "#64748B", "#EC4899", "#3B82F6"]

st.set_page_config(page_title="Sahulat | Analytics", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background:linear-gradient(180deg,#F4F8F6 0%,#F7F9F8 48%,#F2F6F4 100%); color:#172B2A; }
[data-testid="stHeader"] { background:rgba(244,248,246,.8); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#103B39 0%,#0A2E2D 100%); border-right:1px solid #ffffff14; }
[data-testid="stSidebar"] * { color: #E8F5F2; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { padding:8px 10px; border-radius:9px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#ffffff12; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#B6D1CC; }
[data-testid="stSidebar"] [data-testid="stDownloadButton"] button { border:1px solid #ffffff25; background:#ffffff0d; }
h1,h2,h3 { font-family: 'Manrope',sans-serif; color:#163C39; }
.eyebrow { color:#0F766E; letter-spacing:.12em; text-transform:uppercase; font-size:.72rem; font-weight:700; }
.subtle { color:#667876; }
[data-testid="stMetric"] { background:linear-gradient(145deg,#fff 0%,#FAFCFB 100%); padding:19px 20px; border:1px solid #E2EBE8; border-radius:16px; box-shadow:0 5px 18px #163c390a; min-height:112px; }
[data-testid="stMetricLabel"] { color:#667876; }
[data-testid="stMetricValue"] { color:#163C39; font-family:'Manrope',sans-serif; }
div[data-testid="stPlotlyChart"] { background:white; border:1px solid #E2EBE8; border-radius:16px; padding:8px; box-shadow:0 5px 18px #163c3908; }
section[data-testid="stSidebar"] .stDownloadButton button { width:100%; }
.hero { position:relative; overflow:hidden; padding:27px 30px 25px; margin:10px 0 22px; border-radius:20px; color:white; background:linear-gradient(115deg,#103B39 0%,#0E756B 64%,#25A590 100%); box-shadow:0 14px 32px #0b514327; }
.hero:after { content:""; position:absolute; width:250px; height:250px; right:-48px; top:-128px; border-radius:50%; border:1px solid #ffffff25; box-shadow:0 0 0 24px #ffffff09,0 0 0 50px #ffffff06; }
.hero .eyebrow { color:#B4EEE1; }
.hero h1 { color:white; font-size:2rem; margin:.35rem 0 .25rem; }
.hero p { color:#D5ECE7; margin:0; max-width:740px; }
.section-label { color:#81918D; font-size:.75rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; margin:8px 0 11px; }
[data-testid="stDataFrame"] { border:1px solid #E4ECE9; border-radius:12px; overflow:hidden; }
@media(max-width:700px){ .hero{padding:22px}.hero h1{font-size:1.6rem} }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_csv(name):
    path = ROOT / name
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path, low_memory=False)
    except Exception as exc:
        st.error(f"Could not read {name}: {exc}")
        return pd.DataFrame()


def has(df, col):
    return col in df.columns


def as_dates(df, col):
    if has(df, col):
        return pd.to_datetime(df[col], errors="coerce")
    return pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")


def money(value):
    return "—" if pd.isna(value) else f"PKR {value:,.0f}"


def chart_layout(fig, height=360):
    fig.update_layout(height=height, margin=dict(l=20, r=20, t=55, b=20),
                      font=dict(family="DM Sans", color="#435956"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
                      title_font=dict(size=17, color="#173F3B"),
                      legend_title_text="")
    fig.update_xaxes(showgrid=False, linecolor="#E5ECE9")
    fig.update_yaxes(gridcolor="#EEF2F0", zeroline=False)
    return fig


data = {key: load_csv(name) for key, name in FILES.items()}
raw = {key: load_csv(name) for key, name in RAW_FILES.items()}
bookings, customers, payments = data["Bookings"], data["Customers"], data["Payments"]

with st.sidebar:
    st.markdown("# ◈ Sahulat")
    st.caption("DATA INTELLIGENCE")
    st.divider()
    page = st.radio("Workspace", ["Overview", "Booking Analysis", "Customer Analysis", "Payment Analysis", "Price Analysis", "Data Quality"], label_visibility="collapsed")
    st.divider()
    st.markdown("**Explore data**")
    date_col = "booked_at" if has(bookings, "booked_at") else None
    date_series = as_dates(bookings, date_col) if date_col else pd.Series(dtype="datetime64[ns]")
    valid_dates = date_series.dropna()
    date_range = None
    if not valid_dates.empty:
        date_range = st.date_input("Booking date", value=(valid_dates.min().date(), valid_dates.max().date()), min_value=valid_dates.min().date(), max_value=valid_dates.max().date())
    area_options = sorted(bookings["area"].dropna().astype(str).unique()) if has(bookings, "area") else []
    selected_areas = st.multiselect("Area", area_options, placeholder="All areas")
    status_options = sorted(bookings["status"].dropna().astype(str).unique()) if has(bookings, "status") else []
    selected_status = st.multiselect("Booking status", status_options, placeholder="All statuses")
    st.divider()
    st.markdown("**Cleaned data downloads**")
    for label, filename in FILES.items():
        path = ROOT / filename
        if path.exists():
            st.download_button(f"Download {label}", path.read_bytes(), file_name=filename, mime="text/csv", key=f"download_{label}")

# Shared filtered booking view. Invalid dates remain visible unless date bounds are chosen.
bf = bookings.copy()
if not bf.empty:
    if selected_areas and has(bf, "area"):
        bf = bf[bf["area"].astype(str).isin(selected_areas)]
    if selected_status and has(bf, "status"):
        bf = bf[bf["status"].astype(str).isin(selected_status)]
    if date_range and isinstance(date_range, (tuple, list)) and len(date_range) == 2 and date_col:
        dates = as_dates(bf, date_col)
        bf = bf[dates.isna() | dates.dt.date.between(date_range[0], date_range[1])]
cf = customers.copy()
if selected_areas and has(cf, "area"):
    cf = cf[cf["area"].astype(str).isin(selected_areas)]
pf = payments.copy()
if date_range and isinstance(date_range, (tuple, list)) and len(date_range) == 2 and has(pf, "paid_at"):
    pdts = as_dates(pf, "paid_at")
    pf = pf[pdts.isna() | pdts.dt.date.between(date_range[0], date_range[1])]


def heading(kicker, title, description):
    st.markdown(f'<section class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{description}</p></section>', unsafe_allow_html=True)


def price_values(frame):
    if not has(frame, "quoted_price_pkr"):
        return pd.Series(dtype=float)
    vals = pd.to_numeric(frame["quoted_price_pkr"].astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce")
    return vals[vals.notna() & (vals >= 0)]


if page == "Overview":
    heading("SAHULAT  /  PERFORMANCE", "Business overview", "A clear view of service demand, customer reach, payment activity and booking value.")
    if not any(not frame.empty for frame in data.values()):
        st.error("Cleaned CSV files are missing or empty. Place bookings_cleaned.csv, customers_cleaned.csv and payments_cleaned.csv beside app.py.")
    prices = price_values(bf)
    completed = int(bf["status"].astype(str).str.casefold().eq("completed").sum()) if has(bf, "status") else None
    cancelled = int(bf["status"].astype(str).str.contains("cancel", case=False, na=False).sum()) if has(bf, "status") else None
    st.markdown('<div class="section-label">At a glance</div>', unsafe_allow_html=True)
    k = st.columns(3)
    k[0].metric("Total bookings", f"{len(bf):,}")
    k[1].metric("Total customers", f"{len(cf):,}")
    k[2].metric("Total payments", f"{len(pf):,}")
    k = st.columns(3)
    k[0].metric("Completed bookings", f"{completed:,}" if completed is not None else "—")
    k[1].metric("Cancelled bookings", f"{cancelled:,}" if cancelled is not None else "—")
    k[2].metric("Average booking price", money(prices.mean()) if len(prices) else "—")
    left, right = st.columns(2)
    if has(bf, "status"):
        counts = bf["status"].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Bookings")
        left.plotly_chart(chart_layout(px.pie(counts, names="Status", values="Bookings", hole=.58, color_discrete_sequence=COLORS, title="Booking status distribution")), width="stretch")
    if date_col:
        trend = bf.assign(_date=as_dates(bf, date_col).dt.to_period("M").astype(str)).query("_date != 'NaT'").groupby("_date").size().rename("Bookings").reset_index()
        right.plotly_chart(chart_layout(px.line(trend, x="_date", y="Bookings", markers=True, title="Bookings over time", labels={"_date":"Month"}, color_discrete_sequence=COLORS)), width="stretch")
    elif not has(bf, "status"):
        st.info("Booking status and trend charts need status and booked_at columns.")

elif page == "Booking Analysis":
    heading("DEMAND", "Booking analysis", "Understand booking status, timing and where customers request services.")
    left, right = st.columns(2)
    if has(bf, "status"):
        counts = bf["status"].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Bookings")
        left.plotly_chart(chart_layout(px.pie(counts, names="Status", values="Bookings", hole=.5, color_discrete_sequence=COLORS, title="Booking status distribution")), width="stretch")
    if date_col:
        trend = bf.assign(Month=as_dates(bf, date_col).dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Bookings").reset_index()
        right.plotly_chart(chart_layout(px.line(trend, x="Month", y="Bookings", markers=True, title="Booking trends over time", color_discrete_sequence=COLORS)), width="stretch")
    if has(bf, "area"):
        areas = bf["area"].fillna("Missing").astype(str).value_counts().rename_axis("Area").reset_index(name="Bookings")
        st.plotly_chart(chart_layout(px.bar(areas.sort_values("Bookings").tail(10), x="Bookings", y="Area", orientation="h", title="Top 10 areas by booking count", color="Bookings", color_continuous_scale=["#B7E4DC", "#0F766E"])), width="stretch")
    if bf.empty:
        st.info("No bookings match the selected filters.")

elif page == "Customer Analysis":
    heading("PEOPLE", "Customer analysis", "Explore customer demographics, language preferences and geographic reach.")
    st.metric("Customers in selected areas", f"{len(cf):,}")
    left, right = st.columns(2)
    if has(cf, "gender"):
        g = cf["gender"].fillna("Missing").astype(str).value_counts().rename_axis("Gender").reset_index(name="Customers")
        left.plotly_chart(chart_layout(px.pie(g, names="Gender", values="Customers", hole=.5, title="Gender distribution", color_discrete_sequence=COLORS)), width="stretch")
    if has(cf, "preferred_language"):
        lang = cf["preferred_language"].fillna("Missing").astype(str).value_counts().rename_axis("Language").reset_index(name="Customers")
        right.plotly_chart(chart_layout(px.bar(lang, x="Language", y="Customers", title="Preferred language", color="Customers", color_continuous_scale=["#B7E4DC", "#0F766E"])), width="stretch")
    if has(cf, "area"):
        areas = cf["area"].fillna("Missing").astype(str).value_counts().rename_axis("Area").reset_index(name="Customers")
        st.plotly_chart(chart_layout(px.bar(areas.sort_values("Customers").tail(15), x="Customers", y="Area", orientation="h", title="Customer distribution by area", color="Customers", color_continuous_scale=["#B7E4DC", "#0F766E"])), width="stretch")
    if cf.empty:
        st.info("No customers match the selected area filter.")

elif page == "Payment Analysis":
    heading("TRANSACTIONS", "Payment analysis", "Review payment records, transaction methods, status and amounts where available.")
    st.metric("Payment records in view", f"{len(pf):,}")
    left, right = st.columns(2)
    status_col = next((c for c in ["status", "payment_status"] if has(pf, c)), None)
    method_col = next((c for c in ["method", "payment_method"] if has(pf, c)), None)
    if status_col:
        s = pf[status_col].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Records")
        left.plotly_chart(chart_layout(px.pie(s, names="Status", values="Records", hole=.5, title="Payment status distribution", color_discrete_sequence=COLORS)), width="stretch")
    else:
        left.info("Payment status is not present in this dataset.")
    if method_col:
        m = pf[method_col].fillna("Missing").astype(str).value_counts().rename_axis("Method").reset_index(name="Records")
        right.plotly_chart(chart_layout(px.bar(m, x="Method", y="Records", title="Payment method distribution", color="Records", color_continuous_scale=["#B7E4DC", "#0F766E"])), width="stretch")
    else:
        right.info("Payment method is not present in this dataset.")
    amount_col = next((c for c in ["amount_pkr", "amount", "payment_amount"] if has(pf, c)), None)
    if amount_col:
        amounts = pd.to_numeric(pf[amount_col].astype(str).str.replace(r"[^0-9.\-]", "", regex=True), errors="coerce").dropna()
        st.metric("Average payment amount", money(amounts.mean()) if len(amounts) else "—")
        hist = pd.DataFrame({"Amount (PKR)": amounts})
        st.plotly_chart(chart_layout(px.histogram(hist, x="Amount (PKR)", nbins=30, title="Payment amount distribution", color_discrete_sequence=COLORS)), width="stretch")
    else:
        st.info("No payment amount column is available.")

elif page == "Price Analysis":
    heading("PRICING", "Price analysis", "Explore the distribution and spread of quoted booking prices.")
    p = price_values(bf)
    if len(p):
        q1, q3 = p.quantile(.25), p.quantile(.75)
        low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
        outliers = p[(p < low) | (p > high)]
        k = st.columns(4)
        k[0].metric("Average", money(p.mean()))
        k[1].metric("Median", money(p.median()))
        k[2].metric("Minimum", money(p.min()))
        k[3].metric("Maximum", money(p.max()))
        left, right = st.columns([2, 1])
        left.plotly_chart(chart_layout(px.histogram(pd.DataFrame({"Price (PKR)": p}), x="Price (PKR)", nbins=35, title="Booking price distribution", color_discrete_sequence=COLORS)), width="stretch")
        right.metric("IQR outliers", f"{len(outliers):,}")
        right.caption(f"Values below {money(low)} or above {money(high)} using the 1.5×IQR rule.")
        right.plotly_chart(chart_layout(px.box(pd.DataFrame({"Price (PKR)": p}), y="Price (PKR)", title="Price spread", color_discrete_sequence=COLORS), 300), width="stretch")
    else:
        st.info("A valid quoted_price_pkr column is needed for price analysis.")

else:
    heading("TRUST & COVERAGE", "Data quality", "Inspect missing values, duplicates, data types and available before/after row counts.")
    for label, frame in data.items():
        st.subheader(label)
        if frame.empty:
            st.warning(f"{FILES[label]} is missing or empty.")
            continue
        raw_frame = raw[label]
        summary = pd.DataFrame({"Metric": ["Rows", "Columns", "Duplicate rows", "Missing cells", "Missing columns"],
                                "Cleaned": [len(frame), len(frame.columns), int(frame.duplicated().sum()), int(frame.isna().sum().sum()), 0],
                                "Before cleaning": [len(raw_frame) if not raw_frame.empty else None, len(raw_frame.columns) if not raw_frame.empty else None, int(raw_frame.duplicated().sum()) if not raw_frame.empty else None, int(raw_frame.isna().sum().sum()) if not raw_frame.empty else None, 0]})
        st.dataframe(summary, hide_index=True, width="stretch")
        if not raw_frame.empty:
            st.caption(f"Rows: {len(raw_frame):,} → {len(frame):,} ({len(frame)-len(raw_frame):+,}); columns: {len(raw_frame.columns)} → {len(frame.columns)}")
        types = pd.DataFrame({"Column": frame.columns, "Data type": [str(t) for t in frame.dtypes], "Missing": [int(frame[c].isna().sum()) for c in frame.columns], "Missing %": [(frame[c].isna().mean() * 100) for c in frame.columns]})
        st.dataframe(types, hide_index=True, width="stretch")
        st.divider()

st.markdown("<div style='text-align:center;color:#81908E;padding:28px 0 10px'>SAHULAT ANALYTICS &nbsp;·&nbsp; Insights refresh with your selected filters</div>", unsafe_allow_html=True)
