import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import inventory_df, sales_df, CATEGORIES

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>📦 Inventory Monitor</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Track stock levels, predict stockouts, and manage reorder points</p>
    </div>
    """, unsafe_allow_html=True)

    # Summary
    total = len(inventory_df)
    ok = len(inventory_df[inventory_df["status"] == "OK"])
    low = len(inventory_df[inventory_df["status"] == "Low"])
    critical = len(inventory_df[inventory_df["status"] == "Critical"])

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.metric("📦 Total Products", total)
    with c2: st.metric("✅ Well Stocked", ok)
    with c3: st.metric("⚠️ Low Stock", low, delta="Reorder soon", delta_color="inverse")
    with c4: st.metric("🚨 Critical", critical, delta="Reorder NOW", delta_color="inverse")

    st.markdown("---")

    # Category filter
    cat_filter = st.selectbox("📂 Filter by Category", ["All Categories"] + CATEGORIES)
    df = inventory_df.copy()
    if cat_filter != "All Categories":
        df = df[df["category"] == cat_filter]

    col1, col2 = st.columns([2, 3])

    with col1:
        st.subheader("🚦 Stock Status Breakdown")
        status_counts = df["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        colors = {"OK": "#10b981", "Low": "#f59e0b", "Critical": "#ef4444"}
        fig = px.pie(
            status_counts, names="Status", values="Count",
            color="Status", color_discrete_map=colors,
            hole=0.5,
        )
        fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("📊 Stock by Category")
        cat_stock = df.groupby("category")["stock_units"].sum().sort_values(ascending=True).reset_index()
        fig2 = px.bar(cat_stock, x="stock_units", y="category", orientation="h",
                      color="stock_units", color_continuous_scale=["#fca5a5", "#10b981"])
        fig2.update_layout(height=300, margin=dict(l=0, r=30, t=10, b=0),
                           plot_bgcolor="white", paper_bgcolor="white",
                           coloraxis_showscale=False, xaxis_title="Total Units")
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader("🚨 Critical & Low Stock Items")

        critical_items = df[df["status"].isin(["Critical", "Low"])].sort_values("stock_units")

        for _, row in critical_items.iterrows():
            pct = min(100, int(row["stock_units"] / max(1, row["reorder_level"]) * 100))
            bar_color = "#ef4444" if row["status"] == "Critical" else "#f59e0b"
            icon = "🚨" if row["status"] == "Critical" else "⚠️"
            st.markdown(f"""
            <div style='background:white; border-radius:10px; padding:1rem; margin:0.4rem 0;
                        border-left:4px solid {bar_color}; box-shadow:0 1px 3px rgba(0,0,0,0.06);'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;'>
                    <span style='font-weight:600; font-size:0.85rem;'>{icon} {row['product']}</span>
                    <span style='font-size:0.75rem; color:#64748b;'>{row['category']}</span>
                </div>
                <div style='background:#f1f5f9; border-radius:4px; height:6px; margin-bottom:6px;'>
                    <div style='background:{bar_color}; width:{pct}%; height:100%; border-radius:4px;'></div>
                </div>
                <div style='display:flex; gap:1.5rem; font-size:0.75rem; color:#64748b;'>
                    <span>📦 Stock: <b style='color:#0f172a;'>{int(row['stock_units'])} units</b></span>
                    <span>🔁 Reorder at: <b style='color:#0f172a;'>{int(row['reorder_level'])}</b></span>
                    <span>⏳ ~{int(row['days_to_stockout'])} days left</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Full inventory table
    st.markdown("---")
    st.subheader("📋 Full Inventory Table")

    status_order = {"Critical": 0, "Low": 1, "OK": 2}
    display_df = df.sort_values("status", key=lambda x: x.map(status_order)).copy()
    display_df = display_df[["product", "category", "stock_units", "reorder_level", "days_to_stockout", "status"]]
    display_df.columns = ["Product", "Category", "Stock (Units)", "Reorder Level", "Days to Stockout", "Status"]

    def color_status(val):
        colors = {"OK": "color: #10b981; font-weight:700", "Low": "color: #f59e0b; font-weight:700", "Critical": "color: #ef4444; font-weight:700"}
        return colors.get(val, "")

    styled = display_df.style.applymap(color_status, subset=["Status"])
    st.dataframe(styled, use_container_width=True, hide_index=True, height=400)

    # Trend: most sold (likely needs restocking most)
    st.markdown("---")
    st.subheader("🔥 High-Velocity Products (Most Sold — Watch Stock Closely)")
    top_sold = sales_df.groupby("product")["units_sold"].sum().sort_values(ascending=False).head(10).reset_index()
    top_sold.columns = ["Product", "Total Units Sold (30d)"]
    fig3 = px.bar(top_sold, x="Total Units Sold (30d)", y="Product", orientation="h",
                  color="Total Units Sold (30d)", color_continuous_scale=["#fed7aa", "#f97316"])
    fig3.update_layout(height=350, margin=dict(l=0, r=30, t=10, b=0),
                       plot_bgcolor="white", paper_bgcolor="white", coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)
