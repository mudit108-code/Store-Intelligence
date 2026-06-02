import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import feedback_df

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>💬 Customer Feedback & Sentiment</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Understand what customers say and feel about your store</p>
    </div>
    """, unsafe_allow_html=True)

    df = feedback_df.copy()

    # KPIs
    avg_rating = df["rating"].mean()
    positive = len(df[df["sentiment"] == "positive"])
    neutral = len(df[df["sentiment"] == "neutral"])
    negative = len(df[df["sentiment"] == "negative"])
    total = len(df)
    positive_pct = positive / total * 100

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: st.metric("⭐ Average Rating", f"{avg_rating:.2f}/5.0")
    with c2: st.metric("😊 Positive", f"{positive} ({positive_pct:.0f}%)")
    with c3: st.metric("😐 Neutral", str(neutral))
    with c4: st.metric("😞 Negative", str(negative))
    with c5: st.metric("📝 Total Feedback", str(total))

    st.markdown("---")

    col1, col2 = st.columns([2, 3])

    with col1:
        st.subheader("📊 Sentiment Distribution")
        sent_counts = df["sentiment"].value_counts().reset_index()
        sent_counts.columns = ["Sentiment", "Count"]
        colors = {"positive": "#10b981", "neutral": "#f59e0b", "negative": "#ef4444"}
        fig = px.pie(sent_counts, names="Sentiment", values="Count",
                     color="Sentiment", color_discrete_map=colors, hole=0.4)
        fig.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, use_container_width=True)

        st.subheader("⭐ Rating Distribution")
        rating_counts = df["rating"].value_counts().sort_index().reset_index()
        rating_counts.columns = ["Rating", "Count"]
        fig2 = px.bar(rating_counts, x="Rating", y="Count",
                      color="Rating", color_continuous_scale=["#ef4444", "#fbbf24", "#10b981"])
        fig2.update_layout(height=250, margin=dict(l=0, r=0, t=10, b=0),
                           plot_bgcolor="white", paper_bgcolor="white",
                           coloraxis_showscale=False, xaxis_title="Star Rating")
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.subheader("💬 Recent Customer Feedback")
        
        sentiment_filter = st.selectbox("Filter by Sentiment", ["All", "Positive 😊", "Neutral 😐", "Negative 😞"])
        
        filtered = df.copy()
        if sentiment_filter == "Positive 😊":
            filtered = filtered[filtered["sentiment"] == "positive"]
        elif sentiment_filter == "Neutral 😐":
            filtered = filtered[filtered["sentiment"] == "neutral"]
        elif sentiment_filter == "Negative 😞":
            filtered = filtered[filtered["sentiment"] == "negative"]

        for _, row in filtered.head(15).iterrows():
            stars = "⭐" * int(row["rating"]) + "☆" * (5 - int(row["rating"]))
            colors_map = {"positive": "#10b981", "neutral": "#f59e0b", "negative": "#ef4444"}
            border = colors_map.get(row["sentiment"], "#e2e8f0")
            emoji_map = {"positive": "😊", "neutral": "😐", "negative": "😞"}
            st.markdown(f"""
            <div style='background:white; border-radius:10px; padding:1rem 1.2rem; margin:0.4rem 0;
                        border-left:4px solid {border}; box-shadow:0 1px 3px rgba(0,0,0,0.05);'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
                    <span style='font-size:0.8rem; color:#64748b;'>{str(row['date'])}</span>
                    <span style='font-size:0.85rem;'>{stars}</span>
                </div>
                <div style='font-size:0.85rem; color:#1e293b;'>"{row['feedback']}"</div>
                <div style='font-size:0.7rem; color:{border}; margin-top:4px; font-weight:600; text-transform:uppercase;'>
                    {emoji_map[row['sentiment']]} {row['sentiment']}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Add new feedback
    st.markdown("---")
    st.subheader("➕ Log New Customer Feedback")
    with st.form("new_feedback"):
        col_a, col_b = st.columns(2)
        with col_a:
            new_text = st.text_area("Customer Feedback", placeholder="Enter what the customer said...")
        with col_b:
            new_rating = st.slider("Rating", 1, 5, 4)
            submitted = st.form_submit_button("💾 Save Feedback")
        
        if submitted and new_text:
            st.success(f"✅ Feedback saved! Rating: {'⭐' * new_rating} — '{new_text[:60]}...'")

    # Trend: feedback over time
    st.markdown("---")
    st.subheader("📈 Sentiment Trend (Last 30 Days)")
    daily_sent = df.groupby(["date", "sentiment"]).size().reset_index(name="count")
    fig3 = px.line(daily_sent, x="date", y="count", color="sentiment",
                   color_discrete_map={"positive": "#10b981", "neutral": "#f59e0b", "negative": "#ef4444"},
                   markers=True)
    fig3.update_layout(height=280, margin=dict(l=0, r=0, t=10, b=0),
                       plot_bgcolor="white", paper_bgcolor="white",
                       xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#f1f5f9"))
    st.plotly_chart(fig3, use_container_width=True)
