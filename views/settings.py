import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from data.store_data import STORES, PRODUCTS

def render():
    st.markdown("""
    <div class='page-header'>
        <h1 style='color:white; margin:0; font-size:1.8rem;'>⚙️ Store Settings & Configuration</h1>
        <p style='color:#94a3b8; margin:0.5rem 0 0 0; font-size:0.9rem;'>Manage your store profile, products, and competitor list</p>
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["🏪 Store Profile", "📦 Product Manager", "🏢 Competitor Manager", "🔔 Alerts Config"])

    with tab1:
        st.subheader("Your Store Profile")
        col1, col2 = st.columns(2)
        with col1:
            store_name = st.text_input("Store Name", value="Shyam General Stores")
            owner_name = st.text_input("Owner Name", value="Shyam Kumar")
            location = st.text_input("Location / Area", value="Main Bazaar Road, Hyderabad")
            phone = st.text_input("Phone Number", value="+91 98765 43210")
        with col2:
            opening_time = st.time_input("Opening Time")
            closing_time = st.time_input("Closing Time")
            gst_number = st.text_input("GST Number (optional)", placeholder="29XXXXX...")
            upi_id = st.text_input("UPI ID for offers", placeholder="shyam@upi")
        
        st.markdown("---")
        if st.button("💾 Save Store Profile"):
            st.success("✅ Store profile updated successfully!")

    with tab2:
        st.subheader("📦 Product Price Manager")
        st.info("💡 Update your product prices here to keep comparisons accurate.")

        search_product = st.text_input("🔍 Search Product", placeholder="Type product name...")
        
        import pandas as pd
        prod_df = pd.DataFrame(PRODUCTS)
        if search_product:
            prod_df = prod_df[prod_df["name"].str.lower().str.contains(search_product.lower())]
        
        st.markdown("#### Your Current Prices")
        edited = st.data_editor(
            prod_df.rename(columns={"name": "Product", "category": "Category", "base_price": "Your Price (₹)"}),
            column_config={
                "Your Price (₹)": st.column_config.NumberColumn(min_value=0, max_value=10000, step=1, format="₹%d")
            },
            use_container_width=True,
            hide_index=True,
            num_rows="fixed",
        )
        if st.button("💾 Update Prices"):
            st.success(f"✅ {len(edited)} product prices updated!")

        st.markdown("---")
        st.subheader("➕ Add New Product")
        with st.form("add_product"):
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                new_name = st.text_input("Product Name")
            with col_b:
                from data.store_data import CATEGORIES
                new_cat = st.selectbox("Category", CATEGORIES)
            with col_c:
                new_price = st.number_input("Price (₹)", min_value=0, step=1)
            add_btn = st.form_submit_button("➕ Add Product")
            if add_btn and new_name:
                st.success(f"✅ '{new_name}' added at ₹{new_price}!")

    with tab3:
        st.subheader("🏢 Competitor Store Manager")
        import pandas as pd
        comp_df = pd.DataFrame([s for s in STORES if not s["is_own"]])
        st.dataframe(comp_df[["name", "owner", "location", "rating"]].rename(columns={
            "name": "Store", "owner": "Owner", "location": "Area", "rating": "Rating"
        }), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.subheader("➕ Add Competitor")
        with st.form("add_competitor"):
            col_a, col_b = st.columns(2)
            with col_a:
                comp_name = st.text_input("Store Name")
                comp_owner = st.text_input("Owner Name")
            with col_b:
                comp_loc = st.text_input("Location")
                comp_rating = st.slider("Known Rating", 1.0, 5.0, 4.0, 0.1)
            add_comp = st.form_submit_button("➕ Add Competitor")
            if add_comp and comp_name:
                st.success(f"✅ {comp_name} added to your competitor list!")

    with tab4:
        st.subheader("🔔 Price Alert Configuration")
        
        st.markdown("**Alert me when competitors are cheaper by:**")
        price_threshold = st.slider("Price difference threshold (%)", 1, 30, 5)
        
        st.markdown("**Alert me when stock falls below:**")
        stock_threshold = st.slider("Stock threshold (days of stock)", 1, 30, 7)
        
        st.markdown("**Alert channels:**")
        col1, col2 = st.columns(2)
        with col1:
            whatsapp_alert = st.toggle("WhatsApp Alerts", value=True)
            email_alert = st.toggle("Email Alerts", value=False)
        with col2:
            daily_summary = st.toggle("Daily Summary Report", value=True)
            weekly_report = st.toggle("Weekly Insights Report", value=True)
        
        if whatsapp_alert:
            st.text_input("WhatsApp Number", value="+91 98765 43210")
        if email_alert:
            st.text_input("Email Address", placeholder="your@email.com")

        if st.button("💾 Save Alert Settings"):
            st.success(f"✅ Alerts configured: notify when price gap > {price_threshold}%, stock < {stock_threshold} days")
        
        st.markdown("---")
        st.subheader("📅 Data Refresh Settings")
        refresh_freq = st.selectbox("Auto-refresh frequency", ["Every hour", "Every 6 hours", "Daily", "Manual only"])
        st.info(f"📊 Data will refresh: **{refresh_freq}** · Last refreshed: Just now")
