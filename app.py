"""Sahulat Analytics — an interactive view of the project datasets."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from data_cleaning import clean_all


ROOT = Path(__file__).resolve().parent
DATASETS = {
    "Bookings": ("bookings_messy.csv", "bookings_cleaned.csv"),
    "Customers": ("customers_messy.csv", "customers_cleaned.csv"),
    "Payments": ("payments_messy.csv", "payments_cleaned.csv"),
}
PALETTE = ["#147D72", "#69B7A8", "#E3A64A", "#6386A5", "#A77BB7", "#D77B70"]
INK = "#183633"

st.set_page_config(page_title="Sahulat | Data Intelligence", page_icon="✦", layout="wide", initial_sidebar_state="expanded")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--ink:#183633;--muted:#5b716b;--teal:#147d72;--line:#dfe9e4;--paper:#fff;--canvas:#f3f7f5}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp,[data-testid="stAppViewContainer"]{background:var(--canvas);color:var(--ink)}
[data-testid="stMain"]{color:var(--ink)}
[data-testid="stHeader"]{background:rgba(243,247,245,.92)}
[data-testid="stMainBlockContainer"]{padding-top:1.5rem;padding-bottom:2.5rem;max-width:1560px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#123b37 0%,#102f2d 100%);border-right:1px solid #ffffff18}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{color:#edf5f2}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#c1d8d1}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,[data-testid="stSidebar"] label{color:#e9f3ef}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:9px 11px;border-radius:10px;color:#e9f3ef}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#ffffff12}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:#d9eee8;color:#153d38;font-weight:700}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#b9d2cb}

/* Inputs keep dark text on their light surfaces, including inside the dark sidebar. */
[data-baseweb="select"]>div,[data-baseweb="input"]>div,[data-baseweb="textarea"]>div{background:#fff!important;border-color:#cbdad4!important;color:#193c37!important}
[data-baseweb="select"] input,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea,[data-testid="stDateInput"] input{color:#193c37!important;-webkit-text-fill-color:#193c37!important;background:#fff!important}
input::placeholder,textarea::placeholder{color:#526a64!important;opacity:1}
[data-baseweb="select"] svg{fill:#506b64!important}
[data-baseweb="tag"]{background:#dcefe9!important;color:#17473f!important}
[data-baseweb="tag"] span{color:#17473f!important}
[data-baseweb="popover"],[data-baseweb="popover"]>div,[role="listbox"]{background:#fff!important;color:#193c37!important;border-color:#d9e5df!important}
[role="option"],[role="option"] *{color:#193c37!important}
[role="option"][aria-selected="true"],[role="option"]:hover{background:#e6f3ef!important}
[data-testid="stDateInput"] label,[data-testid="stMultiSelect"] label{color:inherit!important}
[data-testid="stSidebar"] [data-testid="stButton"] button{background:#1b504a;color:#fff;border:1px solid #6f9b90}
[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:#24645c;border-color:#a4c9be;color:#fff}

[data-testid="stMetric"]{background:linear-gradient(145deg,#fff 0%,#fafdff 100%);padding:18px 20px;border:1px solid var(--line);border-radius:16px;box-shadow:0 7px 20px #1836330c;min-height:112px}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:#526a64!important;font-size:.82rem;font-weight:600}
[data-testid="stMetricValue"]{color:var(--ink)!important;font-family:'Manrope',sans-serif;font-weight:750}
[data-testid="stMetricDelta"]{color:#267565!important}
[data-testid="stDataFrame"],[data-testid="stTable"]{background:#fff;color:#203b36;border:1px solid var(--line);border-radius:13px;overflow:hidden}
[data-testid="stDataFrame"] *{color:#203b36}
div[data-testid="stPlotlyChart"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:8px;box-shadow:0 6px 20px #1836330a}

[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3{font-family:'Manrope',sans-serif;color:var(--ink)!important;letter-spacing:-.025em}
[data-testid="stMain"] p,[data-testid="stMain"] li,[data-testid="stMain"] label{color:#304a45}
[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:#5d746e}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] a{color:#126c62}
[data-testid="stMain"] [data-testid="stAlert"]{color:#193c37}
[data-testid="stMain"] [data-testid="stAlert"] p{color:inherit}

button[kind="primary"]{background:#147d72!important;color:#fff!important;border:1px solid #147d72!important}
button[kind="primary"] *{color:#fff!important}
button[kind="secondary"]{background:#fff!important;color:#183633!important;border:1px solid #cbdad4!important}
button[kind="secondary"] *{color:#183633!important}
button[kind="secondary"]:hover{background:#eaf4f0!important;border-color:#78a99c!important}
[data-testid="stTabs"] [role="tab"]{color:#526a64!important;font-weight:650}
[data-testid="stTabs"] [role="tab"][aria-selected="true"]{color:#126f64!important}
[data-testid="stTabs"] [data-baseweb="tab-highlight"]{background:#147d72!important}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line);border-radius:12px;color:#193c37}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:#193c37!important}
[data-testid="stTooltipContent"],[role="tooltip"]{background:#183633!important;color:#fff!important;border:1px solid #42665d!important}
[data-testid="stTooltipContent"] *,[role="tooltip"] *{color:#fff!important}

.hero{position:relative;overflow:hidden;padding:28px 32px;margin:4px 0 24px;border-radius:20px;color:#fff;background:linear-gradient(112deg,#123b37 0%,#176f65 68%,#12695f 100%);box-shadow:0 14px 34px #12574c22}
.hero:after{content:"";position:absolute;width:245px;height:245px;right:-55px;top:-142px;border-radius:50%;border:1px solid #ffffff28;box-shadow:0 0 0 27px #ffffff09,0 0 0 55px #ffffff06}
.hero .eyebrow{color:#c0ece1;letter-spacing:.15em;text-transform:uppercase;font-size:.7rem;font-weight:700}
.hero h1{position:relative;z-index:1;color:#fff!important;font-size:2rem;margin:.4rem 0 .35rem}
.hero p{position:relative;z-index:1;color:#e0f1ec!important;margin:0;max-width:780px;line-height:1.55}
.section-label{color:#58716b;font-size:.72rem;font-weight:750;letter-spacing:.12em;text-transform:uppercase;margin:14px 0 12px}
.sidebar-brand{font:800 1.28rem Manrope,sans-serif;letter-spacing:-.045em;color:#fff}
.sidebar-tag{color:#b7d9d0;font-size:.66rem;letter-spacing:.16em;margin-top:3px}
[data-testid="stHorizontalBlock"]{gap:1rem;align-items:stretch}
@media(max-width:900px){[data-testid="stMainBlockContainer"]{padding:1rem 1.25rem 2rem}.hero{padding:24px 26px}.hero h1{font-size:1.75rem}}
@media(max-width:640px){[data-testid="stMainBlockContainer"]{padding:.8rem .8rem 1.5rem}.hero{padding:21px 20px;margin-bottom:18px}.hero h1{font-size:1.5rem}.hero:after{width:150px;height:150px;right:-70px;top:-95px}[data-testid="stMetric"]{padding:14px 15px;min-height:96px}[data-testid="stMetricValue"]{font-size:1.35rem}.section-label{margin-top:10px}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_csv(filename: str) -> pd.DataFrame:
    path = ROOT / filename
    if not path.is_file():
        return pd.DataFrame()
    return pd.read_csv(path, low_memory=False)


def exists(frame: pd.DataFrame, column: str) -> bool:
    return column in frame.columns


def dates(frame: pd.DataFrame, column: str) -> pd.Series:
    if not exists(frame, column):
        return pd.Series(pd.NaT, index=frame.index, dtype="datetime64[ns]")
    return pd.to_datetime(frame[column], errors="coerce", format="mixed")


def money(value: object) -> str:
    return "—" if pd.isna(value) else f"PKR {float(value):,.0f}"


def heading(kicker: str, title: str, description: str) -> None:
    st.markdown(f'<section class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{description}</p></section>', unsafe_allow_html=True)


def chart_style(fig, height: int = 360):
    fig.update_layout(height=height, margin=dict(l=20, r=18, t=58, b=25),
                      font=dict(family="DM Sans", color="#435853"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#fff",
                      title_font=dict(family="Manrope", size=16, color=INK),
                      legend_title_text="", hoverlabel=dict(bgcolor="#173b37", font_color="white"))
    fig.update_xaxes(showgrid=False, linecolor="#e6eeea", automargin=True)
    fig.update_yaxes(gridcolor="#eef2f0", zeroline=False, automargin=True)
    return fig


def show_chart(fig, *, container=None, **kwargs) -> None:
    target = st if container is None else container
    target.plotly_chart(chart_style(fig), width="stretch", config={"displaylogo": False}, **kwargs)


@st.cache_data(show_spinner=False)
def quality_table(frame: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "Column": frame.columns.astype(str),
        "Data type": [str(dtype) for dtype in frame.dtypes],
        "Missing": [int(frame[col].isna().sum()) for col in frame.columns],
        "Missing %": [round(float(frame[col].isna().mean() * 100), 2) for col in frame.columns],
        "Unique values": [int(frame[col].nunique(dropna=True)) for col in frame.columns],
    })


raw = {name: load_csv(pair[0]) for name, pair in DATASETS.items()}
clean = {name: load_csv(pair[1]) for name, pair in DATASETS.items()}
bookings = clean["Bookings"]

with st.sidebar:
    st.markdown('<div class="sidebar-brand">✦ Sahulat</div><div class="sidebar-tag">DATA INTELLIGENCE</div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("Workspace", ["Dashboard Overview", "Dataset Overview", "Data Quality", "Cleaning Results", "Statistical Insights"], label_visibility="collapsed")
    st.divider()
    st.markdown("**Booking filters**")
    area_options = sorted(bookings["area"].dropna().astype(str).unique()) if exists(bookings, "area") else []
    selected_areas = st.multiselect("Booking area", area_options, placeholder="All areas")
    status_options = sorted(bookings["status"].dropna().astype(str).unique()) if exists(bookings, "status") else []
    selected_status = st.multiselect("Booking status", status_options, placeholder="All statuses")
    date_column = "booked_at" if exists(bookings, "booked_at") else ""
    valid_booking_dates = dates(bookings, date_column).dropna() if date_column else pd.Series(dtype="datetime64[ns]")
    date_range = None
    if not valid_booking_dates.empty:
        date_range = st.date_input("Booking date range", value=(valid_booking_dates.min().date(), valid_booking_dates.max().date()), min_value=valid_booking_dates.min().date(), max_value=valid_booking_dates.max().date())
    st.divider()
    st.caption("Sahulat • Booking, customer and payment analytics")
    if st.button("Refresh cleaned datasets", use_container_width=True, help="Re-run the documented cleaning pipeline from the original messy CSVs."):
        with st.spinner("Cleaning source datasets…"):
            clean_all(write=True)
        st.cache_data.clear()
        st.rerun()

filtered_bookings = bookings.copy()
if not filtered_bookings.empty:
    if selected_areas and exists(filtered_bookings, "area"):
        filtered_bookings = filtered_bookings[filtered_bookings["area"].astype(str).isin(selected_areas)]
    if selected_status and exists(filtered_bookings, "status"):
        filtered_bookings = filtered_bookings[filtered_bookings["status"].astype(str).isin(selected_status)]
    if date_range and isinstance(date_range, (tuple, list)) and len(date_range) == 2 and date_column:
        booking_dates = dates(filtered_bookings, date_column)
        filtered_bookings = filtered_bookings[booking_dates.notna() & booking_dates.dt.date.between(date_range[0], date_range[1])]

filtered_customers = clean["Customers"].copy()
if exists(filtered_bookings, "customer_id") and exists(filtered_customers, "customer_id"):
    matching_customer_ids = filtered_bookings["customer_id"].dropna().unique()
    filtered_customers = filtered_customers[filtered_customers["customer_id"].isin(matching_customer_ids)]
filtered_payments = clean["Payments"].copy()
if exists(filtered_bookings, "booking_id") and exists(filtered_payments, "booking_id"):
    matching_booking_ids = filtered_bookings["booking_id"].dropna().unique()
    filtered_payments = filtered_payments[filtered_payments["booking_id"].isin(matching_booking_ids)]


if page == "Dashboard Overview":
    heading("SAHULAT / PERFORMANCE", "Business overview", "Explore service demand, customer reach, payment activity and booking value across the cleaned Sahulat datasets.")
    if not any(not frame.empty for frame in clean.values()):
        st.error("Cleaned datasets are missing or empty. Use the Refresh cleaned datasets button after verifying the source CSVs.")
    st.markdown('<div class="section-label">Selected period at a glance</div>', unsafe_allow_html=True)
    kpis = st.columns(4)
    kpis[0].metric("Bookings", f"{len(filtered_bookings):,}")
    kpis[1].metric("Customers in selected bookings", f"{len(filtered_customers):,}")
    kpis[2].metric("Payments for selected bookings", f"{len(filtered_payments):,}")
    price = pd.to_numeric(filtered_bookings.get("quoted_price_pkr", pd.Series(dtype=float)), errors="coerce").dropna()
    kpis[3].metric("Average booking price", money(price.mean()) if not price.empty else "—")
    booking_tab, customer_tab, payment_tab, pricing_tab = st.tabs(["Bookings", "Customers", "Payments", "Pricing"])
    with booking_tab:
        left, right = st.columns(2)
        with left:
            if exists(filtered_bookings, "status") and not filtered_bookings.empty:
                status = filtered_bookings["status"].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Bookings")
                show_chart(px.pie(status, names="Status", values="Bookings", hole=.62, color_discrete_sequence=PALETTE, title="Booking status distribution", hover_data={"Bookings": True}), key="overview_status")
            else:
                st.info("Booking status is not available for the selected data.")
        with right:
            if date_column and not filtered_bookings.empty:
                trend = filtered_bookings.assign(Month=dates(filtered_bookings, date_column).dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Bookings").reset_index()
                if not trend.empty:
                    show_chart(px.line(trend, x="Month", y="Bookings", markers=True, title="Booking activity over time", color_discrete_sequence=PALETTE), key="overview_trend")
                else:
                    st.info("No valid booking dates in this selection.")
            else:
                st.info("A booking date column is needed for the time trend.")
        left, right = st.columns(2)
        with left:
            if exists(filtered_bookings, "area") and not filtered_bookings.empty:
                area_counts = filtered_bookings["area"].fillna("Missing").astype(str).value_counts().rename_axis("Area").reset_index(name="Bookings")
                show_chart(px.bar(area_counts.sort_values("Bookings").tail(10), x="Bookings", y="Area", orientation="h", title="Top 10 areas by bookings", color="Bookings", color_continuous_scale=["#c5e8df", "#147d72"]), key="overview_areas")
        with right:
            if exists(filtered_bookings, "channel") and not filtered_bookings.empty:
                channel = filtered_bookings["channel"].fillna("Missing").astype(str).value_counts().rename_axis("Channel").reset_index(name="Bookings")
                show_chart(px.bar(channel.sort_values("Bookings"), x="Bookings", y="Channel", orientation="h", title="Bookings by channel", color="Bookings", color_continuous_scale=["#c5e8df", "#147d72"]), key="overview_channel")

    with customer_tab:
        if filtered_customers.empty:
            st.info("No customers match the selected bookings.")
        else:
            left, right = st.columns(2)
            if exists(filtered_customers, "gender"):
                gender = filtered_customers["gender"].fillna("Missing").astype(str).value_counts().rename_axis("Gender").reset_index(name="Customers")
                show_chart(px.pie(gender, names="Gender", values="Customers", hole=.62, color_discrete_sequence=PALETTE, title="Customer gender mix"), container=left, key="overview_gender")
            if exists(filtered_customers, "preferred_language"):
                languages = filtered_customers["preferred_language"].fillna("Missing").astype(str).value_counts().rename_axis("Language").reset_index(name="Customers")
                show_chart(px.bar(languages.sort_values("Customers"), x="Customers", y="Language", orientation="h", title="Preferred language", color="Customers", color_continuous_scale=["#c5e8df", "#147d72"]), container=right, key="overview_language")
            left, right = st.columns(2)
            if exists(filtered_customers, "area"):
                customer_areas = filtered_customers["area"].fillna("Missing").astype(str).value_counts().rename_axis("Area").reset_index(name="Customers")
                show_chart(px.bar(customer_areas.sort_values("Customers").tail(10), x="Customers", y="Area", orientation="h", title="Top customer areas", color="Customers", color_continuous_scale=["#c5e8df", "#147d72"]), container=left, key="overview_customer_areas")
            if exists(filtered_customers, "signup_date"):
                signup_trend = filtered_customers.assign(Month=dates(filtered_customers, "signup_date").dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Customers").reset_index()
                if not signup_trend.empty:
                    show_chart(px.area(signup_trend, x="Month", y="Customers", title="Customer sign-ups over time", color_discrete_sequence=["#147d72"]), container=right, key="overview_signups")

    with payment_tab:
        if filtered_payments.empty:
            st.info("No payments match the selected bookings.")
        else:
            left, right = st.columns(2)
            method_column = next((col for col in ("method", "payment_method") if exists(filtered_payments, col)), None)
            if method_column:
                methods = filtered_payments[method_column].fillna("Missing").astype(str).value_counts().rename_axis("Method").reset_index(name="Payments")
                show_chart(px.bar(methods.sort_values("Payments"), x="Payments", y="Method", orientation="h", title="Payments by method", color="Payments", color_continuous_scale=["#c5e8df", "#147d72"]), container=left, key="overview_methods")
            amount_column = next((col for col in ("amount_pkr", "amount", "payment_amount") if exists(filtered_payments, col)), None)
            if amount_column:
                amounts = pd.to_numeric(filtered_payments[amount_column], errors="coerce").dropna()
                if not amounts.empty:
                    show_chart(px.histogram(pd.DataFrame({"Amount (PKR)": amounts}), x="Amount (PKR)", nbins=32, log_x=True, title="Payment amount distribution · logarithmic scale", color_discrete_sequence=PALETTE), container=right, key="overview_payment_amounts")
            left, right = st.columns(2)
            if exists(filtered_payments, "paid_at"):
                payment_trend = filtered_payments.assign(Month=dates(filtered_payments, "paid_at").dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Payments").reset_index()
                if not payment_trend.empty:
                    show_chart(px.line(payment_trend, x="Month", y="Payments", markers=True, title="Payments over time", color_discrete_sequence=["#147d72"]), container=left, key="overview_payment_trend")
            if exists(filtered_payments, "is_flagged_fraud"):
                fraud = filtered_payments["is_flagged_fraud"].fillna(0).astype(int).map({0: "Not flagged", 1: "Flagged"}).value_counts().rename_axis("Review status").reset_index(name="Payments")
                show_chart(px.bar(fraud.sort_values("Payments"), x="Payments", y="Review status", orientation="h", title="Fraud review flags", color="Review status", color_discrete_map={"Not flagged": "#69B7A8", "Flagged": "#D77B70"}), container=right, key="overview_fraud")

    with pricing_tab:
        prices = pd.to_numeric(filtered_bookings.get("quoted_price_pkr", pd.Series(dtype=float)), errors="coerce").dropna()
        if prices.empty:
            st.info("No booking prices match the selected filters.")
        else:
            q1, q3 = prices.quantile(.25), prices.quantile(.75)
            price_iqr = q3 - q1
            outlier_count = int(((prices < q1 - 1.5 * price_iqr) | (prices > q3 + 1.5 * price_iqr)).sum())
            price_kpis = st.columns(4)
            price_kpis[0].metric("Average price", money(prices.mean()))
            price_kpis[1].metric("Median price", money(prices.median()))
            price_kpis[2].metric("IQR outliers", f"{outlier_count:,}")
            price_kpis[3].metric("Price records", f"{len(prices):,}")
            left, right = st.columns(2)
            show_chart(px.histogram(pd.DataFrame({"Booking price (PKR)": prices}), x="Booking price (PKR)", nbins=35, log_x=True, title="Booking price distribution · logarithmic scale", color_discrete_sequence=PALETTE), container=left, key="overview_price_histogram")
            show_chart(px.box(pd.DataFrame({"Booking price (PKR)": prices}), y="Booking price (PKR)", points="outliers", log_y=True, title="Booking price spread · logarithmic scale", color_discrete_sequence=PALETTE), container=right, key="overview_price_box")

elif page == "Dataset Overview":
    heading("EXPLORE / DATASETS", "Dataset overview", "Inspect the actual schema, record coverage, values and descriptive statistics for each Sahulat dataset.")
    dataset_name = st.selectbox("Choose dataset", list(DATASETS))
    frame = clean[dataset_name]
    source = raw[dataset_name]
    if frame.empty:
        st.warning(f"{DATASETS[dataset_name][1]} is missing or empty.")
    else:
        a, b, c, d = st.columns(4)
        a.metric("Records", f"{len(frame):,}")
        b.metric("Columns", f"{len(frame.columns):,}")
        c.metric("Dataset dimensions", f"{len(frame):,} × {len(frame.columns):,}")
        d.metric("Exact duplicate rows", f"{int(frame.duplicated().sum()):,}")
        st.markdown('<div class="section-label">Column profile</div>', unsafe_allow_html=True)
        st.dataframe(quality_table(frame), hide_index=True, width="stretch")
        numeric_cols = frame.select_dtypes(include="number").columns.tolist()
        categorical_cols = [col for col in frame.columns if col not in numeric_cols]
        x, y = st.columns(2)
        x.metric("Numerical columns", len(numeric_cols))
        y.metric("Categorical / identifier / date columns", len(categorical_cols))
        if numeric_cols:
            st.markdown('<div class="section-label">Numerical summary</div>', unsafe_allow_html=True)
            summary = frame[numeric_cols].describe().T.reset_index(names="Column")
            st.dataframe(summary, hide_index=True, width="stretch")
        st.markdown('<div class="section-label">Preview</div>', unsafe_allow_html=True)
        st.dataframe(frame.head(25), hide_index=True, width="stretch")
        if not source.empty:
            with st.expander("Source dataset preview"):
                st.dataframe(source.head(10), hide_index=True, width="stretch")
        filename = DATASETS[dataset_name][1]
        st.download_button(f"Download {dataset_name.lower()} CSV", frame.to_csv(index=False).encode("utf-8"), file_name=filename, mime="text/csv")

elif page == "Data Quality":
    heading("TRUST / COVERAGE", "Data quality analysis", "Review missingness, duplicate records, column coverage and type consistency before using the data.")
    dataset_name = st.selectbox("Dataset to inspect", list(DATASETS), key="quality_dataset")
    frame = clean[dataset_name]
    source = raw[dataset_name]
    if frame.empty:
        st.warning(f"{DATASETS[dataset_name][1]} is missing or empty.")
    else:
        exact_dups = int(frame.duplicated().sum())
        missing = int(frame.isna().sum().sum())
        full_null_cols = int(frame.isna().all().sum())
        a, b, c, d = st.columns(4)
        a.metric("Missing cells", f"{missing:,}")
        b.metric("Duplicate rows", f"{exact_dups:,}")
        c.metric("Columns with missing data", f"{int(frame.isna().any().sum()):,}")
        d.metric("Entirely empty columns", f"{full_null_cols:,}")
        st.dataframe(quality_table(frame), hide_index=True, width="stretch")
        if not source.empty:
            compare = pd.DataFrame({
                "Measure": ["Rows", "Columns", "Exact duplicate rows", "Missing cells"],
                "Source": [len(source), len(source.columns), int(source.duplicated().sum()), int(source.isna().sum().sum())],
                "Cleaned": [len(frame), len(frame.columns), exact_dups, missing],
            })
            st.markdown('<div class="section-label">Source and cleaned comparison</div>', unsafe_allow_html=True)
            st.dataframe(compare, hide_index=True, width="stretch")
        missing_by_col = frame.isna().sum().rename_axis("Column").reset_index(name="Missing")
        missing_by_col = missing_by_col[missing_by_col["Missing"] > 0].sort_values("Missing")
        if not missing_by_col.empty:
            show_chart(px.bar(missing_by_col, x="Missing", y="Column", orientation="h", title="Missing values by column", color_discrete_sequence=PALETTE), key="quality_missing")
        else:
            st.success("No missing cells remain in this cleaned dataset.")

elif page == "Cleaning Results":
    heading("CLEANING / METHOD", "Cleaning results", "Run the same documented, repeatable transformations used by the Refresh button and compare source with cleaned outputs.")
    st.info("Source CSVs are read without modification. Cleaning removes exact duplicate rows, standardizes area, status and date fields, validates amounts and handles missing values using explicit rules.")
    results = clean_all(write=False)
    for name, result in results.items():
        label = name.title()
        st.subheader(label)
        old = raw[label]
        new = clean[label]
        if new.empty:
            st.warning(f"{DATASETS[label][1]} is missing. Use Refresh cleaned datasets to create the export.")
            continue
        left, right = st.columns([1, 2])
        left.metric("Rows retained", f"{len(new):,} / {len(old):,}" if not old.empty else f"{len(new):,}")
        left.metric("Duplicate rows removed", f"{result.duplicates_removed:,}")
        left.metric("Missing cells after pipeline", f"{result.missing_after:,}")
        with right:
            st.markdown("**Applied operations**")
            for action in result.actions:
                st.markdown(f"- {action}")
            if not old.empty:
                delta = pd.DataFrame({"Measure": ["Rows", "Columns", "Missing cells", "Exact duplicate rows"],
                    "Before": [len(old), len(old.columns), int(old.isna().sum().sum()), int(old.duplicated().sum())],
                    "After pipeline": [len(result.frame), len(result.frame.columns), result.missing_after, int(result.frame.duplicated().sum())]})
                st.dataframe(delta, hide_index=True, width="stretch")
        st.divider()
    st.caption("Outliers are identified for analysis with the 1.5×IQR rule; valid high prices are retained rather than silently removed.")

else:
    heading("INSIGHTS / DISTRIBUTIONS", "Statistical insights", "Explore distributions and summary measures derived directly from the selected cleaned records.")
    dataset_name = st.selectbox("Dataset", list(DATASETS), key="insights_dataset")
    frame = {"Bookings": filtered_bookings, "Customers": filtered_customers, "Payments": filtered_payments}[dataset_name]
    if frame.empty:
        st.info("No rows match the selected filters.")
    else:
        numeric_cols = frame.select_dtypes(include="number").columns.tolist()
        categorical_cols = [col for col in frame.columns if col not in numeric_cols]
        st.markdown('<div class="section-label">Dataset profile</div>', unsafe_allow_html=True)
        a, b, c = st.columns(3)
        a.metric("Records in view", f"{len(frame):,}")
        a.metric("Numerical fields", len(numeric_cols))
        b.metric("Categorical / text fields", len(categorical_cols))
        b.metric("Distinct complete rows", f"{frame.drop_duplicates().shape[0]:,}")
        c.metric("Missing cells", f"{int(frame.isna().sum().sum()):,}")
        c.metric("Unique column values", f"{int(frame.nunique(dropna=True).sum()):,}")
        if dataset_name == "Bookings" and exists(frame, "quoted_price_pkr"):
            values = pd.to_numeric(frame["quoted_price_pkr"], errors="coerce").dropna()
            if not values.empty:
                q1, q3 = values.quantile(.25), values.quantile(.75)
                iqr = q3 - q1
                outliers = int(((values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)).sum())
                k = st.columns(4)
                k[0].metric("Mean price", money(values.mean()))
                k[1].metric("Median price", money(values.median()))
                k[2].metric("Price range", f"{money(values.min())} – {money(values.max())}")
                k[3].metric("IQR outliers", f"{outliers:,}")
                st.caption(f"IQR outliers are values below {money(q1 - 1.5 * iqr)} or above {money(q3 + 1.5 * iqr)}. They are retained in the dataset.")
                show_chart(px.histogram(pd.DataFrame({"Booking price (PKR)": values}), x="Booking price (PKR)", nbins=35, log_x=True, title="Booking price distribution · logarithmic scale", color_discrete_sequence=PALETTE), key="insights_price")
        distribution_cols = [col for col in numeric_cols if not (dataset_name == "Bookings" and col == "quoted_price_pkr")]
        if distribution_cols:
            st.markdown('<div class="section-label">Numerical distribution</div>', unsafe_allow_html=True)
            selected_numeric = st.selectbox("Numerical field", distribution_cols)
            use_log_scale = dataset_name == "Payments" and selected_numeric == "amount_pkr"
            scale_note = " · logarithmic scale" if use_log_scale else ""
            show_chart(px.histogram(frame, x=selected_numeric, nbins=30, log_x=use_log_scale, title=f"Distribution of {selected_numeric}{scale_note}", color_discrete_sequence=PALETTE), key="insights_numeric")
        category_candidates = [col for col in categorical_cols if frame[col].nunique(dropna=True) <= 50]
        if category_candidates:
            selected_category = st.selectbox("Category to compare", category_candidates)
            counts = frame[selected_category].fillna("Missing").astype(str).value_counts().head(15).rename_axis(selected_category).reset_index(name="Records")
            show_chart(px.bar(counts.sort_values("Records"), x="Records", y=selected_category, orientation="h", title=f"Records by {selected_category}", color="Records", color_continuous_scale=["#c5e8df", "#147d72"]), key="insights_category")

        st.markdown('<div class="section-label">Additional dataset views</div>', unsafe_allow_html=True)
        if dataset_name == "Bookings":
            left, right = st.columns(2)
            if exists(frame, "status"):
                status_counts = frame["status"].fillna("Missing").astype(str).value_counts().rename_axis("Status").reset_index(name="Bookings")
                show_chart(px.pie(status_counts, names="Status", values="Bookings", hole=.58, title="Booking status mix", color_discrete_sequence=PALETTE), container=left, key="insights_booking_status")
            if exists(frame, "booked_at"):
                monthly = frame.assign(Month=dates(frame, "booked_at").dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Bookings").reset_index()
                if not monthly.empty:
                    show_chart(px.line(monthly, x="Month", y="Bookings", markers=True, title="Monthly booking volume", color_discrete_sequence=["#147d72"]), container=right, key="insights_booking_trend")
            left, right = st.columns(2)
            if exists(frame, "channel"):
                channels = frame["channel"].fillna("Missing").astype(str).value_counts().rename_axis("Channel").reset_index(name="Bookings")
                show_chart(px.bar(channels.sort_values("Bookings"), x="Bookings", y="Channel", orientation="h", title="Booking channel mix", color="Bookings", color_continuous_scale=["#c5e8df", "#147d72"]), container=left, key="insights_booking_channels")
            if exists(frame, "quoted_price_pkr"):
                price_values = pd.to_numeric(frame["quoted_price_pkr"], errors="coerce").dropna()
                if not price_values.empty:
                    show_chart(px.box(pd.DataFrame({"Booking price (PKR)": price_values}), y="Booking price (PKR)", points="outliers", log_y=True, title="Price spread and outliers · logarithmic scale", color_discrete_sequence=PALETTE), container=right, key="insights_price_box")

        elif dataset_name == "Customers":
            left, right = st.columns(2)
            if exists(frame, "preferred_language"):
                languages = frame["preferred_language"].fillna("Missing").astype(str).value_counts().rename_axis("Language").reset_index(name="Customers")
                show_chart(px.bar(languages.sort_values("Customers"), x="Customers", y="Language", orientation="h", title="Preferred language mix", color="Customers", color_continuous_scale=["#c5e8df", "#147d72"]), container=left, key="insights_customer_language")
            if exists(frame, "area"):
                customer_areas = frame["area"].fillna("Missing").astype(str).value_counts().rename_axis("Area").reset_index(name="Customers")
                show_chart(px.bar(customer_areas.sort_values("Customers").tail(10), x="Customers", y="Area", orientation="h", title="Top customer areas", color="Customers", color_continuous_scale=["#c5e8df", "#147d72"]), container=right, key="insights_customer_area")
            if exists(frame, "signup_date"):
                signup_trend = frame.assign(Month=dates(frame, "signup_date").dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Sign-ups").reset_index()
                if not signup_trend.empty:
                    show_chart(px.area(signup_trend, x="Month", y="Sign-ups", title="Customer sign-ups over time", color_discrete_sequence=["#147d72"]), key="insights_customer_signups")

        elif dataset_name == "Payments":
            left, right = st.columns(2)
            if exists(frame, "is_flagged_fraud"):
                flagged = frame["is_flagged_fraud"].fillna(0).astype(int).map({0: "Not flagged", 1: "Flagged"}).value_counts().rename_axis("Review status").reset_index(name="Payments")
                show_chart(px.bar(flagged.sort_values("Payments"), x="Payments", y="Review status", orientation="h", title="Fraud review flags", color="Review status", color_discrete_map={"Not flagged": "#69B7A8", "Flagged": "#D77B70"}), container=left, key="insights_payment_flags")
            method_column = next((col for col in ("method", "payment_method") if exists(frame, col)), None)
            amount_column = next((col for col in ("amount_pkr", "amount", "payment_amount") if exists(frame, col)), None)
            if method_column and amount_column:
                by_method = frame.copy()
                by_method[amount_column] = pd.to_numeric(by_method[amount_column], errors="coerce")
                show_chart(px.box(by_method.dropna(subset=[amount_column]), x=method_column, y=amount_column, points=False, log_y=True, title="Payment amounts by method · logarithmic scale", color=method_column, color_discrete_sequence=PALETTE), container=right, key="insights_amount_by_method")
            if exists(frame, "paid_at"):
                payment_trend = frame.assign(Month=dates(frame, "paid_at").dt.to_period("M").astype(str)).query("Month != 'NaT'").groupby("Month").size().rename("Payments").reset_index()
                if not payment_trend.empty:
                    show_chart(px.line(payment_trend, x="Month", y="Payments", markers=True, title="Payments over time", color_discrete_sequence=["#147d72"]), key="insights_payment_trend")

st.markdown("<div style='text-align:center;color:#8a9994;padding:24px 0 8px;font-size:.78rem'>SAHULAT DATA INTELLIGENCE &nbsp;·&nbsp; Source and cleaned datasets remain available for inspection</div>", unsafe_allow_html=True)
