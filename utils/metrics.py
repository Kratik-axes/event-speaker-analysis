"""
Metrics Calculation Utility
Computes event quality, C-Level %, SC Focus %, EQI, etc.
"""

import pandas as pd
import re

def is_c_level(designation):
    """Determine if designation is C-Level"""
    if pd.isna(designation) or designation == '' or designation == 'nan':
        return False

    designation_lower = str(designation).lower()

    # C-Level indicators
    c_level_keywords = [
        'ceo', 'cfo', 'cto', 'coo', 'cmo', 'cpo', 'cio', 'chief',
        'president', 'vice president', 'vp ', ' vp', 'v.p',
        'chairman', 'founder', 'co-founder', 'co - founder',
        'managing director', 'md ', ' md', 'm.d',
        'executive director', 'ed '
    ]

    return any(keyword in designation_lower for keyword in c_level_keywords)

def is_sc_focused(company_name):
    """Determine if company is Supply Chain focused"""
    if pd.isna(company_name) or company_name == '' or company_name == 'nan':
        return False

    company_lower = str(company_name).lower()

    sc_keywords = [
        'supply chain', 'scm', 'logistics', 'logistic',
        'freight', 'cargo', 'warehouse', 'warehousing',
        'transport', 'distribution', '3pl', 'procurement',
        'sourcing', 'vendor'
    ]

    return any(keyword in company_lower for keyword in sc_keywords)

def categorize_event_topic(event_name):
    """Categorize event by topic"""
    event_lower = str(event_name).lower()

    if any(word in event_lower for word in ['supply chain', 'scm', 'sc ']):
        return 'Supply Chain'
    elif any(word in event_lower for word in ['logistics', 'logistic']):
        return 'Logistics'
    elif any(word in event_lower for word in ['procurement', 'sourcing', 'purchase', 'buying']):
        return 'Procurement'
    elif any(word in event_lower for word in ['leadership', 'summit', 'conclave', 'conference']):
        return 'Leadership'
    elif any(word in event_lower for word in ['auto', 'pharma', 'manufacturing', 'retail', 'fmcg', 'industry']):
        return 'Industry Specific'
    else:
        return 'Other'

def categorize_event_size(speaker_count):
    """Categorize event by number of speakers"""
    if speaker_count >= 40:
        return '🏟️ Large (40+)'
    elif speaker_count >= 20:
        return '🏢 Medium (20-40)'
    else:
        return '🏠 Small (<20)'

def categorize_seniority(designation):
    """Categorize speaker by seniority level"""
    if is_c_level(designation):
        return '👔 C-Level'

    designation_lower = str(designation).lower()

    senior_keywords = [
        'director', 'head', 'lead', 'senior', 'sr.', 'sr ',
        'general manager', 'gm ', 'associate vp', 'avp'
    ]

    if any(keyword in designation_lower for keyword in senior_keywords):
        return '👤 Senior'
    else:
        return '📊 Manager'

def categorize_company_type(company_name):
    """Categorize company by industry type"""
    company_lower = str(company_name).lower()

    if any(word in company_lower for word in ['ltd', 'limited', 'industries', 'manufacturing', 'motors', 'steel', 'pharma', 'chemicals']):
        return 'Manufacturing'
    elif any(word in company_lower for word in ['logistics', 'transport', 'cargo', 'freight', 'supply', '3pl', 'warehouse']):
        return 'Service Providers'
    elif any(word in company_lower for word in ['tech', 'software', 'digital', 'it ', 'systems', 'solutions']):
        return 'Tech/Software'
    elif any(word in company_lower for word in ['government', 'ministry', 'university', 'institute', 'iit', 'college']):
        return 'Government/Academia'
    else:
        return 'Other'

def compute_event_metrics(df, source=None):
    """
    Compute all metrics for each event

    Args:
        df: DataFrame with Speaker Name, Designation, Company Name, Event
        source: 'Master_Data', 'Master_Data_New', or None for combined

    Returns:
        DataFrame with event-level metrics
    """
    # Group by event
    event_groups = df.groupby('Event')

    metrics_list = []

    for event_name, group in event_groups:
        # Basic counts
        unique_speakers = group['Speaker Name'].nunique()
        total_rows = len(group)

        # C-Level percentage
        c_level_count = group['Designation'].apply(is_c_level).sum()
        c_level_pct = (c_level_count / total_rows * 100) if total_rows > 0 else 0

        # SC Focus percentage
        unique_companies = group['Company Name'].nunique()
        sc_companies = group['Company Name'].apply(is_sc_focused).sum()
        sc_focus_pct = (sc_companies / unique_companies * 100) if unique_companies > 0 else 0

        # Calculate EQI (Event Quality Index)
        # Formula: (C_Level_Pct * 0.6) + (SC_Focus_Pct * 0.3) + (Size_Score * 0.1)
        size_score = min(unique_speakers / 50 * 100, 100)  # Cap at 100
        eqi = (c_level_pct * 0.6) + (sc_focus_pct * 0.3) + (size_score * 0.1)

        # Quality level
        if eqi >= 60 and c_level_pct >= 50:
            quality_level = '⭐⭐⭐⭐⭐ High'
        elif eqi >= 40 or c_level_pct >= 30:
            quality_level = '⭐⭐⭐ Medium'
        else:
            quality_level = '⭐ Low'

        # Topic categorization
        topic = categorize_event_topic(event_name)

        # Size categorization
        size_category = categorize_event_size(unique_speakers)

        metrics_list.append({
            'Event': event_name,
            'Unique_Speakers': unique_speakers,
            'Total_Entries': total_rows,
            'C_Level_Count': c_level_count,
            'C_Level_Pct': round(c_level_pct, 2),
            'SC_Focus_Pct': round(sc_focus_pct, 2),
            'EQI': round(eqi, 2),
            'Quality_Level': quality_level,
            'Topic': topic,
            'Event_Size': size_category,
            'Source': source if source else 'Combined'
        })

    return pd.DataFrame(metrics_list)

def compute_speaker_metrics(df, df_master=None, df_new=None):
    """
    Compute speaker-level metrics

    Args:
        df: Current DataFrame
        df_master: Master_Data for comparison (optional)
        df_new: Master_Data_New for comparison (optional)

    Returns:
        DataFrame with speaker-level metrics
    """
    speaker_groups = df.groupby('Speaker Name')

    speaker_list = []

    for speaker_name, group in speaker_groups:
        # Get most recent info (last occurrence)
        latest_entry = group.iloc[-1]

        # Event appearances
        events = group['Event'].unique().tolist()
        event_count = len(events)

        # Seniority
        seniority = categorize_seniority(latest_entry['Designation'])

        # Company type
        company_type = categorize_company_type(latest_entry['Company Name'])

        # Determine if KNOWN or NEW
        relationship_status = 'NEW'
        if df_master is not None and speaker_name in df_master['Speaker Name'].values:
            relationship_status = 'KNOWN'

        speaker_list.append({
            'Speaker_Name': speaker_name,
            'Designation': latest_entry['Designation'],
            'Company': latest_entry['Company Name'],
            'Event_Count': event_count,
            'Events': ', '.join(events[:3]) + ('...' if event_count > 3 else ''),
            'All_Events': events,
            'Seniority': seniority,
            'Company_Type': company_type,
            'Relationship_Status': relationship_status
        })

    return pd.DataFrame(speaker_list).sort_values('Event_Count', ascending=False)
