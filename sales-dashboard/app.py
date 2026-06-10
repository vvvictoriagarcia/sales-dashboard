import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

BASE_DIR = Path(__file__).parent

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
        border-radius: 12px;
        padding: 20px 24px;
        color: white;
        text-align: center;
    }
    .metric-label { font-size: 13px; opacity: 0.8; margin-bottom: 4px; }
    .metric-value { font-size: 28px; font-weight: 700; }
    .metric-delta { font-size: 12px; opacity: 0.75; margin-top: 4px; }
    .section-title { font-size: 18px; font-weight: 600; color: #1e3a5f; margin-bottom: 4px; }
    [data-testid="stSidebar"] { background-color: #f0f4f8; }
</style>
""", unsafe_allow_html=True)

# ── Load data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv(BASE_DIR / "data" / "sales_data.csv", parse_dates=["order_date"])
    df["year"]    = df["order_date"].dt.year
    df["month"]   = df["order_date"].dt.month
    df["month_name"] = df["order_date"].dt.strftime("%b %Y")
    df["month_period"] = df["order_date"].dt.to_period("M").astype(str)
    df["quarter"] = "Q" + df["order_date"].dt.quarter.astype(str)
    return df

df = load_data()

# ── Sidebar filters ───────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/fluency/96/combo-chart.png", width=60)
st.sidebar.title("Filters")

years = sorted(df["year"].unique())
selected_years = st.sidebar.multiselect("Year", years, default=years)

regions = sorted(df["region"].unique())
selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

categories = sorted(df["category"].unique())
selected_cats = st.sidebar.multiselect("Category", categories, default=categories)

segments = sorted(df["segment"].unique())
selected_segs = st.sidebar.multiselect("Customer Segment", segments, default=segments)

st.sidebar.markdown("---")
st.sidebar.caption("E-Commerce Sales Dashboard · 2022–2024")

# ── Filter data ───────────────────────────────────────────────────────────────
mask = (
    df["year"].isin(selected_years) &
    df["region"].isin(selected_regions) &
    df["category"].isin(selected_cats) &
    df["segment"].isin(selected_segs)
)
fdf = df[mask].copy()

if fdf.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📊 Sales Performance Dashboard")
st.markdown("Interactive overview of e-commerce sales · Use the sidebar to filter by year, region, category and segment.")
st.markdown("---")

# ── KPI cards ─────────────────────────────────────────────────────────────────
total_rev    = fdf["revenue"].sum()
total_profit = fdf["profit"].sum()
total_orders = len(fdf)
avg_order    = fdf["revenue"].mean()
margin       = total_profit / total_rev * 100
unique_cust  = fdf["customer_id"].nunique()

col1, col2, col3, col4, col5, col6 = st.columns(6)

def kpi(col, label, value, delta=None):
    delta_html = f'<div class="metric-delta">{delta}</div>' if delta else ""
    col.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)

kpi(col1, "Total Revenue",    f"${total_rev:,.0f}")
kpi(col2, "Total Profit",     f"${total_profit:,.0f}")
kpi(col3, "Profit Margin",    f"{margin:.1f}%")
kpi(col4, "Total Orders",     f"{total_orders:,}")
kpi(col5, "Avg Order Value",  f"${avg_order:,.0f}")
kpi(col6, "Unique Customers", f"{unique_cust:,}")

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 1: Revenue trend + Category breakdown ─────────────────────────────────
col_left, col_right = st.columns([2, 1])

with col_left:
    st.markdown('<p class="section-title">Revenue & Profit Over Time</p>', unsafe_allow_html=True)
    monthly = fdf.groupby("month_period")[["revenue","profit"]].sum().reset_index().sort_values("month_period")
    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(
        x=monthly["month_period"], y=monthly["revenue"],
        name="Revenue", fill="tozeroy", fillcolor="rgba(41,128,185,0.15)",
        line=dict(color="#2980b9", width=2)
    ))
    fig_trend.add_trace(go.Scatter(
        x=monthly["month_period"], y=monthly["profit"],
        name="Profit", line=dict(color="#27ae60", width=2, dash="dash")
    ))
    fig_trend.update_layout(
        height=320, margin=dict(l=0,r=0,t=10,b=0),
        legend=dict(orientation="h", y=1.1),
        xaxis=dict(tickangle=-45, tickfont=dict(size=10)),
        yaxis=dict(tickprefix="$", tickformat=",.0f"),
        hovermode="x unified"
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with col_right:
    st.markdown('<p class="section-title">Revenue by Category</p>', unsafe_allow_html=True)
    cat_rev = fdf.groupby("category")["revenue"].sum().reset_index().sort_values("revenue", ascending=False)
    fig_cat = px.pie(cat_rev, values="revenue", names="category",
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     hole=0.45)
    fig_cat.update_traces(textposition="outside", textinfo="percent+label",
                          hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<extra></extra>")
    fig_cat.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                          showlegend=False)
    st.plotly_chart(fig_cat, use_container_width=True)

# ── Row 2: Regional map + Top products ───────────────────────────────────────
col_left2, col_right2 = st.columns([1, 1])

with col_left2:
    st.markdown('<p class="section-title">Performance by Region</p>', unsafe_allow_html=True)
    reg = fdf.groupby("region").agg(
        revenue=("revenue","sum"),
        profit=("profit","sum"),
        orders=("order_id","count")
    ).reset_index().sort_values("revenue", ascending=True)
    reg["margin"] = (reg["profit"]/reg["revenue"]*100).round(1)

    fig_reg = go.Figure()
    fig_reg.add_trace(go.Bar(
        y=reg["region"], x=reg["revenue"], name="Revenue",
        orientation="h", marker_color="#2980b9",
        hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<extra></extra>"
    ))
    fig_reg.add_trace(go.Bar(
        y=reg["region"], x=reg["profit"], name="Profit",
        orientation="h", marker_color="#27ae60",
        hovertemplate="<b>%{y}</b><br>Profit: $%{x:,.0f}<extra></extra>"
    ))
    fig_reg.update_layout(
        barmode="overlay", height=300,
        margin=dict(l=0,r=0,t=10,b=0),
        legend=dict(orientation="h", y=1.1),
        xaxis=dict(tickprefix="$", tickformat=",.0f")
    )
    st.plotly_chart(fig_reg, use_container_width=True)

with col_right2:
    st.markdown('<p class="section-title">Top 10 Products by Revenue</p>', unsafe_allow_html=True)
    top_prod = (fdf.groupby("product_name")["revenue"].sum()
                   .sort_values(ascending=True).tail(10).reset_index())
    fig_prod = px.bar(top_prod, x="revenue", y="product_name", orientation="h",
                      color="revenue", color_continuous_scale="Blues",
                      labels={"revenue":"Revenue","product_name":""})
    fig_prod.update_traces(hovertemplate="<b>%{y}</b><br>$%{x:,.0f}<extra></extra>")
    fig_prod.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                           coloraxis_showscale=False,
                           xaxis=dict(tickprefix="$", tickformat=",.0f"))
    st.plotly_chart(fig_prod, use_container_width=True)

# ── Row 3: Seasonality + Segment ─────────────────────────────────────────────
col_left3, col_right3 = st.columns([1,1])

with col_left3:
    st.markdown('<p class="section-title">Monthly Seasonality (Avg Revenue)</p>', unsafe_allow_html=True)
    MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    seasonal = fdf.groupby("month")["revenue"].mean().reset_index()
    seasonal["month_name"] = seasonal["month"].apply(lambda x: MONTHS[x-1])
    seasonal["highlight"] = seasonal["month"].apply(
        lambda x: "Q4 Holiday" if x in [11,12] else ("Summer" if x in [6,7,8] else "Regular"))
    fig_sea = px.bar(seasonal, x="month_name", y="revenue", color="highlight",
                     color_discrete_map={"Q4 Holiday":"#e74c3c","Summer":"#f39c12","Regular":"#2980b9"},
                     labels={"revenue":"Avg Revenue","month_name":"","highlight":""})
    fig_sea.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0),
                          yaxis=dict(tickprefix="$",tickformat=",.0f"),
                          legend=dict(orientation="h",y=1.1))
    st.plotly_chart(fig_sea, use_container_width=True)

with col_right3:
    st.markdown('<p class="section-title">Customer Segment Comparison</p>', unsafe_allow_html=True)
    seg = fdf.groupby("segment").agg(
        revenue=("revenue","sum"),
        orders=("order_id","count"),
        customers=("customer_id","nunique")
    ).reset_index()
    seg["rev_per_cust"] = (seg["revenue"]/seg["customers"]).round(0)

    fig_seg = go.Figure(data=[
        go.Bar(name="Revenue", x=seg["segment"], y=seg["revenue"],
               marker_color="#2980b9",
               hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>"),
        go.Bar(name="Rev / Customer", x=seg["segment"], y=seg["rev_per_cust"],
               marker_color="#8e44ad",
               hovertemplate="<b>%{x}</b><br>Rev/Customer: $%{y:,.0f}<extra></extra>"),
    ])
    fig_seg.update_layout(
        barmode="group", height=280,
        margin=dict(l=0,r=0,t=10,b=0),
        yaxis=dict(tickprefix="$",tickformat=",.0f"),
        legend=dict(orientation="h",y=1.1)
    )
    st.plotly_chart(fig_seg, use_container_width=True)

# ── Row 4: Salesperson table ──────────────────────────────────────────────────
st.markdown("---")
st.markdown('<p class="section-title">Salesperson Leaderboard</p>', unsafe_allow_html=True)

rep = fdf.groupby("salesperson").agg(
    Revenue=("revenue","sum"),
    Profit=("profit","sum"),
    Orders=("order_id","count"),
    Customers=("customer_id","nunique"),
    Avg_Order=("revenue","mean")
).reset_index().rename(columns={"salesperson":"Salesperson","Avg_Order":"Avg Order"})
rep["Margin %"] = (rep["Profit"]/rep["Revenue"]*100).round(1)
rep = rep.sort_values("Revenue", ascending=False).reset_index(drop=True)
rep.index += 1

# Format
rep["Revenue"]   = rep["Revenue"].apply(lambda x: f"${x:,.0f}")
rep["Profit"]    = rep["Profit"].apply(lambda x: f"${x:,.0f}")
rep["Avg Order"] = rep["Avg Order"].apply(lambda x: f"${x:,.0f}")

st.dataframe(rep, use_container_width=True, height=320)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Built with Python · Streamlit · Plotly · pandas | Dataset: synthetic e-commerce data (2022–2024)")
