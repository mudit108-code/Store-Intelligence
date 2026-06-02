import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import price_df, STORES, CATEGORIES

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>💰 Price Intelligence Center</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Compare your prices against 4 nearby kirana stores in real-time</p>
    </div>
    """, unsafe_allow_html=True)

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_cat = st.selectbox("📂 Filter by Category", ["All Categories"] + CATEGORIES)
    with col2:
        price_filter = st.selectbox("📊 Show Products Where I Am", ["All", "Overpriced vs Competitors", "Competitive", "Cheapest"])
    with col3:
        selected_stores = st.multiselect("🏪 Compare Against", 
            [s["name"] for s in STORES if not s["is_own"]], 
            default=[s["name"] for s in STORES if not s["is_own"]])

    # Filter data
    df = price_df.copy()
    if selected_cat != "All Categories":
        df = df[df["category"] == selected_cat]
    if selected_stores:
        df = df[(df["is_own"]) | (df["store_name"].isin(selected_stores))]

    # Pivot for comparison
    own_df = df[df.is_own][["product", "category", "effective_price"]].rename(columns={"effective_price": "your_price"})
    comp_df = df[~df.is_own].groupby("product").agg(
        min_competitor_price=("effective_price", "min"),
        avg_competitor_price=("effective_price", "mean"),
        cheapest_store=("store_name", lambda x: x[df.loc[x.index, "effective_price"].idxmin()] if len(x) else "")
    ).reset_index()
    
    comparison = own_df.merge(comp_df, on="product", how="left")
    comparison["price_diff"] = comparison["your_price"] - comparison["min_competitor_price"]
    comparison["price_diff_pct"] = (comparison["price_diff"] / comparison["min_competitor_price"] * 100).round(1)
    comparison["status"] = comparison["price_diff_pct"].apply(
        lambda x: "⚠️ Overpriced" if x > 5 else ("✅ Competitive" if x >= -5 else "🏆 Cheapest")
    )

    if price_filter == "Overpriced vs Competitors":
        comparison = comparison[comparison["price_diff_pct"] > 5]
    elif price_filter == "Competitive":
        comparison = comparison[(comparison["price_diff_pct"] >= -5) & (comparison["price_diff_pct"] <= 5)]
    elif price_filter == "Cheapest":
        comparison = comparison[comparison["price_diff_pct"] < -5]

    # Summary metrics
    total = len(comparison)
    overpriced = len(comparison[comparison["price_diff_pct"] > 5])
    competitive = len(comparison[(comparison["price_diff_pct"] >= -5) & (comparison["price_diff_pct"] <= 5)])
    cheapest = len(comparison[comparison["price_diff_pct"] < -5])
    avg_premium = comparison["price_diff_pct"].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: st.metric("Total Products", total)
    with c2: st.metric("⚠️ Overpriced", overpriced, delta="Lose customers")
    with c3: st.metric("✅ Competitive", competitive)
    with c4: st.metric("🏆 Cheapest", cheapest, delta="Attract customers")
    with c5: st.metric("Avg Price Premium", f"{avg_premium:+.1f}%", delta_color="inverse" if avg_premium > 0 else "normal")

    st.markdown("---")

    # Price gap chart
    col_chart, col_table = st.columns([2, 3])
    
    with col_chart:
        st.subheader("📊 Price Gap Analysis")
        top_gaps = comparison.nlargest(12, "price_diff_pct")[["product", "price_diff_pct", "status"]].copy()
        top_gaps["short_name"] = top_gaps["product"].str[:30]
        colors = ["#ef4444" if x > 5 else ("#10b981" if x < -5 else "#f59e0b") for x in top_gaps["price_diff_pct"]]
        fig = go.Figure(go.Bar(
            y=top_gaps["short_name"],
            x=top_gaps["price_diff_pct"],
            orientation="h",
            marker_color=colors,
            text=[f"{v:+.1f}%" for v in top_gaps["price_diff_pct"]],
            textposition="outside",
        ))
        fig.add_vline(x=0, line_dash="dash", line_color="#64748b", line_width=1.5)
        fig.update_layout(
            height=400, margin=dict(l=0, r=50, t=10, b=0),
            plot_bgcolor="white", paper_bgcolor="white",
            xaxis_title="Price Difference vs Cheapest Competitor (%)",
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_table:
        st.subheader("📋 Full Price Comparison Table")
        display_df = comparison[["product", "category", "your_price", "min_competitor_price", "price_diff_pct", "status", "cheapest_store"]].copy()
        display_df.columns = ["Product", "Category", "Your Price (₹)", "Best Competitor (₹)", "Gap %", "Status", "Cheapest Store"]
        display_df["Your Price (₹)"] = display_df["Your Price (₹)"].apply(lambda x: f"₹{x:.0f}")
        display_df["Best Competitor (₹)"] = display_df["Best Competitor (₹)"].apply(lambda x: f"₹{x:.0f}")
        display_df["Gap %"] = display_df["Gap %"].apply(lambda x: f"{x:+.1f}%")
        display_df["Cheapest Store"] = display_df["Cheapest Store"].str.replace(" General Stores", "").str.replace(" Provisions", "").str.replace(" Super Mart", "")
        st.dataframe(display_df, use_container_width=True, height=400, hide_index=True)

    # Store-by-store breakdown
    st.markdown("---")
    st.subheader("🏪 Store-by-Store Price Comparison Heatmap")
    
    if selected_cat != "All Categories":
        heat_df = price_df[price_df["category"] == selected_cat].copy()
    else:
        heat_df = price_df.copy()

    # Sample 15 products for readability
    sample_products = heat_df["product"].unique()[:15]
    heat_pivot = heat_df[heat_df["product"].isin(sample_products)].pivot_table(
        index="product", columns="store_name", values="effective_price"
    )
    heat_pivot.index = heat_pivot.index.str[:28]
    
    fig2 = px.imshow(
        heat_pivot,
        color_continuous_scale=["#10b981", "#fbbf24", "#ef4444"],
        aspect="auto",
        text_auto=".0f",
    )
    fig2.update_layout(
        height=420, margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(title="Price (₹)"),
        xaxis_title="",
    )
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("💡 Green = cheapest · Red = most expensive · Numbers are effective prices in ₹")

    # Discount tracker
    st.markdown("---")
    st.subheader("🏷️ Active Competitor Discounts")
    disc_df = price_df[(~price_df.is_own) & (price_df.discount_pct > 0)].copy()
    disc_df = disc_df[["product", "store_name", "price", "discount_pct", "effective_price", "category"]]
    disc_df.columns = ["Product", "Store", "MRP (₹)", "Discount %", "Effective Price (₹)", "Category"]
    disc_df["MRP (₹)"] = disc_df["MRP (₹)"].apply(lambda x: f"₹{x:.0f}")
    disc_df["Effective Price (₹)"] = disc_df["Effective Price (₹)"].apply(lambda x: f"₹{x:.0f}")
    disc_df["Discount %"] = disc_df["Discount %"].apply(lambda x: f"🔴 {x:.0f}% off")
    st.dataframe(disc_df, use_container_width=True, hide_index=True)
