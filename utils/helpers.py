"""
Helper Functions
General utilities for formatting, exports, and UI components
"""

import pandas as pd
import streamlit as st
from datetime import datetime
import io

def create_download_link(df, filename_prefix):
    """Create CSV download data"""
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_data = csv_buffer.getvalue()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{filename_prefix}_{timestamp}.csv"

    return csv_data, filename

def format_percentage(value):
    """Format percentage with color coding"""
    if value >= 70:
        return f"🟢 {value:.1f}%"
    elif value >= 40:
        return f"🟡 {value:.1f}%"
    else:
        return f"🔴 {value:.1f}%"

def format_change(old_value, new_value):
    """Format change with arrows and colors"""
    if pd.isna(old_value) or pd.isna(new_value):
        return "N/A"

    change = new_value - old_value
    change_pct = (change / old_value * 100) if old_value != 0 else 0

    if change > 0:
        return f"📈 +{change_pct:.1f}%"
    elif change < 0:
        return f"📉 {change_pct:.1f}%"
    else:
        return f"➡️ {change_pct:.1f}%"

def get_recommendation(quality_level, event_type, quality_change=None):
    """Get recommendation based on quality and type"""
    if event_type == 'NEW':
        if quality_level == '⭐⭐⭐⭐⭐ High':
            return '✅ HIGHLY RECOMMENDED', 'Fresh opportunity with high quality'
        elif quality_level == '⭐⭐⭐ Medium':
            return '⚠️ CONSIDER', 'Good potential but moderate quality'
        else:
            return '❌ SKIP', 'Low quality - not worth investment'

    elif event_type == 'RETURNING':
        if quality_change and quality_change > 10:
            return '✅ MUST RETURN', f'Quality improved significantly (+{quality_change:.0f}%)'
        elif quality_change and quality_change < -10:
            return '❌ SKIP', f'Quality declined significantly ({quality_change:.0f}%)'
        elif quality_level == '⭐⭐⭐⭐⭐ High':
            return '✅ RETURN', 'Maintains high quality'
        else:
            return '⚠️ RECONSIDER', 'Quality not improving'

    return '➡️ NEUTRAL', 'Standard event'

def create_event_badge(event_type):
    """Create visual badge for event type"""
    if event_type == 'NEW':
        return '🆕 NEW'
    elif event_type == 'RETURNING':
        return '🔄 RETURN'
    else:
        return '📅 PAST'

def create_relationship_badge(status):
    """Create visual badge for relationship status"""
    if status == 'KNOWN':
        return '🔄 KNOWN'
    elif status == 'NEW':
        return '🆕 NEW'
    elif status == 'JOB_CHANGED':
        return '🚀 MOVED'
    else:
        return '❓ UNKNOWN'

def calculate_priority_score(speaker_data):
    """
    Calculate priority score for speakers
    Higher score = higher priority for networking
    """
    score = 0

    # Event frequency (0-40 points)
    event_count = speaker_data.get('Event_Count', 0)
    score += min(event_count * 10, 40)

    # Seniority (0-40 points)
    seniority = speaker_data.get('Seniority', '')
    if '👔 C-Level' in seniority:
        score += 40
    elif '👤 Senior' in seniority:
        score += 25
    else:
        score += 10

    # Relationship status (0-20 points)
    status = speaker_data.get('Relationship_Status', '')
    if status == 'KNOWN':
        score += 20  # Warm relationship
    elif status == 'JOB_CHANGED':
        score += 15  # Hot lead
    else:
        score += 10  # Cold lead

    return min(score, 100)

def get_priority_label(score):
    """Convert priority score to label"""
    if score >= 75:
        return '⭐⭐⭐ HIGH'
    elif score >= 50:
        return '⭐⭐ MEDIUM'
    else:
        return '⭐ LOW'

def style_dataframe(df):
    """Apply styling to dataframes for better UX"""
    # This function can be extended with pandas styling
    return df

def create_metric_card(title, value, delta=None, help_text=None):
    """Create a styled metric card"""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(
            label=title,
            value=value,
            delta=delta,
            help=help_text
        )
