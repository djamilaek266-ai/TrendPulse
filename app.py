import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from streamlit_option_menu import option_menu

# 1. Page Configuration
st.set_page_config(
    page_title="TrendPulse - Time Series Visualizer",
    page_icon="📈",
    layout="wide"
)

# --- Custom CSS to Enhance UI and Remove Plain Layout ---
st.markdown(
    """
    <style>
    /* Styling for Metric Cards */
    [data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: bold;
        color: #1f77b4;
    }
    [data-testid="stMetric"] {
        background-color: #f8f9fa;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #e0e0e0;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    /* Smooth Hover Animation for Metric Cards */
    [data-testid="stMetric"]:hover {
        transform: translateY(-5px);
        box-shadow: 4px 8px 15px rgba(0,0,0,0.1);
        border-color: #1f77b4;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# 2. Data Loading and Cleaning Function
@st.cache_data
def load_and_clean_data():
    df = pd.read_csv("sample_data.csv.csv", parse_dates=["date"], index_col="date")
    lower_bound = df['value'].quantile(0.025)
    upper_bound = df['value'].quantile(0.975)
    df_cleaned = df[(df['value'] >= lower_bound) & (df['value'] <= upper_bound)]
    return df_cleaned

# Load dataset
try:
    df = load_and_clean_data()
except FileNotFoundError:
    st.error("❌ Error: 'sample_data.csv' not found. Please check your directory structure.")
    st.stop()

# 3. Header Section (Prominent Logo Display)
if os.path.exists("logo.png"):
    st.image("logo.png", use_container_width=True)
else:
    st.title("TrendPulse")
    st.caption("An interactive web application visualizing freeCodeCamp forum page views (2016-2019)")

# 4. Animated Navigation Bar
selected_menu = option_menu(
    menu_title=None, 
    options=["Dashboard Overview", "Statistical Visualizations"], 
    icons=["speedometer2", "graph-up-arrow"], 
    menu_icon="cast", 
    default_index=0, 
    orientation="horizontal",
    styles={
        "container": {"padding": "0!important", "background-color": "#f8f9fa"},
        "icon": {"color": "#1f77b4", "font-size": "18px"}, 
        "nav-link": {"font-size": "16px", "text-align": "center", "margin":"0px", "--hover-color": "#eee"},
        "nav-link-selected": {"background-color": "#1f77b4", "color": "white"},
    }
)

st.markdown("<br>", unsafe_allow_html=True)

# --- Conditional Rendering Based on Navigation Choice ---
if selected_menu == "Dashboard Overview":
    
    # 5. Key Metrics Section
    st.subheader("📊 Key Performance Metrics")
    m1, m2, m3 = st.columns(3)

    total_days = len(df)
    avg_views = int(df['value'].mean())
    peak_day = df['value'].idxmax().strftime('%Y-%m-%d')
    peak_val = int(df['value'].max())

    with m1:
        st.metric(label="Total Days Tracked", value=f"{total_days} Days")
    with m2:
        st.metric(label="Average Daily Views", value=f"{avg_views:,}")
    with m3:
        st.metric(label="Peak Traffic Value", value=f"{peak_val:,}", delta=f"On {peak_day}")

    st.markdown("---")

    # 6. Data Table Section
    st.subheader("📋 Cleaned Data Preview")
    rows_to_show = st.slider("Select number of rows to display:", min_value=5, max_value=100, value=10)
    st.dataframe(df.head(rows_to_show), use_container_width=True)

elif selected_menu == "Statistical Visualizations":
    
    # 7. Data Visualization Section
    st.subheader("📈 Statistical Analysis & Visualizations")

    tab1, tab2, tab3 = st.tabs(["Line Plot (Trend)", "Bar Plot (Monthly Average)", "Box Plot (Distribution)"])

    # --- Tab 1: Line Plot ---
    with tab1:
        st.markdown("#### Daily freeCodeCamp Forum Page Views 5/2016-12/2019")
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(df.index, df['value'], color='red', linewidth=1)
        ax.set_title("Daily freeCodeCamp Forum Page Views 5/2016-12/2019")
        ax.set_xlabel("Date")
        ax.set_ylabel("Page Views")
        plt.grid(True, alpha=0.3)
        st.pyplot(fig)
        plt.close()

    # --- Tab 2: Bar Plot ---
    with tab2:
        st.markdown("#### Average Daily Page Views per Month")
        df_bar = df.copy()
        df_bar['year'] = df_bar.index.year
        df_bar['month'] = df_bar.index.strftime('%B')
        
        months_order = ['January', 'February', 'March', 'April', 'May', 'June', 
                        'July', 'August', 'September', 'October', 'November', 'December']
        df_bar['month'] = pd.Categorical(df_bar['month'], categories=months_order, ordered=True)
        df_pivot = df_bar.groupby(['year', 'month'], observed=False)['value'].mean().unstack()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        df_pivot.plot(kind='bar', ax=ax)
        ax.set_xlabel("Years")
        ax.set_ylabel("Average Views")
        ax.set_title("Months Overview per Year")
        ax.legend(title="Months", bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

    # --- Tab 3: Box Plot ---
    with tab3:
        st.markdown("#### Trend and Seasonality Analysis")
        df_box = df.copy()
        df_box['year'] = df_box.index.year
        df_box['month'] = df_box.index.strftime('%b')
        months_short_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        df_box['month'] = pd.Categorical(df_box['month'], categories=months_short_order, ordered=True)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        sns.boxplot(x='year', y='value', data=df_box, ax=ax1)
        ax1.set_title("Year-wise Box Plot (Trend)")
        ax1.set_xlabel("Year")
        ax1.set_ylabel("Page Views")
        
        sns.boxplot(x='month', y='value', data=df_box, ax=ax2)
        ax2.set_title("Month-wise Box Plot (Seasonality)")
        ax2.set_xlabel("Month")
        ax2.set_ylabel("Page Views")
        
        plt.tight_layout()
        st.pyplot(fig)
        plt.close()

# 8. Footer / Call to Action Section
st.markdown("---")
st.markdown(
    """
    <div style="background-color:#f0f2f6; padding:25px; border-radius:12px; text-align:center; border: 1px dashed #1f77b4;">
        <h4 style="color:#1f77b4; margin-bottom:10px; font-family:sans-serif; font-weight:bold;">Need Custom Engineering or Data Solutions?</h4>
        <p style="color:#262730; font-size:15px; font-family:sans-serif; max-width:800px; margin:0 auto 15px auto;">
            We develop specialized interactive dashboards, simulation tools, and data analysis software tailored for industrial, educational, and chemical process engineering applications.
        </p>
        <p style="font-weight:bold; color:#1f77b4; margin-top:15px; font-family:sans-serif; font-size:16px;">
            📩 Contact us for full features or custom development: <br><br>
            <a href="mailto:djamilaek266@gmail.com" style="color:#ffffff; background-color:#1f77b4; padding:10px 20px; border-radius:8px; text-decoration:none; font-weight:bold; box-shadow: 2px 4px 8px rgba(0,0,0,0.15);">
                djamilaek266@gmail.com
            </a>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)