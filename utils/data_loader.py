"""
Data Loader Utility
Handles CSV loading, validation, and session state management
"""

import streamlit as st
import pandas as pd
import io

def load_csv_file(uploaded_file):
    """Load and validate CSV file with error handling"""
    try:
        # Try different encodings
        try:
            df = pd.read_csv(uploaded_file, encoding='utf-8')
        except:
            uploaded_file.seek(0)
            df = pd.read_csv(uploaded_file, encoding='latin-1')

        # Strip whitespace from column names
        df.columns = df.columns.str.strip()

        # Validate required columns
        required_cols = ['Speaker Name', 'Designation', 'Company Name', 'Event']
        missing_cols = [col for col in required_cols if col not in df.columns]

        if missing_cols:
            st.error(f"Missing required columns: {', '.join(missing_cols)}")
            st.info(f"Found columns: {', '.join(df.columns.tolist())}")
            return None

        # Clean data
        df['Speaker Name'] = df['Speaker Name'].astype(str).str.strip()
        df['Designation'] = df['Designation'].astype(str).str.strip()
        df['Company Name'] = df['Company Name'].astype(str).str.strip()
        df['Event'] = df['Event'].astype(str).str.strip()

        # Remove empty rows
        df = df[df['Speaker Name'].notna() & (df['Speaker Name'] != '') & (df['Speaker Name'] != 'nan')]

        return df

    except Exception as e:
        st.error(f"Error loading file: {str(e)}")
        return None

def save_to_session(dataframes):
    """Save dataframes to session state"""
    st.session_state['dataframes'] = dataframes
    st.session_state['data_loaded'] = True

def get_data():
    """Retrieve data from session state"""
    if 'dataframes' not in st.session_state or not st.session_state.get('data_loaded', False):
        return None
    return st.session_state['dataframes']

def identify_event_type(event_name, master_data_events, new_data_events):
    """
    Identify if event is NEW, RETURNING, or both

    Returns:
        'NEW' - Only in Master_Data_New
        'RETURNING' - In both datasets
        'PAST_ONLY' - Only in Master_Data
    """
    in_master = event_name in master_data_events
    in_new = event_name in new_data_events

    if in_master and in_new:
        return 'RETURNING'
    elif in_new and not in_master:
        return 'NEW'
    elif in_master and not in_new:
        return 'PAST_ONLY'
    else:
        return 'UNKNOWN'

def compare_datasets(df_master, df_new):
    """
    Compare Master_Data vs Master_Data_New
    Returns metadata about NEW vs RETURNING events
    """
    master_events = set(df_master['Event'].unique())
    new_events = set(df_new['Event'].unique())

    comparison = {
        'new_events': new_events - master_events,
        'returning_events': master_events & new_events,
        'past_only_events': master_events - new_events,
        'total_new': len(new_events - master_events),
        'total_returning': len(master_events & new_events),
        'total_past_only': len(master_events - new_events)
    }

    return comparison
