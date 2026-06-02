import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import price_df, sales_df, feedback_df, inventory_df, STORES

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>📊 Business Intelligence Dashboard</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Real-time competitive overview for Shyam General Stores · Hyderabad</p>
    </div>
    """, unsafe_allow_html=True)

    # KPI Row
    col1, col2, col3, col4, col5 = st.columns(5)
    
    own_avg = price_df[price_df.is_own]["effective_price"].mean()
    comp_avg = price_df[~price_df.is_own]["effective_price"].mean()
    price_gap = ((own_avg - comp_avg) / comp_avg) * 100
    
    low_stock = len(inventory_df[inventory_df["status"].isin(["Low", "Critical"])])
    avg_rating = feedback_df["rating"].mean()
    monthly_revenue = sales_df.groupby("date")["revenue"].sum().tail(30).sum() / 1000

    with col1:
        st.metric("💰 Monthly Revenue", f"₹{monthly_revenue:.1f}K", delta="-8% vs target")
    with col2:
        st.metric("📈 Price vs Competitors", f"{price_gap:+.1f}%", delta="You are higher", delta_color="inverse")
    with col3:
        st.metric("⭐ Avg Customer Rating", f"{avg_rating:.1f}/5", delta="+0.2 this month")
    with col4:
        st.metric("📦 Low Stock Items", str(low_stock), delta=f"{low_stock} need reorder", delta_color="inverse")
    with col5:
        st.metric("🏪 Active Competitors", "4 nearby", delta="2 with active offers")

    st.markdown("---")

    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.subheader("📅 Daily Revenue — Last 30 Days")
        daily_rev = sales_df.groupby("date")["revenue"].sum().reset_index()
        daily_rev.columns = ["date", "revenue"]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=daily_rev["date"], y=daily_rev["revenue"],
            fill="tozeroy",
            fillcolor="rgba(249,115,22,0.12)",
            line=dict(color="#f97316", width=2.5),
            name="Revenue"
        ))
        fig.update_layout(
            height=280, margin=dict(l=0, r=0, t=10, b=0),
            plot_bgcolor="white", paper_bgcolor="white",
            xaxis=dict(showgrid=False, tickfont=dict(size=11)),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickprefix="₹", tickfont=dict(size=11)),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.subheader("🏪 Competitor Price Index")
        store_avgs = price_df.groupby(["store_name", "is_own"])["effective_price"].mean().reset_index()
        store_avgs["label"] = store_avgs["store_name"].str.replace(" General Stores", "").str.replace(" Provisions", "").str.replace(" Super Mart", "")
        colors = ["#f97316" if own else "#64748b" for own in store_avgs["is_own"]]
        fig2 = go.Figure(go.Bar(
            x=store_avgs["effective_price"],
            y=store_avgs["label"],
            orientation="h",
            marker_color=colors,
            text=[f"₹{v:.0f}" for v in store_avgs["effective_price"]],
            textposition="outside",
        ))
        fig2.update_layout(
            height=280, margin=dict(l=0, r=40, t=10, b=0),
            plot_bgcolor="white", paper_bgcolor="white",
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9", title="Avg Price (₹)"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Category revenue + Competitor pricing radar
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("🛒 Revenue by Category")
        cat_rev = sales_df.groupby("category")["revenue"].sum().sort_values(ascending=True).reset_index()
        fig3 = px.bar(cat_rev, x="revenue", y="category", orientation="h",
                      color="revenue", color_continuous_scale=["#fed7aa", "#f97316"],
                      text=[f"₹{v/1000:.1f}K" for v in cat_rev["revenue"]])
        fig3.update_traces(textposition="outside")
        fig3.update_layout(
            height=320, margin=dict(l=0, r=40, t=10, b=0),
            plot_bgcolor="white", paper_bgcolor="white",
            coloraxis_showscale=False,
            xaxis_title="Total Revenue (₹)",
        )
        st.plotly_chart(fig3, use_container_width=True)

    with col_b:
        st.subheader("⚠️ Quick Alerts")
        st.markdown("")
        
        # Price alerts
        own_prices = price_df[price_df.is_own][["product", "effective_price"]].rename(columns={"effective_price": "own_price"})
        comp_min = price_df[~price_df.is_own].groupby("product")["effective_price"].min().reset_index()
        comp_min.columns = ["product", "min_comp_price"]
        merged = own_prices.merge(comp_min, on="product")
        overpriced = merged[merged["own_price"] > merged["min_comp_price"] * 1.05].head(3)
        
        critical_stock = inventory_df[inventory_df["status"] == "Critical"].head(3)
        neg_feedback = feedback_df[feedback_df["sentiment"] == "negative"].head(2)

        if len(overpriced):
            for _, row in overpriced.iterrows():
                gap = ((row["own_price"] - row["min_comp_price"]) / row["min_comp_price"]) * 100
                st.markdown(f"""
                <div class='insight-card critical-insight'>
                    <b>💰 Overpriced:</b> {row['product'][:35]}<br>
                    <small>Your price ₹{row['own_price']:.0f} vs competitor ₹{row['min_comp_price']:.0f} (+{gap:.0f}%)</small>
                </div>""", unsafe_allow_html=True)

        if len(critical_stock):
            for _, row in critical_stock.iterrows():
                st.markdown(f"""
                <div class='insight-card warning-insight'>
                    <b>📦 Low Stock:</b> {row['product'][:35]}<br>
                    <small>Only {row['stock_units']} units left · ~{row['days_to_stockout']} days remaining</small>
                </div>""", unsafe_allow_html=True)

        if len(neg_feedback):
            st.markdown(f"""
            <div class='insight-card'>
                <b>💬 Customer Concern:</b><br>
                <small>"{neg_feedback.iloc[0]['feedback']}"</small>
            </div>""", unsafe_allow_html=True)

    # Competitor table
    st.markdown("---")
    st.subheader("🗺️ Competitor Overview")
    store_display = pd.DataFrame(STORES)
    store_display["type"] = store_display["is_own"].map({True: "🟢 Your Store", False: "🔴 Competitor"})
    st.dataframe(
        store_display[["name", "owner", "location", "rating", "type"]].rename(columns={
            "name": "Store Name", "owner": "Owner", "location": "Location",
            "rating": "⭐ Rating", "type": "Type"
        }),
        use_container_width=True, hide_index=True,
    )
