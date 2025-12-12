"""
Page 1: Overview Dashboard
Event selection with NEW vs RETURNING analysis
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import get_data, compare_datasets, identify_event_type
from utils.metrics import compute_event_metrics, compute_speaker_metrics
from utils.helpers import (
    create_download_link, format_percentage, get_recommendation,
    create_event_badge, calculate_priority_score, get_priority_label
)

st.set_page_config(page_title="Overview Dashboard", page_icon="📊", layout="wide")

# Get data
dataframes = get_data()
if not dataframes:
    st.warning("⚠️ Please upload data from the home page first")
    st.stop()

df_master = dataframes['Master_Data']
df_new = dataframes['Master_Data_New']

# Compute comparison metadata
comparison = compare_datasets(df_master, df_new)
master_events = set(df_master['Event'].unique())
new_events = set(df_new['Event'].unique())

# ============================================================================
# SIDEBAR FILTERS
# ============================================================================

with st.sidebar:
    st.header("🔍 Filters")

    # Event Status Filter
    st.subheader("🎯 Event Status")
    show_new = st.checkbox("🆕 New Events", value=True, help="Events you've never attended")
    show_returning = st.checkbox("🔄 Returning Events", value=True, help="Events you attended before")

    st.divider()

    # Quality Filter
    st.subheader("⭐ Quality Level")
    quality_options = ['⭐⭐⭐⭐⭐ High', '⭐⭐⭐ Medium', '⭐ Low']
    selected_quality = st.multiselect(
        "Select quality levels:",
        quality_options,
        default=quality_options,
        help="Filter by event quality"
    )

    st.divider()

    # Topic Filter
    st.subheader("🎯 Topics")
    topic_options = ['Supply Chain', 'Logistics', 'Procurement', 'Leadership', 'Industry Specific', 'Other']
    selected_topics = st.multiselect(
        "Select topics:",
        topic_options,
        default=topic_options,
        help="Filter by event theme"
    )

    st.divider()

    # Size Filter
    st.subheader("👥 Event Size")
    size_options = ['🏟️ Large (40+)', '🏢 Medium (20-40)', '🏠 Small (<20)']
    selected_sizes = st.multiselect(
        "Select sizes:",
        size_options,
        default=size_options,
        help="Filter by number of speakers"
    )

    st.divider()

    # For Returning Events
    if show_returning:
        st.subheader("📈 Returning Events")
        show_improved = st.checkbox("Show only improved quality", value=False)
        show_declined = st.checkbox("Show only declined quality", value=False)

# ============================================================================
# COMPUTE METRICS
# ============================================================================

# Compute metrics for Master_Data_New (events considering)
event_metrics_new = compute_event_metrics(df_new, source='Master_Data_New')

# Compute metrics for Master_Data (past events)
event_metrics_master = compute_event_metrics(df_master, source='Master_Data')

# Add event type classification
event_metrics_new['Event_Type'] = event_metrics_new['Event'].apply(
    lambda x: identify_event_type(x, master_events, new_events)
)

# For returning events, calculate quality change
event_metrics_new['Quality_Change'] = None
event_metrics_new['Past_EQI'] = None

for idx, row in event_metrics_new.iterrows():
    if row['Event_Type'] == 'RETURNING':
        past_event = event_metrics_master[event_metrics_master['Event'] == row['Event']]
        if not past_event.empty:
            past_eqi = past_event.iloc[0]['EQI']
            event_metrics_new.at[idx, 'Past_EQI'] = past_eqi
            event_metrics_new.at[idx, 'Quality_Change'] = row['EQI'] - past_eqi

# Apply filters
filtered_metrics = event_metrics_new.copy()

# Event type filter
if not show_new:
    filtered_metrics = filtered_metrics[filtered_metrics['Event_Type'] != 'NEW']
if not show_returning:
    filtered_metrics = filtered_metrics[filtered_metrics['Event_Type'] != 'RETURNING']

# Quality filter
if selected_quality:
    filtered_metrics = filtered_metrics[filtered_metrics['Quality_Level'].isin(selected_quality)]

# Topic filter
if selected_topics:
    filtered_metrics = filtered_metrics[filtered_metrics['Topic'].isin(selected_topics)]

# Size filter
if selected_sizes:
    filtered_metrics = filtered_metrics[filtered_metrics['Event_Size'].isin(selected_sizes)]

# Improvement/Decline filter for returning events
if show_returning and show_improved:
    filtered_metrics = filtered_metrics[
        (filtered_metrics['Event_Type'] != 'RETURNING') |
        ((filtered_metrics['Event_Type'] == 'RETURNING') & (filtered_metrics['Quality_Change'] > 0))
    ]

if show_returning and show_declined:
    filtered_metrics = filtered_metrics[
        (filtered_metrics['Event_Type'] != 'RETURNING') |
        ((filtered_metrics['Event_Type'] == 'RETURNING') & (filtered_metrics['Quality_Change'] < 0))
    ]

# ============================================================================
# HEADER
# ============================================================================

st.title("📊 Event Selection Dashboard")
st.markdown("Smart recommendations based on past attendance & new opportunities")
st.divider()

# ============================================================================
# QUICK SUMMARY
# ============================================================================

st.markdown("### 📈 Quick Summary")

col1, col2, col3, col4 = st.columns(4)

with col1:
    new_count = len(event_metrics_new[event_metrics_new['Event_Type'] == 'NEW'])
    st.metric("🆕 New Events", new_count, help="Events you've never attended")

with col2:
    returning_count = len(event_metrics_new[event_metrics_new['Event_Type'] == 'RETURNING'])
    st.metric("🔄 Returning Events", returning_count, help="Events you attended before")

with col3:
    high_quality_count = len(filtered_metrics[filtered_metrics['Quality_Level'] == '⭐⭐⭐⭐⭐ High'])
    st.metric("⭐ High Quality", high_quality_count, help="Events with 60%+ quality score")

with col4:
    total_speakers = filtered_metrics['Unique_Speakers'].sum()
    st.metric("👥 Total Speakers", f"{total_speakers:,}", help="Networking opportunities")

st.divider()

# ============================================================================
# VISUALIZATIONS (2x2 Grid)
# ============================================================================

st.markdown("### 📊 Event Analysis")

col1, col2 = st.columns(2)

with col1:
    # Event Topics
    st.markdown("#### 🎯 Event Topics")
    topic_counts = filtered_metrics['Topic'].value_counts().reset_index()
    topic_counts.columns = ['Topic', 'Count']

    fig_topics = px.pie(
        topic_counts,
        names='Topic',
        values='Count',
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig_topics.update_traces(textposition='inside', textinfo='percent+label')
    fig_topics.update_layout(height=350, showlegend=True)
    st.plotly_chart(fig_topics, width='stretch')

with col2:
    # Event Quality with NEW vs RETURNING breakdown
    st.markdown("#### 👔 Event Quality")

    quality_data = filtered_metrics.groupby(['Quality_Level', 'Event_Type']).size().reset_index(name='Count')

    fig_quality = px.bar(
        quality_data,
        x='Quality_Level',
        y='Count',
        color='Event_Type',
        barmode='stack',
        color_discrete_map={'NEW': '#2ca02c', 'RETURNING': '#1f77b4'},
        category_orders={'Quality_Level': ['⭐⭐⭐⭐⭐ High', '⭐⭐⭐ Medium', '⭐ Low']}
    )
    fig_quality.update_layout(
        height=350,
        xaxis_title="",
        yaxis_title="Number of Events",
        legend_title="Event Type"
    )
    st.plotly_chart(fig_quality, width='stretch')

col3, col4 = st.columns(2)

with col3:
    # Event Sizes
    st.markdown("#### 👥 Event Sizes")

    size_counts = filtered_metrics['Event_Size'].value_counts().reindex(
        ['🏟️ Large (40+)', '🏢 Medium (20-40)', '🏠 Small (<20)'],
        fill_value=0
    ).reset_index()
    size_counts.columns = ['Size', 'Count']

    fig_size = go.Figure(data=[
        go.Bar(
            x=size_counts['Size'],
            y=size_counts['Count'],
            text=size_counts['Count'],
            textposition='auto',
            marker=dict(color=['#1f77b4', '#ff7f0e', '#2ca02c'])
        )
    ])
    fig_size.update_layout(
        height=350,
        xaxis_title="",
        yaxis_title="Number of Events",
        showlegend=False
    )
    st.plotly_chart(fig_size, width='stretch')

with col4:
    # Top Speakers Preview
    st.markdown("#### 🎤 Top Speakers (Preview)")

    speaker_metrics = compute_speaker_metrics(df_new, df_master, df_new)
    top_speakers = speaker_metrics.nlargest(5, 'Event_Count')

    for idx, speaker in top_speakers.iterrows():
        status_badge = "🔄" if speaker['Relationship_Status'] == 'KNOWN' else "🆕"
        st.markdown(f"{idx+1}. **{speaker['Speaker_Name']}** {status_badge}")
        st.caption(f"   {speaker['Event_Count']} events • {speaker['Designation'][:50]}")

    st.caption("🔄 = Met before  |  🆕 = New contact")

st.divider()

# ============================================================================
# TOP 5 RECOMMENDED EVENTS
# ============================================================================

st.markdown("### 🏆 Top 5 Recommended Events")

# Sort by EQI
top_5_events = filtered_metrics.nlargest(5, 'EQI')

for idx, row in top_5_events.iterrows():
    with st.container():
        # Event header with type badge
        event_badge = create_event_badge(row['Event_Type'])
        quality_stars = "⭐" * (5 if row['Quality_Level'] == '⭐⭐⭐⭐⭐ High' else 3 if row['Quality_Level'] == '⭐⭐⭐ Medium' else 1)

        st.markdown(f"#### {quality_stars} {row['Event']} {event_badge}")

        # Metrics row
        col_a, col_b, col_c, col_d = st.columns(4)

        with col_a:
            st.metric("👥 Speakers", row['Unique_Speakers'])

        with col_b:
            st.metric("👔 C-Level", f"{row['C_Level_Pct']:.0f}%")

        with col_c:
            st.metric("🎯 SC Focus", f"{row['SC_Focus_Pct']:.0f}%")

        with col_d:
            st.metric("⭐ EQI", f"{row['EQI']:.0f}")

        # Quality change for returning events
        if row['Event_Type'] == 'RETURNING' and pd.notna(row['Quality_Change']):
            change = row['Quality_Change']
            change_text = f"+{change:.0f}%" if change > 0 else f"{change:.0f}%"
            change_icon = "📈" if change > 0 else "📉" if change < 0 else "➡️"
            st.info(f"{change_icon} Quality changed: {row['Past_EQI']:.0f}% → {row['EQI']:.0f}% ({change_text})")

        # Why attend
        reasons = []
        if row['C_Level_Pct'] >= 50:
            reasons.append("✓ High executive presence")
        if row['SC_Focus_Pct'] >= 60:
            reasons.append("✓ Strong supply chain focus")
        if row['Unique_Speakers'] >= 40:
            reasons.append("✓ Large networking opportunity")
        if row['Event_Type'] == 'NEW':
            reasons.append("✓ Fresh networking opportunity")
        if row['Event_Type'] == 'RETURNING' and pd.notna(row['Quality_Change']) and row['Quality_Change'] > 10:
            reasons.append("✓ Significantly improved quality")

        if reasons:
            st.markdown("**Why Attend:** " + " | ".join(reasons))

        # Recommendation
        recommendation, reason = get_recommendation(
            row['Quality_Level'],
            row['Event_Type'],
            row['Quality_Change'] if pd.notna(row['Quality_Change']) else None
        )

        if '✅' in recommendation:
            st.success(f"**{recommendation}** - {reason}")
        elif '⚠️' in recommendation:
            st.warning(f"**{recommendation}** - {reason}")
        else:
            st.info(f"**{recommendation}** - {reason}")

        st.divider()

# ============================================================================
# ALL EVENTS TABLE
# ============================================================================

st.markdown("### 📋 All Events (Filtered)")

# Prepare display dataframe
display_df = filtered_metrics[[
    'Event', 'Event_Type', 'Topic', 'Event_Size', 'Unique_Speakers',
    'C_Level_Pct', 'SC_Focus_Pct', 'EQI', 'Quality_Level'
]].copy()

display_df['Event_Type'] = display_df['Event_Type'].apply(create_event_badge)

display_df = display_df.rename(columns={
    'Event_Type': 'Type',
    'Unique_Speakers': 'Speakers',
    'C_Level_Pct': 'C-Level %',
    'SC_Focus_Pct': 'SC Focus %',
    'Quality_Level': 'Quality'
})

display_df = display_df.sort_values('EQI', ascending=False)

st.dataframe(
    display_df,
    width='stretch',
    height=400,
    column_config={
        "C-Level %": st.column_config.ProgressColumn(
            "C-Level %",
            format="%.0f%%",
            min_value=0,
            max_value=100,
        ),
        "SC Focus %": st.column_config.ProgressColumn(
            "SC Focus %",
            format="%.0f%%",
            min_value=0,
            max_value=100,
        ),
        "EQI": st.column_config.ProgressColumn(
            "EQI",
            format="%.0f",
            min_value=0,
            max_value=100,
        ),
    }
)

st.divider()

# ============================================================================
# DOWNLOAD OPTIONS
# ============================================================================

st.markdown("### 📥 Download Options")

col1, col2, col3 = st.columns(3)

with col1:
    csv_all, filename_all = create_download_link(display_df, 'all_events')
    st.download_button(
        label="📥 Download All Events",
        data=csv_all,
        file_name=filename_all,
        mime="text/csv",
        width='stretch'
    )

with col2:
    top_5_df = display_df.head(5)
    csv_top5, filename_top5 = create_download_link(top_5_df, 'top5_events')
    st.download_button(
        label="⭐ Download Top 5",
        data=csv_top5,
        file_name=filename_top5,
        mime="text/csv",
        width='stretch'
    )

with col3:
    new_events_df = display_df[display_df['Type'] == '🆕 NEW']
    csv_new, filename_new = create_download_link(new_events_df, 'new_events')
    st.download_button(
        label="🆕 Download New Events",
        data=csv_new,
        file_name=filename_new,
        mime="text/csv",
        width='stretch'
    )

st.divider()

# ============================================================================
# KEY INSIGHTS
# ============================================================================

st.markdown("### 💡 Key Insights")

col1, col2, col3 = st.columns(3)

with col1:
    if len(filtered_metrics) > 0:
        top_topic = filtered_metrics['Topic'].value_counts().index[0]
        topic_count = filtered_metrics['Topic'].value_counts().iloc[0]
        st.info(f"""
        **🎯 Most Common Topic**

        **{top_topic}** ({topic_count} events)

        This is the dominant theme in your event selection.
        """)

with col2:
    if len(filtered_metrics) > 0:
        high_quality_pct = (len(filtered_metrics[filtered_metrics['Quality_Level'] == '⭐⭐⭐⭐⭐ High']) / len(filtered_metrics)) * 100
        st.success(f"""
        **👔 Quality Distribution**

        **{high_quality_pct:.0f}%** are high quality

        {len(filtered_metrics[filtered_metrics['Quality_Level'] == '⭐⭐⭐⭐⭐ High'])} events have strong executive presence.
        """)

with col3:
    returning_improved = filtered_metrics[
        (filtered_metrics['Event_Type'] == 'RETURNING') & 
        (filtered_metrics['Quality_Change'] > 10)
    ]
    if len(returning_improved) > 0:
        st.warning(f"""
        **📈 Quality Improvements**

        **{len(returning_improved)} events** improved

        Returning events showing +10% quality increase!
        """)
    else:
        avg_size = filtered_metrics['Unique_Speakers'].mean()
        st.warning(f"""
        **👥 Average Event Size**

        **{avg_size:.0f} speakers** per event

        Good networking opportunities available.
        """)
