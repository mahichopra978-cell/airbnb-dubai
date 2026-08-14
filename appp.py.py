import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Dubai Airbnb Dashboard",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# STYLE
# ----------------------------------------------------------------------------
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg,#0f2027,#203a43,#2c5364);
    padding: 18px; border-radius: 14px; color: white;
}
div[data-testid="stMetric"] {
    background-color: #f8f9fb;
    border: 1px solid #e6e6e6;
    border-radius: 12px;
    padding: 12px 16px;
}
h1, h2, h3 { font-family: 'Helvetica Neue', sans-serif; }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------------
@st.cache_data
def load_data(path="dubai_airbnb_listings.csv"):
    df = pd.read_csv(path, parse_dates=["last_review"])
    return df

df = load_data()

# ----------------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------------
st.sidebar.title("🏙️ Dubai Airbnb")
st.sidebar.caption("Filter listings")

neighborhoods = sorted(df["neighbourhood"].unique())
sel_neigh = st.sidebar.multiselect("Neighbourhood", neighborhoods, default=[])

room_types = sorted(df["room_type"].unique())
sel_room = st.sidebar.multiselect("Room type", room_types, default=[])

price_min, price_max = int(df["price_aed"].min()), int(df["price_aed"].max())
sel_price = st.sidebar.slider("Price range (AED / night)", price_min, price_max,
                               (price_min, min(2000, price_max)), step=10)

sel_bedrooms = st.sidebar.slider("Min bedrooms", 0, int(df["bedrooms"].max()), 0)

superhost_only = st.sidebar.checkbox("Superhosts only", value=False)
instant_only = st.sidebar.checkbox("Instant bookable only", value=False)

min_reviews = st.sidebar.slider("Minimum number of reviews", 0, int(df["number_of_reviews"].max()), 0)

# apply filters
f = df.copy()
if sel_neigh:
    f = f[f["neighbourhood"].isin(sel_neigh)]
if sel_room:
    f = f[f["room_type"].isin(sel_room)]
f = f[(f["price_aed"] >= sel_price[0]) & (f["price_aed"] <= sel_price[1])]
f = f[f["bedrooms"] >= sel_bedrooms]
f = f[f["number_of_reviews"] >= min_reviews]
if superhost_only:
    f = f[f["host_is_superhost"]]
if instant_only:
    f = f[f["instant_bookable"]]

st.sidebar.markdown("---")
st.sidebar.caption(f"**{len(f):,}** of {len(df):,} listings match your filters")
st.sidebar.markdown("---")
st.sidebar.caption(
    "⚠️ Data note: Inside Airbnb does not publish a Dubai dataset. "
    "This dashboard runs on a realistic synthetic dataset (real neighbourhoods, "
    "coordinates, and market-consistent pricing patterns). Swap in a real CSV "
    "with the same column names to use live data."
)

# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
st.title("🏙️ Dubai Airbnb Market Dashboard")
st.caption("Explore pricing, availability, and host trends across Dubai's short-term rental market")

if len(f) == 0:
    st.warning("No listings match the current filters. Try widening your selection.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI ROW
# ----------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Listings", f"{len(f):,}")
c2.metric("Avg price / night", f"AED {f['price_aed'].mean():,.0f}")
c3.metric("Median price / night", f"AED {f['price_aed'].median():,.0f}")
c4.metric("Avg rating", f"{f['review_scores_rating'].mean():.2f} ★" if f['review_scores_rating'].notna().any() else "N/A")
c5.metric("Superhost share", f"{f['host_is_superhost'].mean()*100:.1f}%")

st.markdown("")

# ----------------------------------------------------------------------------
# TABS
# ----------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📍 Map & Overview", "💰 Pricing", "🏘️ Neighbourhoods", "⭐ Reviews & Hosts", "📋 Data Explorer"]
)

# ---- TAB 1: MAP & OVERVIEW ----
with tab1:
    col_map, col_side = st.columns([2, 1])
    with col_map:
        st.subheader("Listing locations")
        fig_map = px.scatter_mapbox(
            f, lat="latitude", lon="longitude",
            color="price_aed", size="accommodates",
            color_continuous_scale="Sunset",
            hover_name="neighbourhood",
            hover_data={"price_aed": True, "room_type": True, "review_scores_rating": True,
                        "latitude": False, "longitude": False},
            zoom=10.3, height=520,
            labels={"price_aed": "Price (AED)"}
        )
        fig_map.update_layout(mapbox_style="carto-positron", margin=dict(l=0, r=0, t=0, b=0))
        st.plotly_chart(fig_map, use_container_width=True)

    with col_side:
        st.subheader("Room type mix")
        rt_counts = f["room_type"].value_counts().reset_index()
        rt_counts.columns = ["room_type", "count"]
        fig_pie = px.pie(rt_counts, names="room_type", values="count", hole=0.55,
                          color_discrete_sequence=px.colors.sequential.Sunset)
        fig_pie.update_layout(height=250, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig_pie, use_container_width=True)

        st.subheader("Property type mix")
        pt_counts = f["property_type"].value_counts().head(6).reset_index()
        pt_counts.columns = ["property_type", "count"]
        fig_bar = px.bar(pt_counts, x="count", y="property_type", orientation="h",
                          color="count", color_continuous_scale="Sunset")
        fig_bar.update_layout(height=270, margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
                               yaxis_title="", xaxis_title="Listings")
        st.plotly_chart(fig_bar, use_container_width=True)

# ---- TAB 2: PRICING ----
with tab2:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Price distribution")
        fig_hist = px.histogram(f, x="price_aed", nbins=50, color_discrete_sequence=["#2c5364"])
        fig_hist.update_layout(xaxis_title="Price (AED/night)", yaxis_title="Listings", height=380)
        st.plotly_chart(fig_hist, use_container_width=True)

    with col2:
        st.subheader("Price by room type")
        fig_box = px.box(f, x="room_type", y="price_aed", color="room_type",
                          color_discrete_sequence=px.colors.sequential.Sunset)
        fig_box.update_layout(showlegend=False, xaxis_title="", yaxis_title="Price (AED)", height=380)
        st.plotly_chart(fig_box, use_container_width=True)

    st.subheader("Average price by neighbourhood")
    price_by_n = f.groupby("neighbourhood")["price_aed"].mean().sort_values(ascending=False).reset_index()
    fig_n = px.bar(price_by_n, x="price_aed", y="neighbourhood", orientation="h",
                    color="price_aed", color_continuous_scale="Sunset")
    fig_n.update_layout(height=550, yaxis={'categoryorder': 'total ascending'},
                         xaxis_title="Avg price (AED/night)", yaxis_title="")
    st.plotly_chart(fig_n, use_container_width=True)

    st.subheader("Price vs. bedrooms")
    fig_scatter = px.scatter(f, x="bedrooms", y="price_aed", color="room_type",
                              size="accommodates", opacity=0.6,
                              color_discrete_sequence=px.colors.sequential.Sunset)
    fig_scatter.update_layout(height=400, xaxis_title="Bedrooms", yaxis_title="Price (AED/night)")
    st.plotly_chart(fig_scatter, use_container_width=True)

# ---- TAB 3: NEIGHBOURHOODS ----
with tab3:
    st.subheader("Neighbourhood comparison")
    agg = f.groupby("neighbourhood").agg(
        listings=("id", "count"),
        avg_price=("price_aed", "mean"),
        median_price=("price_aed", "median"),
        avg_rating=("review_scores_rating", "mean"),
        avg_availability=("availability_365", "mean"),
        superhost_pct=("host_is_superhost", "mean"),
    ).round(2).sort_values("listings", ascending=False)
    agg["superhost_pct"] = (agg["superhost_pct"] * 100).round(1)
    st.dataframe(agg, use_container_width=True, height=420)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Listings count by neighbourhood")
        counts_df = f["neighbourhood"].value_counts().reset_index()
        counts_df.columns = ["neighbourhood", "count"]
        fig_tree = px.treemap(counts_df, path=["neighbourhood"], values="count",
                               color="count", color_continuous_scale="Sunset")
        fig_tree.update_layout(height=420, margin=dict(t=10, l=0, r=0, b=0))
        st.plotly_chart(fig_tree, use_container_width=True)

    with col2:
        st.subheader("Avg availability (days/365) by neighbourhood")
        avail = f.groupby("neighbourhood")["availability_365"].mean().sort_values(ascending=False).reset_index()
        fig_avail = px.bar(avail, x="availability_365", y="neighbourhood", orientation="h",
                            color="availability_365", color_continuous_scale="Teal")
        fig_avail.update_layout(height=420, yaxis={'categoryorder': 'total ascending'},
                                 xaxis_title="Avg days available / year", yaxis_title="")
        st.plotly_chart(fig_avail, use_container_width=True)

# ---- TAB 4: REVIEWS & HOSTS ----
with tab4:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Review score distribution")
        rated = f[f["review_scores_rating"].notna()]
        fig_r = px.histogram(rated, x="review_scores_rating", nbins=30,
                              color_discrete_sequence=["#c45850"])
        fig_r.update_layout(xaxis_title="Review score", yaxis_title="Listings", height=380)
        st.plotly_chart(fig_r, use_container_width=True)

    with col2:
        st.subheader("Superhost vs. price")
        fig_sh = px.box(f, x="host_is_superhost", y="price_aed", color="host_is_superhost",
                         color_discrete_sequence=["#2c5364", "#e8985e"])
        fig_sh.update_layout(showlegend=False, xaxis_title="Superhost",
                              yaxis_title="Price (AED)", height=380)
        st.plotly_chart(fig_sh, use_container_width=True)

    st.subheader("Top hosts by number of listings")
    top_hosts = f.groupby(["host_id", "host_name"]).agg(
        listings=("id", "count"),
        avg_price=("price_aed", "mean"),
        avg_rating=("review_scores_rating", "mean"),
        superhost=("host_is_superhost", "max"),
    ).sort_values("listings", ascending=False).head(15).round(1)
    st.dataframe(top_hosts, use_container_width=True)

    st.subheader("Reviews per month vs. price")
    fig_rpm = px.scatter(f, x="reviews_per_month", y="price_aed", color="room_type",
                          opacity=0.6, color_discrete_sequence=px.colors.sequential.Sunset)
    fig_rpm.update_layout(height=380, xaxis_title="Reviews per month", yaxis_title="Price (AED)")
    st.plotly_chart(fig_rpm, use_container_width=True)

# ---- TAB 5: DATA EXPLORER ----
with tab5:
    st.subheader("Filtered listings data")
    st.dataframe(
        f.sort_values("price_aed", ascending=False),
        use_container_width=True,
        height=500,
    )
    csv = f.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv,
                        "dubai_airbnb_filtered.csv", "text/csv")

st.markdown("---")
st.caption("Built with Streamlit · Data: synthetic, market-realistic Dubai listings dataset · "
           "Replace dubai_airbnb_listings.csv with real data (e.g. purchased/scraped) to go live.")
