import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Set up page configuration for an expansive corporate dashboard layout
st.set_page_config(page_title="MegaMart BI Expansion Platform", layout="wide")

# =====================================================================
# PHASE 1: REUSED CLEANING & ENGINE CODE (Cached for High Performance)
# =====================================================================
@st.cache_data
def load_and_clean_megamart_data(file_path="megamart_sales.csv"):
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        return None

    # 1. Standardize timeline parameters
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # 2. Recover missing store location mappings logically
    valid_mapping = (
        df[['store_id', 'store_location']]
        .dropna()
        .drop_duplicates()
        .set_index('store_id')['store_location']
        .to_dict()
    )
    df['store_location'] = df['store_location'].fillna(df['store_id'].map(valid_mapping))

    # 3. Operational filter boundary enforcements
    df = df[(df['quantity'] > 0) & (df['unit_price'] > 0)]

    # 4. Feature engineering strategic financial metrics
    df['discount_applied'] = pd.to_numeric(df['discount_applied'], errors='coerce').fillna(0.0)
    df['gross_revenue'] = df['quantity'] * df['unit_price']
    df['discount_amount'] = df['gross_revenue'] * df['discount_applied']
    df['net_revenue'] = df['gross_revenue'] - df['discount_amount']
    
    return df

# Initialize Data Assembly Line
df_raw = load_and_clean_megamart_data("megamart_sales.csv")

if df_raw is None:
    st.error("❌ Error: 'megamart_sales.csv' not found. Please place the CSV file in the same directory as this app.py file.")
else:
    # =====================================================================
    # SIDEBAR CONTROL PANEL (Global Interactive Data Slicers)
    # =====================================================================
    st.sidebar.header("🎯 Global Dashboard Slicers")
    st.sidebar.markdown("Filter the dataset dynamically below to observe structural shifts in performance.")
    
    # Date Range Slider Filter
    min_date = df_raw['date'].min().to_pydatetime()
    max_date = df_raw['date'].max().to_pydatetime()
    selected_date_range = st.sidebar.date_input(
        "Select Reporting Interval",
        value=[min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    # Categorical Multi-Select Filters
    all_channels = df_raw['channel'].dropna().unique()
    selected_channels = st.sidebar.multiselect("Trade Channels", options=all_channels, default=all_channels)
    
    all_segments = df_raw['customer_segment'].dropna().unique()
    selected_segments = st.sidebar.multiselect("Customer Segments", options=all_segments, default=all_segments)

    # Apply Sidebar Filters to Global State DataFrame
    df = df_raw.copy()
    if len(selected_date_range) == 2:
        df = df[(df['date'] >= pd.to_datetime(selected_date_range[0])) & (df['date'] <= pd.to_datetime(selected_date_range[1]))]
    if selected_channels:
        df = df[df['channel'].isin(selected_channels)]
    if selected_segments:
        df = df[df['customer_segment'].isin(selected_segments)]

    # =====================================================================
    # EXECUTIVE MAIN DISPLAY VIEWPORT
    # =====================================================================
    st.title("📊 MegaMart Strategic Expansion Analytics Platform")
    st.markdown("Evaluating multi-channel operational data to deliver an evidence-based investment directive to the board.")
    st.markdown("---")

    # High-Level Executive KPI Summary Row
    total_gross = df['gross_revenue'].sum()
    total_discounts = df['discount_amount'].sum()
    total_net = df['net_revenue'].sum()
    overall_margin_leakage = (total_discounts / total_gross * 100) if total_gross > 0 else 0

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric("Cumulative Gross Volume", f"${total_gross:,.2f}")
    kpi2.metric("Promotional Margin Leakage", f"${total_discounts:,.2f}", delta=f"{overall_margin_leakage:.1f}% Yield Loss", delta_color="inverse")
    kpi3.metric("True Business Value (Net)", f"${total_net:,.2f}")
    kpi4.metric("Audited Transaction Volume", f"{df['bill_id'].nunique():,}")

    st.markdown("---")

    # Creating Navigation Tabs for Clean Separation of Insights
    tab1, tab2, tab3 = st.tabs(["🎯 Strategic Expansion Analytics", "👥 Customer Profiling Matrix", "⚙️ Data Quality & Audit Trails"])

    # -----------------------------------------------------------------
    # TAB 1: STRATEGIC EXPANSION ANALYTICS (Revenue Trap Visualized)
    # -----------------------------------------------------------------
    with tab1:
        st.subheader("📍 The COO's Revenue Trap Validation Check")
        
        # Calculate Location Standings
        loc_perf = df.groupby('store_location')[['gross_revenue', 'net_revenue']].sum().reset_index()
        gross_leader = loc_perf.loc[loc_perf['gross_revenue'].idxmax(), 'store_location']
        net_leader = loc_perf.loc[loc_perf['net_revenue'].idxmax(), 'store_location']
        
        # Display Dynamic Executive Warning Banners
        if gross_leader != net_leader:
            st.error(f"🚨 STRATEGIC ALERT REVEALED: **{gross_leader}** leads on Gross Volume, but **{net_leader}** generates higher Net Profitability. Deep promotional discounting is actively masking true performance values. Investment directives based entirely on gross metrics run counter to bottom-line business value.")
        else:
            st.success(f"✔️ Core Volume Metric Check Passed: **{gross_leader}** leads consistently across both Top-Line Gross and Bottom-Line Net value metrics.")

        # Visual Chart 1: Gross vs. Net Revenue Comparison
        st.markdown("#### Performance Metric Gaps Across Footprints")
        df_melted = loc_perf.melt(id_vars='store_location', value_vars=['gross_revenue', 'net_revenue'], 
                                  var_name='Revenue Type', value_name='Amount')
        df_melted['Revenue Type'] = df_melted['Revenue Type'].map({'gross_revenue': 'Gross Revenue', 'net_revenue': 'Net Revenue (True Value)'})
        
        fig_revenue = px.bar(df_melted, x='store_location', y='Amount', color='Revenue Type', barmode='group',
                             color_discrete_sequence=['#2B6CB0', '#319795'], text_auto='.2s',
                             labels={'store_location': 'Store Location', 'Amount': 'Total Value ($)'})
        
        # FIXED CODE BLOCK: Prevent collapsing layout or invisible bars caused by massive negative outlier ranges
        fig_revenue.update_layout(
            legend_title_text="Financial Pillar", 
            margin=dict(l=60, r=30, t=30, b=50), # Expanded left side margins to make space for Y-Axis labels
            height=500,                         # Explicit pixel height constraints to prevent 0px flattening 
            yaxis=dict(
                showgrid=True,                  # Render layout guidelines for context
                zeroline=True,                  # Force a prominent solid boundary at $0
                zerolinecolor='black',
                zerolinewidth=2
            )
        )
        st.plotly_chart(fig_revenue, use_container_width=True)

        # Performance breakdowns side by side
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.markdown("#### 📦 Profit Contribution by Product Category")
            cat_perf = df.groupby('product_category')[['net_revenue']].sum().sort_values(by='net_revenue', ascending=True).reset_index()
            fig_cat = px.bar(cat_perf, x='net_revenue', y='product_category', orientation='h',
                             color_discrete_sequence=['#4C51BF'], labels={'net_revenue': 'Net Value ($)', 'product_category': 'Category'})
            
            # Additional visual layout safety patch for category losses
            fig_cat.update_layout(margin=dict(l=60, r=20, t=20, b=40), height=400)
            st.plotly_chart(fig_cat, use_container_width=True)
            
        with col_right:
            st.markdown("#### 🌐 Net Value Generation by Trade Channel")
            chan_perf = df.groupby('channel')[['net_revenue']].sum().reset_index()
            fig_chan = px.pie(chan_perf, values='net_revenue', names='channel', hole=0.4,
                              color_discrete_sequence=['#2B6CB0', '#4FD1C5'])
            st.plotly_chart(fig_chan, use_container_width=True)

    # -----------------------------------------------------------------
    # TAB 2: CUSTOMER PROFILING MATRIX
    # -----------------------------------------------------------------
    with tab2:
        st.subheader("👥 High-Value Consumer Segment Optimization Matrix")
        st.markdown("Identify which overlaps of loyalty tiers, population clusters, and purchasing channels yield high profit densities.")
        
        cust_matrix = df.groupby(['customer_segment', 'loyalty_tier', 'channel'])['net_revenue'].sum().reset_index()
        cust_matrix = cust_matrix.sort_values(by='net_revenue', ascending=False)
        
        fig_matrix = px.bar(cust_matrix.head(12), x='net_revenue', y='loyalty_tier', color='channel', facet_col='customer_segment',
                            orientation='h', color_discrete_sequence=['#2B6CB0', '#4FD1C5'],
                            labels={'net_revenue': 'Net Sales ($)', 'loyalty_tier': 'Loyalty Tier'})
        st.plotly_chart(fig_matrix, use_container_width=True)
        
        st.markdown("#### Granular Ledger Data Preview")
        st.dataframe(cust_matrix.style.format({'net_revenue': '${:,.2f}'}), use_container_width=True)

    # -----------------------------------------------------------------
    # TAB 3: DATA QUALITY & AUDIT TRAILS
    # -----------------------------------------------------------------
    with tab3:
        st.subheader("⚙️ Data Governance and Pipeline Transparency Audit Log")
        st.markdown("Proof of data validation steps to show the board that your data pipeline is secure, defensive, and completely reliable.")
        
        # Chronological Matrix Validation Visual
        st.markdown("#### Chronological Reporting Timeline Check (Net Revenue Heatmap View)")
        df['month'] = df['date'].dt.to_period('M').astype(str)
        time_matrix = df.groupby(['month', 'store_location'])['net_revenue'].sum().reset_index()
        
        fig_heat = px.density_heatmap(time_matrix, x='store_location', y='month', z='net_revenue', 
                                      color_continuous_scale='Viridis', labels={'net_revenue': 'Net Performance'})
        st.plotly_chart(fig_heat, use_container_width=True)
        st.caption("⚠️ Visual Verification Rule: A completely blank horizontal bar indicates a store has data collection holes for that interval, revealing hidden system reporting biases.")
