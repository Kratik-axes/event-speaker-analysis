"""
Event & Speaker Analysis Dashboard
Main application entry point with data upload
"""

import streamlit as st
import sys
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.data_loader import load_csv_file, save_to_session, get_data, compare_datasets
from utils.helpers import create_download_link

# Page configuration
st.set_page_config(
    page_title="Event Analysis Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .upload-box {
        border: 2px dashed #1f77b4;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background-color: #f0f8ff;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<div class="main-header">📊 Event & Speaker Analysis Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Smart event selection and networking intelligence</div>', unsafe_allow_html=True)

# Introduction
with st.expander("ℹ️ How to Use This Dashboard", expanded=False):
    st.markdown("""
    ### 📝 Quick Start Guide

    **Step 1: Upload Your Data**
    - **Master_Data.csv** → Events your company attended in the past
    - **Master_Data_New.csv** → Events you're considering for this year

    **Step 2: Explore Insights**
    - **📊 Overview** → Which events should we attend?
    - **🎯 Event Quality** → How are events trending?
    - **👥 Speaker Intelligence** → Who should we network with?

    **Step 3: Take Action**
    - Download event recommendations
    - Export contact lists for networking
    - Generate reports for management

    ---

    ### 📋 Required CSV Format
    Your CSV files must have these 4 columns:
    - `Speaker Name` - Full name of the speaker
    - `Designation` - Job title
    - `Company Name` - Company/organization
    - `Event` - Event name
    """)

st.divider()

# Check if data already loaded
existing_data = get_data()

if existing_data:
    st.success("✅ Data already loaded! You can navigate to other pages.")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Master_Data (Past Events)",
            f"{len(existing_data['Master_Data']):,} entries"
        )

    with col2:
        st.metric(
            "Master_Data_New (Future Events)",
            f"{len(existing_data['Master_Data_New']):,} entries"
        )

    with col3:
        comparison = compare_datasets(
            existing_data['Master_Data'],
            existing_data['Master_Data_New']
        )
        st.metric(
            "New Events",
            comparison['total_new']
        )

    if st.button("🔄 Upload Different Files", type="secondary"):
        st.session_state['data_loaded'] = False
        st.rerun()

else:
    # File upload section
    st.markdown("### 📤 Upload Your Data Files")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📁 Master_Data (Past Events)")
        master_file = st.file_uploader(
            "Upload Master_Data.csv",
            type=['csv'],
            key='master',
            help="Events your company attended in the past"
        )

        if master_file:
            st.info(f"📄 {master_file.name} ({master_file.size:,} bytes)")

    with col2:
        st.markdown("#### 📁 Master_Data_New (Future Events)")
        new_file = st.file_uploader(
            "Upload Master_Data_New.csv",
            type=['csv'],
            key='new',
            help="Events you're considering attending this year"
        )

        if new_file:
            st.info(f"📄 {new_file.name} ({new_file.size:,} bytes)")

    st.divider()

    # Process files
    if master_file and new_file:
        if st.button("🚀 Load Data & Start Analysis", type="primary", width='stretch'):
            with st.spinner("Loading and processing data..."):
                # Load Master_Data
                df_master = load_csv_file(master_file)

                if df_master is None:
                    st.error("❌ Failed to load Master_Data.csv")
                    st.stop()

                # Load Master_Data_New
                df_new = load_csv_file(new_file)

                if df_new is None:
                    st.error("❌ Failed to load Master_Data_New.csv")
                    st.stop()

                # Save to session
                dataframes = {
                    'Master_Data': df_master,
                    'Master_Data_New': df_new
                }
                save_to_session(dataframes)

                # Show success
                st.success("✅ Data loaded successfully!")

                # Show summary
                st.markdown("### 📊 Data Summary")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Master_Data",
                        f"{len(df_master):,} entries",
                        f"{df_master['Event'].nunique()} events"
                    )

                with col2:
                    st.metric(
                        "Master_Data_New",
                        f"{len(df_new):,} entries",
                        f"{df_new['Event'].nunique()} events"
                    )

                with col3:
                    comparison = compare_datasets(df_master, df_new)
                    st.metric(
                        "New Events",
                        comparison['total_new'],
                        f"{comparison['total_returning']} returning"
                    )

                st.info("👉 Navigate to **📊 Overview** in the sidebar to start your analysis!")

                # Auto-redirect after 2 seconds
                st.balloons()

    else:
        st.info("👆 Please upload both CSV files to begin")

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <p>📊 Event & Speaker Analysis Dashboard | Built with Streamlit</p>
    <p>💡 Need help? Check the guide above or contact support</p>
</div>
""", unsafe_allow_html=True)
