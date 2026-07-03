import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go


# 1. PAGE CONFIGURATION & DYNAMIC LAYOUT

st.set_page_config(
    page_title="European Bank Churn Analytics",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Native Settings Integration with Custom Hover Container Styles
st.markdown("""
    <style>
    .main-title { 
        font-size: 2.4rem; 
        font-weight: 800; 
        margin-bottom: 0.5rem; 
        font-family: 'Helvetica Neue', Arial, sans-serif;
    }
    .sub-title { 
        font-size: 1.1rem; 
        margin-bottom: 2rem; 
        opacity: 0.8;
    }
    .header-box {
        padding: 15px 20px;
        background-color: rgba(128, 128, 128, 0.1);
        border-radius: 8px;
        border-left: 5px solid #3366cc;
        margin-bottom: 25px;
    }
    /* Dynamic Section Container that adapts to Light/Dark themes automatically */
    .section-container {
        padding: 25px;
        border-radius: 12px;
        margin-bottom: 30px;
        border: 1px solid rgba(128, 128, 128, 0.2);
        background-color: rgba(128, 128, 128, 0.05);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        transition: transform 0.3s ease;
    }
    .section-container:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 16px rgba(128, 128, 128, 0.15);
    }
    /* Interactive KPI Cards */
    .metric-card { 
        padding: 20px; 
        border-radius: 10px; 
        border: 1px solid rgba(128, 128, 128, 0.3);
        background-color: rgba(128, 128, 128, 0.08);
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    .metric-card h5 {
        margin-bottom: 5px;
        font-weight: 500;
        opacity: 0.8;
    }
    .metric-card h2 {
        margin: 0;
        font-weight: 800;
        font-size: 28px;
    }
    .section-header {
        border-bottom: 2px solid rgba(128, 128, 128, 0.2);
        padding-bottom: 8px;
        margin-bottom: 20px;
        font-weight: 700;
        font-size: 22px;
    }
    </style>
""", unsafe_allow_html=True)

# 2. DATA INGESTION & PREPARATION PIPELINE

@st.cache_data
def load_and_preprocess_data():
    df = pd.read_csv("European_Bank.csv")
    
    fields_to_drop = ['Surname', 'Year', 'CustomerId']
    for col in fields_to_drop:
        if col in df.columns:
            df = df.drop(columns=[col])
        
    # Age Segmentation
    age_bins = [0, 29, 45, 60, 120]
    age_labels = ['<30', '30–45', '46–60', '60+']
    df['AgeSegment'] = pd.cut(df['Age'], bins=age_bins, labels=age_labels)
    
    # Credit Score Bands
    cs_bins = [0, 579, 669, 900]
    cs_labels = ['Low', 'Medium', 'High']
    df['CreditScoreBand'] = pd.cut(df['CreditScore'], bins=cs_bins, labels=cs_labels)
    
    # Tenure Groups
    tenure_bins = [-1, 2, 7, 20]
    tenure_labels = ['New', 'Mid-term', 'Long-term']
    df['TenureGroup'] = pd.cut(df['Tenure'], bins=tenure_bins, labels=tenure_labels)
    
    # Balance Segments
    balance_bins = [-1, 1, 100000, df['Balance'].max() + 1]
    balance_labels = ['Zero-balance', 'Low-balance', 'High-balance']
    df['BalanceSegment'] = pd.cut(df['Balance'], bins=balance_bins, labels=balance_labels)
    
    return df

try:
    df_clean = load_and_preprocess_data()
except Exception as e:
    st.error(f"Error loading dataset. Please check if 'European_Bank.csv' is in your project directory. Details: {e}")
    st.stop()

# 
# 3. SIDEBAR FILTERS & INTERACTIVE CAPABILITIES

st.sidebar.title("Analytics Control Panel")
st.sidebar.markdown("Filter options below to dynamically update executive KPIs and visualizations.")

geo_filter = st.sidebar.multiselect("Geography", options=df_clean['Geography'].unique(), default=df_clean['Geography'].unique())
gender_filter = st.sidebar.multiselect("Gender", options=df_clean['Gender'].unique(), default=df_clean['Gender'].unique())
age_filter = st.sidebar.multiselect("Age Segment", options=list(df_clean['AgeSegment'].unique()), default=list(df_clean['AgeSegment'].unique()))

filtered_df = df_clean[
    (df_clean['Geography'].isin(geo_filter)) &
    (df_clean['Gender'].isin(gender_filter)) &
    (df_clean['AgeSegment'].isin(age_filter))
]

# ----------------------------------------------------
# 4. APP TITLE & EXECUTIVE HEADERS
# ----------------------------------------------------
st.markdown('<div class="header-box"><div class="main-title">Customer Segmentation & Churn Pattern Analytics</div><div class="sub-title">European Central Bank Executive Dashboard • Portfolio Risk Intelligence Hub</div></div>', unsafe_allow_html=True)

# ----------------------------------------------------
# 5. CORE KPI MODULE (Line Alignment Setup)
# ----------------------------------------------------
high_value_df = filtered_df[filtered_df['BalanceSegment'] == 'High-balance']
active_members = filtered_df[filtered_df['IsActiveMember'] == 1]
inactive_members = filtered_df[filtered_df['IsActiveMember'] == 0]

overall_churn = filtered_df['Exited'].mean() * 100 if len(filtered_df) > 0 else 0
high_value_churn = high_value_df['Exited'].mean() * 100 if len(high_value_df) > 0 else 0
inactive_churn = inactive_members['Exited'].mean() * 100 if len(inactive_members) > 0 else 0
active_churn = active_members['Exited'].mean() * 100 if len(active_members) > 0 else 0

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
with kpi_col1:
    st.markdown('<div class="metric-card"><h5>Overall Churn Rate</h5><h2>' + f"{overall_churn:.2f}%" + '</h2></div>', unsafe_allow_html=True)
with kpi_col2:
    st.markdown('<div class="metric-card"><h5>High-Value Churn Ratio</h5><h2>' + f"{high_value_churn:.2f}%" + '</h2></div>', unsafe_allow_html=True)
with kpi_col3:
    st.markdown('<div class="metric-card"><h5>Inactivity Risk Index</h5><h2>' + f"{inactive_churn:.2f}%" + '</h2></div>', unsafe_allow_html=True)
with kpi_col4:
    st.markdown('<div class="metric-card"><h5>Active Member Churn</h5><h2>' + f"{active_churn:.2f}%" + '</h2></div>', unsafe_allow_html=True)

st.write("##")

# ----------------------------------------------------
# 6. COMPREHENSIVE SINGLE LONG PAGE MODULES
# ----------------------------------------------------

# MODULE 1: GEOGRAPHIC & DEMOGRAPHIC INSIGHTS
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h3 class="section-header">1. Geographic & Demographic Insights</h3>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    geo_churn = filtered_df.groupby('Geography')['Exited'].mean().reset_index()
    geo_churn['Exited'] = geo_churn['Exited'] * 100
    fig_geo = px.bar(
        geo_churn, x='Geography', y='Exited',
        title='Geographic Risk Index (Churn Rate by Country)',
        labels={'Exited': 'Churn Rate (%)', 'Geography': 'Country'},
        color='Geography', color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig_geo.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_geo, use_container_width=True)
    
with col2:
    age_churn = filtered_df.groupby('AgeSegment', observed=False)['Exited'].mean().reset_index()
    age_churn['Exited'] = age_churn['Exited'] * 100
    fig_age = px.line(
        age_churn, x='AgeSegment', y='Exited', markers=True,
        title='Churn Progression Across Demographics (Age Segments)',
        labels={'Exited': 'Churn Rate (%)', 'AgeSegment': 'Age Band'}
    )
    fig_age.update_traces(line_color='#EF4444', marker=dict(size=8))
    fig_age.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_age, use_container_width=True)

st.write("##### Cross-Sectional Regional Churn Heatmap Matrix")
if not filtered_df.empty:
    geo_age_matrix = filtered_df.groupby(['Geography', 'AgeSegment'], observed=False)['Exited'].mean().unstack() * 100
    fig_heatmap = px.imshow(
        geo_age_matrix,
        text_auto=".1f",
        labels=dict(x="Age Bracket", y="Country", color="Churn Rate (%)"),
        color_continuous_scale='Reds'
    )
    fig_heatmap.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_heatmap, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# MODULE 2: FINANCIAL PROFILES & SEGMENT BEHAVIOR
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h3 class="section-header">2. Financial Profiles & Segment Behavior</h3>', unsafe_allow_html=True)
b1, b2 = st.columns(2)
with b1:
    cs_churn = filtered_df.groupby('CreditScoreBand', observed=False)['Exited'].mean().reset_index()
    cs_churn['Exited'] = cs_churn['Exited'] * 100
    fig_cs = px.bar(
        cs_churn, x='CreditScoreBand', y='Exited',
        title='Churn Vulnerability by Credit Score Band',
        labels={'Exited': 'Churn Rate (%)', 'CreditScoreBand': 'Credit Band'},
        color_discrete_sequence=['#3B82F6']
    )
    fig_cs.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_cs, use_container_width=True)
    
with b2:
    tenure_churn = filtered_df.groupby('TenureGroup', observed=False)['Exited'].mean().reset_index()
    tenure_churn['Exited'] = tenure_churn['Exited'] * 100
    fig_tenure = px.bar(
        tenure_churn, x='TenureGroup', y='Exited',
        title='Tenure Longevity vs. Retention Rate',
        labels={'Exited': 'Churn Rate (%)', 'TenureGroup': 'Tenure Bracket'},
        color_discrete_sequence=['#10B981']
    )
    fig_tenure.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_tenure, use_container_width=True)

st.write("##### Product Holding and Engagement Optimization Matrix")
prod_churn = filtered_df.groupby(['NumOfProducts', 'IsActiveMember'])['Exited'].mean().reset_index()
prod_churn['Exited'] = prod_churn['Exited'] * 100
prod_churn['Membership'] = prod_churn['IsActiveMember'].map({1: 'Active Member', 0: 'Inactive Member'})

fig_prod = px.bar(
        prod_churn, x='NumOfProducts', y='Exited', color='Membership',
        barmode='group',
        labels={'Exited': 'Churn Rate (%)', 'NumOfProducts': 'Number of Bank Products'}
)
fig_prod.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
st.plotly_chart(fig_prod, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# MODULE 3: HIGH-VALUE CUSTOMER RISK EXPLORER
st.markdown('<div class="section-container">', unsafe_allow_html=True)
st.markdown('<h3 class="section-header">3. High-Value Customer Risk Explorer</h3>', unsafe_allow_html=True)
st.write("##### Dynamic Revenue Risk Profiling Map (Balance vs Salary)")

sample_df = high_value_df.sample(n=min(len(high_value_df), 1500), random_state=42) if len(high_value_df) > 0 else high_value_df

if not sample_df.empty:
    sample_df['Status'] = sample_df['Exited'].map({1: 'Churned Customer', 0: 'Retained Customer'})
    fig_scatter = px.scatter(
        sample_df, x='EstimatedSalary', y='Balance', color='Status',
        labels={'EstimatedSalary': 'Estimated Salary (€)', 'Balance': 'Account Balance (€)'},
        color_discrete_map={'Churned Customer': '#EF4444', 'Retained Customer': '#10B981'},
        opacity=0.7
    )
    fig_scatter.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig_scatter, use_container_width=True)
else:
    st.info("No high-value customer records match your current filter selections.")

st.write("##### Financial Assets Summary: Churned vs. Retained Profiles")
if not filtered_df.empty:
    profile_summary = filtered_df.groupby('Exited')[['Age', 'Balance', 'EstimatedSalary', 'CreditScore']].mean()
    profile_summary.index = ['Retained Customers (Active Asset)', 'Churned Customers (Lost Capital Portfolio)']
    st.table(profile_summary.style.format({'Age': '{:.1f} yrs', 'Balance': '€{:.2f}', 'EstimatedSalary': '€{:.2f}', 'CreditScore': '{:.1f} pts'}))
st.markdown('</div>', unsafe_allow_html=True)

# ----------------------------------------------------
# 7. EXECUTIVE SUMMARY
# ----------------------------------------------------
st.markdown("---")
st.subheader("Executive Strategic Observations & Recommendations")
st.info("""
1. Critical Regional Exposures: Germany exhibits a high risk exposure index compared to France and Spain.
2. The Product Ecosystem Trap: Customers holding 3 or 4 products showcase near 100% churn tendencies. 
3. Mid-Life Capital Exodus: The 46–60 age group registers peak churn levels, posing major net revenue risk.
""")