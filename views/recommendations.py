import streamlit as st
import plotly.express as px
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import price_df, sales_df, inventory_df, feedback_df, trends_df

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>🎯 AI-Powered Recommendations</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Smart insights and action items to help Shyam General Stores compete better</p>
    </div>
    """, unsafe_allow_html=True)

    # ──────────────── PRICE RECOMMENDATIONS ────────────────
    st.subheader("💰 Pricing Action Items")

    own_df = price_df[price_df.is_own][["product", "category", "effective_price"]].rename(columns={"effective_price": "your_price"})
    comp_df = price_df[~price_df.is_own].groupby("product").agg(
        min_comp=("effective_price", "min"),
        avg_comp=("effective_price", "mean"),
    ).reset_index()
    merged = own_df.merge(comp_df, on="product")
    merged["gap_pct"] = ((merged["your_price"] - merged["min_comp"]) / merged["min_comp"] * 100).round(1)
    merged["suggested_price"] = (merged["min_comp"] * 0.985).round(0)

    overpriced = merged[merged["gap_pct"] > 5].sort_values("gap_pct", ascending=False)
    underpriced = merged[merged["gap_pct"] < -5]

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("#### 🔻 Reduce These Prices to Win Customers")
        for _, row in overpriced.head(8).iterrows():
            rev_impact = row["your_price"] - row["suggested_price"]
            st.markdown(f"""
            <div class='insight-card critical-insight'>
                <b>{row['product'][:40]}</b><br>
                <div style='display:flex; gap:2rem; margin-top:6px; font-size:0.82rem;'>
                    <span>Current: <b>₹{row['your_price']:.0f}</b></span>
                    <span>Competitor's best: <b>₹{row['min_comp']:.0f}</b></span>
                    <span style='color:#ef4444;'>Gap: +{row['gap_pct']:.0f}%</span>
                </div>
                <div style='margin-top:4px; font-size:0.82rem; color:#10b981;'>
                    ✅ Suggested price: ₹{row['suggested_price']:.0f} 
                    <span style='color:#64748b;'>(reduce by ₹{rev_impact:.0f})</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with c2:
        st.markdown("#### 🔺 Opportunity to Increase Margin")
        for _, row in underpriced.head(6).iterrows():
            extra = row["min_comp"] - row["your_price"]
            st.markdown(f"""
            <div class='insight-card positive-insight'>
                <b>{row['product'][:40]}</b><br>
                <div style='display:flex; gap:2rem; margin-top:6px; font-size:0.82rem;'>
                    <span>Your price: <b style='color:#10b981;'>₹{row['your_price']:.0f}</b></span>
                    <span>Competitor: <b>₹{row['min_comp']:.0f}</b></span>
                </div>
                <div style='margin-top:4px; font-size:0.82rem; color:#f97316;'>
                    💡 You can raise by up to ₹{extra * 0.7:.0f} and still be cheapest
                </div>
            </div>
            """, unsafe_allow_html=True)

        if len(underpriced) == 0:
            st.info("No products found where you are significantly cheaper than competitors.")

    st.markdown("---")

    # ──────────────── STOCK RECOMMENDATIONS ────────────────
    st.subheader("📦 Inventory Reorder Recommendations")

    # Combine inventory + sales velocity
    sales_velocity = sales_df.groupby("product")["units_sold"].mean().reset_index()
    sales_velocity.columns = ["product", "avg_daily_sales"]
    inv_rec = inventory_df.merge(sales_velocity, on="product", how="left")
    inv_rec["avg_daily_sales"] = inv_rec["avg_daily_sales"].fillna(1)
    inv_rec["days_cover"] = (inv_rec["stock_units"] / inv_rec["avg_daily_sales"]).round(0)
    inv_rec["reorder_qty"] = (inv_rec["avg_daily_sales"] * 14).round(0).astype(int)  # 2-week buffer

    urgent = inv_rec[inv_rec["days_cover"] < 7].sort_values("days_cover")
    
    col_a, col_b = st.columns([2, 3])

    with col_a:
        st.markdown("#### 🚨 Urgent Reorders (< 7 days stock)")
        for _, row in urgent.head(8).iterrows():
            pct = min(100, max(5, int(row["days_cover"] / 14 * 100)))
            st.markdown(f"""
            <div style='background:white; border-radius:8px; padding:0.8rem; margin:0.3rem 0;
                        border-left:4px solid {"#ef4444" if row["days_cover"] < 3 else "#f59e0b"};
                        box-shadow:0 1px 3px rgba(0,0,0,0.05);'>
                <b style='font-size:0.82rem;'>{row['product'][:35]}</b><br>
                <div style='background:#f1f5f9; border-radius:3px; height:5px; margin:5px 0;'>
                    <div style='background:{"#ef4444" if row["days_cover"]<3 else "#f59e0b"}; width:{pct}%; height:100%; border-radius:3px;'></div>
                </div>
                <span style='font-size:0.75rem; color:#64748b;'>
                    ⏳ {int(row['days_cover'])} days left · 
                    🔁 Order <b>{row['reorder_qty']} units</b>
                </span>
            </div>
            """, unsafe_allow_html=True)

    with col_b:
        st.markdown("#### 📈 Stock vs Sales Velocity")
        top_vel = inv_rec.sort_values("avg_daily_sales", ascending=False).head(15)
        fig = px.scatter(
            top_vel, x="avg_daily_sales", y="stock_units",
            size="reorder_qty", color="days_cover",
            hover_name="product",
            color_continuous_scale=["#ef4444", "#f59e0b", "#10b981"],
            labels={"avg_daily_sales": "Avg Daily Sales", "stock_units": "Current Stock", "days_cover": "Days Cover"},
        )
        fig.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0),
                          plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # ──────────────── MARKET TRENDS ────────────────
    st.subheader("📈 Market Demand Trends by Category")
    fig2 = px.line(
        trends_df, x="date", y="demand_index", color="category",
        title=None, labels={"demand_index": "Demand Index", "date": ""},
    )
    fig2.update_layout(
        height=320, margin=dict(l=0, r=0, t=10, b=0),
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        legend=dict(orientation="h", yanchor="bottom", y=1, xanchor="left", x=0),
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # ──────────────── STRATEGIC RECOMMENDATIONS ────────────────
    st.subheader("🎯 Strategic Business Recommendations")

    strategies = [
        {
            "icon": "🏷️",
            "title": "Launch a Loyalty Program",
            "desc": "Introduce a points-based system — for every ₹100 spent, give 5 points redeemable on next purchase. Competitors like Balaji Super Mart are winning repeat customers. A simple stamped loyalty card can start this.",
            "impact": "High",
            "effort": "Low",
            "timeline": "1 week",
        },
        {
            "icon": "📱",
            "title": "WhatsApp Weekly Offers",
            "desc": "Send a weekly offer message to your regular customers on WhatsApp. Feature 3–5 products with discounts. This keeps Shyam General Stores top-of-mind and drives footfall without advertising costs.",
            "impact": "High",
            "effort": "Low",
            "timeline": "Immediate",
        },
        {
            "icon": "📦",
            "title": "Bundle Deals for High-Velocity Items",
            "desc": "Create combo bundles (e.g., Rice + Dal + Oil) at a slight discount. Customers perceive value; you move inventory faster and increase basket size per visit.",
            "impact": "Medium",
            "effort": "Low",
            "timeline": "3 days",
        },
        {
            "icon": "💰",
            "title": "Match Prices on Top 5 Loss-Leaders",
            "desc": "Identify the 5 products where customers leave to buy elsewhere (Toor Dal, Sunflower Oil, Rice). Bring your prices within 2–3% of competitors on just these items. You don't have to cut all prices.",
            "impact": "High",
            "effort": "Medium",
            "timeline": "This week",
        },
        {
            "icon": "📊",
            "title": "Track Competitor Offers Weekly",
            "desc": "Dedicate 20 minutes every Monday morning to check competitor prices on 10 key products. Use this app to update prices. This replaces the 1–2 hours/day currently spent manually.",
            "impact": "Medium",
            "effort": "Low",
            "timeline": "Ongoing",
        },
        {
            "icon": "🌅",
            "title": "Early Morning / Evening Peak Hours Offers",
            "desc": "Offer 5% discount from 7–9 AM and 6–8 PM (peak shopping times). Market this to nearby housewives and office-goers. This positions Shyam General as the neighborhood convenience store.",
            "impact": "Medium",
            "effort": "Low",
            "timeline": "2 days",
        },
    ]

    cols = st.columns(2)
    for i, s in enumerate(strategies):
        impact_colors = {"High": "#10b981", "Medium": "#f59e0b", "Low": "#64748b"}
        with cols[i % 2]:
            st.markdown(f"""
            <div style='background:white; border-radius:12px; padding:1.2rem; margin:0.5rem 0;
                        box-shadow:0 2px 8px rgba(0,0,0,0.07); border:1px solid #f1f5f9;'>
                <div style='font-size:1.5rem; margin-bottom:6px;'>{s["icon"]}</div>
                <div style='font-weight:700; font-size:0.95rem; color:#0f172a; margin-bottom:8px;'>{s["title"]}</div>
                <div style='font-size:0.82rem; color:#475569; line-height:1.5; margin-bottom:10px;'>{s["desc"]}</div>
                <div style='display:flex; gap:1rem; font-size:0.73rem;'>
                    <span style='background:{impact_colors[s["impact"]]}20; color:{impact_colors[s["impact"]]}; 
                                 padding:2px 8px; border-radius:20px; font-weight:600;'>
                        Impact: {s["impact"]}
                    </span>
                    <span style='background:#f1f5f9; color:#64748b; padding:2px 8px; border-radius:20px;'>
                        ⏰ {s["timeline"]}
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
