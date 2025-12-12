"""
Page 2: Event Quality & Trends Analysis
YoY comparison, quality improvements, lifecycle analysis
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import get_data, compare_datasets
from utils.metrics import compute_event_metrics
from utils.helpers import create_download_link, format_change

st.set_page_config(page_title="Event Quality & Trends", page_icon="🎯", layout="wide")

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

    # Comparison Mode
    st.subheader("📅 Comparison Mode")
    comparison_mode = st.radio(
        "Select mode:",
        ["Returning Events Only", "All Events (New + Returning)"],
        help="Choose what to analyze"
    )

    st.divider()

    # Trend Filter
    st.subheader("📈 Show Events With")
    show_improved = st.checkbox("Improved quality (10%+)", value=True)
    show_stable = st.checkbox("Stable quality (±10%)", value=True)
    show_declined = st.checkbox("Declined quality (-10%+)", value=True)

    st.divider()

    # Metric to Analyze
    st.subheader("🎯 Metric to Analyze")
    metric_choice = st.radio(
        "Choose metric:",
        ["Overall Quality (EQI)", "C-Level Presence %", "SC Focus %"],
        help="Which metric to track over time"
    )

# ============================================================================
# COMPUTE METRICS
# ============================================================================

# Metrics for both datasets
event_metrics_master = compute_event_metrics(df_master, source='Master_Data')
event_metrics_new = compute_event_metrics(df_new, source='Master_Data_New')

# Find returning events
returning_events = list(master_events & new_events)

# Create comparison dataframe for returning events
comparison_data = []

for event in returning_events:
    past_data = event_metrics_master[event_metrics_master['Event'] == event]
    current_data = event_metrics_new[event_metrics_new['Event'] == event]

    if not past_data.empty and not current_data.empty:
        past_row = past_data.iloc[0]
        current_row = current_data.iloc[0]

        eqi_change = current_row['EQI'] - past_row['EQI']
        c_level_change = current_row['C_Level_Pct'] - past_row['C_Level_Pct']
        sc_focus_change = current_row['SC_Focus_Pct'] - past_row['SC_Focus_Pct']

        # Categorize trend
        if eqi_change >= 10:
            trend = '📈 IMPROVING'
        elif eqi_change <= -10:
            trend = '📉 DECLINING'
        else:
            trend = '➡️ STABLE'

        comparison_data.append({
            'Event': event,
            'Past_EQI': past_row['EQI'],
            'Current_EQI': current_row['EQI'],
            'EQI_Change': eqi_change,
            'Past_C_Level': past_row['C_Level_Pct'],
            'Current_C_Level': current_row['C_Level_Pct'],
            'C_Level_Change': c_level_change,
            'Past_SC_Focus': past_row['SC_Focus_Pct'],
            'Current_SC_Focus': current_row['SC_Focus_Pct'],
            'SC_Focus_Change': sc_focus_change,
            'Past_Speakers': past_row['Unique_Speakers'],
            'Current_Speakers': current_row['Unique_Speakers'],
            'Trend': trend,
            'Topic': current_row['Topic'],
            'Quality_Level': current_row['Quality_Level']
        })

comparison_df = pd.DataFrame(comparison_data)

# Apply filters
if not comparison_df.empty:
    filtered_comparison = comparison_df.copy()

    # Trend filter
    trends_to_show = []
    if show_improved:
        trends_to_show.append('📈 IMPROVING')
    if show_stable:
        trends_to_show.append('➡️ STABLE')
    if show_declined:
        trends_to_show.append('📉 DECLINING')

    if trends_to_show:
        filtered_comparison = filtered_comparison[filtered_comparison['Trend'].isin(trends_to_show)]

# ============================================================================
# HEADER
# ============================================================================

st.title("🎯 Event Quality & Trends Analysis")
st.markdown("Comparing events you attended (Past) vs considering (Now)")
st.divider()

# ============================================================================
# OVERALL QUALITY COMPARISON
# ============================================================================

st.markdown("### 📊 Overall Quality Comparison")

if not comparison_df.empty:
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        improving_count = len(comparison_df[comparison_df['Trend'] == '📈 IMPROVING'])
        st.metric("📈 Improved", improving_count, help="Events with 10%+ quality increase")

    with col2:
        stable_count = len(comparison_df[comparison_df['Trend'] == '➡️ STABLE'])
        st.metric("➡️ Stable", stable_count, help="Events with ±10% quality change")

    with col3:
        declining_count = len(comparison_df[comparison_df['Trend'] == '📉 DECLINING'])
        st.metric("📉 Declined", declining_count, help="Events with 10%+ quality decrease")

    with col4:
        new_high_quality = len(event_metrics_new[
            (event_metrics_new['Quality_Level'] == '⭐⭐⭐⭐⭐ High') &
            (~event_metrics_new['Event'].isin(master_events))
        ])
        st.metric("🆕 New High Quality", new_high_quality, help="High-quality events you haven't tried")

st.divider()

# ============================================================================
# QUALITY TRENDS LINE CHART
# ============================================================================

st.markdown("### 🔄 Returning Events - Quality Trends")

if not filtered_comparison.empty:
    # Determine which metric to display
    if metric_choice == "Overall Quality (EQI)":
        past_col, current_col, change_col = 'Past_EQI', 'Current_EQI', 'EQI_Change'
        y_label = "EQI Score"
    elif metric_choice == "C-Level Presence %":
        past_col, current_col, change_col = 'Past_C_Level', 'Current_C_Level', 'C_Level_Change'
        y_label = "C-Level %"
    else:
        past_col, current_col, change_col = 'Past_SC_Focus', 'Current_SC_Focus', 'SC_Focus_Change'
        y_label = "SC Focus %"

    # Prepare data for line chart
    chart_data = []
    for idx, row in filtered_comparison.iterrows():
        chart_data.append({
            'Event': row['Event'],
            'Period': 'Past (Master_Data)',
            'Value': row[past_col],
            'Trend': row['Trend']
        })
        chart_data.append({
            'Event': row['Event'],
            'Period': 'Now (Master_Data_New)',
            'Value': row[current_col],
            'Trend': row['Trend']
        })

    chart_df = pd.DataFrame(chart_data)

    # Create line chart
    fig_trend = px.line(
        chart_df,
        x='Period',
        y='Value',
        color='Event',
        markers=True,
        title=f"{metric_choice} Over Time"
    )

    fig_trend.update_layout(
        height=500,
        xaxis_title="",
        yaxis_title=y_label,
        hovermode='x unified',
        showlegend=True
    )

    st.plotly_chart(fig_trend, width='stretch')

    st.caption(f"📊 Showing {len(filtered_comparison)} returning events")

else:
    st.info("No returning events match the selected filters")

st.divider()

# ============================================================================
# QUALITY LEADERS TABLE
# ============================================================================

st.markdown("### 🏆 Quality Leaders - Events You Should Re-Attend")

if not filtered_comparison.empty:
    # Sort by EQI change
    leaders_df = filtered_comparison.copy()
    leaders_df = leaders_df.sort_values('EQI_Change', ascending=False)

    # Add recommendation
    def get_attend_recommendation(row):
        if row['EQI_Change'] >= 10:
            return '✅ MUST RETURN'
        elif row['EQI_Change'] <= -10:
            return '❌ SKIP'
        elif row['Current_EQI'] >= 70:
            return '✅ RETURN'
        else:
            return '⚠️ RECONSIDER'

    leaders_df['Recommendation'] = leaders_df.apply(get_attend_recommendation, axis=1)

    # Display table
    display_leaders = leaders_df[[
        'Event', 'Past_EQI', 'Current_EQI', 'EQI_Change', 'Recommendation'
    ]].head(10)

    display_leaders = display_leaders.rename(columns={
        'Past_EQI': 'Past Quality',
        'Current_EQI': 'Current Quality',
        'EQI_Change': 'Change'
    })

    st.dataframe(
        display_leaders,
        width='stretch',
        column_config={
            "Past Quality": st.column_config.ProgressColumn(
                "Past Quality",
                format="%.0f%%",
                min_value=0,
                max_value=100,
            ),
            "Current Quality": st.column_config.ProgressColumn(
                "Current Quality",
                format="%.0f%%",
                min_value=0,
                max_value=100,
            ),
            "Change": st.column_config.NumberColumn(
                "Change",
                format="%.1f%%"
            ),
        }
    )

st.divider()

# ============================================================================
# EVENT LIFECYCLE ANALYSIS
# ============================================================================

st.markdown("### 🔄 Event Lifecycle Analysis")

if not comparison_df.empty:
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 📈 IMPROVING")
        st.caption(f"({improving_count} events)")
        improving_events = comparison_df[comparison_df['Trend'] == '📈 IMPROVING'].nlargest(5, 'EQI_Change')
        for idx, row in improving_events.iterrows():
            st.markdown(f"**{row['Event'][:40]}**")
            st.caption(f"   +{row['EQI_Change']:.0f}% quality improvement")

    with col2:
        st.markdown("#### ➡️ STABLE")
        st.caption(f"({stable_count} events)")
        stable_events = comparison_df[comparison_df['Trend'] == '➡️ STABLE'].nlargest(5, 'Current_EQI')
        for idx, row in stable_events.iterrows():
            st.markdown(f"**{row['Event'][:40]}**")
            st.caption(f"   {row['EQI_Change']:+.0f}% (maintained quality)")

    with col3:
        st.markdown("#### 📉 DECLINING")
        st.caption(f"({declining_count} events)")
        declining_events = comparison_df[comparison_df['Trend'] == '📉 DECLINING'].nsmallest(5, 'EQI_Change')
        for idx, row in declining_events.iterrows():
            st.markdown(f"**{row['Event'][:40]}**")
            st.caption(f"   {row['EQI_Change']:.0f}% quality drop")

st.divider()

# ============================================================================
# C-LEVEL PRESENCE TRENDS
# ============================================================================

st.markdown("### 🎯 C-Level Presence Trends (Returning Events Only)")

if not filtered_comparison.empty:
    # Create grouped bar chart
    c_level_data = []
    for idx, row in filtered_comparison.head(10).iterrows():
        c_level_data.append({
            'Event': row['Event'][:30],
            'Period': 'Past',
            'C_Level_Pct': row['Past_C_Level']
        })
        c_level_data.append({
            'Event': row['Event'][:30],
            'Period': 'Now',
            'C_Level_Pct': row['Current_C_Level']
        })

    c_level_df = pd.DataFrame(c_level_data)

    fig_c_level = px.bar(
        c_level_df,
        x='Event',
        y='C_Level_Pct',
        color='Period',
        barmode='group',
        title="C-Level Presence: Past vs Now (Top 10 Events)",
        color_discrete_map={'Past': '#ff7f0e', 'Now': '#1f77b4'}
    )

    fig_c_level.update_layout(
        height=400,
        xaxis_title="",
        yaxis_title="C-Level %",
        xaxis_tickangle=-45
    )

    st.plotly_chart(fig_c_level, width='stretch')

st.divider()

# ============================================================================
# NEW HIGH-POTENTIAL EVENTS
# ============================================================================

st.markdown("### 🆕 New High-Potential Events")

new_high_quality_events = event_metrics_new[
    (event_metrics_new['Quality_Level'] == '⭐⭐⭐⭐⭐ High') &
    (~event_metrics_new['Event'].isin(master_events))
].nlargest(10, 'EQI')

if not new_high_quality_events.empty:
    display_new = new_high_quality_events[[
        'Event', 'EQI', 'C_Level_Pct', 'Unique_Speakers', 'Topic'
    ]].copy()

    display_new['Why Consider'] = display_new.apply(
        lambda row: f"High C-Level ({row['C_Level_Pct']:.0f}%)" if row['C_Level_Pct'] >= 60 
        else f"Large event ({row['Unique_Speakers']} speakers)" if row['Unique_Speakers'] >= 40
        else "High quality score",
        axis=1
    )

    display_new = display_new.rename(columns={
        'EQI': 'Quality',
        'C_Level_Pct': 'C-Level %',
        'Unique_Speakers': 'Speakers'
    })

    st.dataframe(
        display_new,
        width='stretch',
        column_config={
            "Quality": st.column_config.ProgressColumn(
                "Quality",
                format="%.0f%%",
                min_value=0,
                max_value=100,
            ),
            "C-Level %": st.column_config.ProgressColumn(
                "C-Level %",
                format="%.0f%%",
                min_value=0,
                max_value=100,
            ),
        }
    )
else:
    st.info("No new high-quality events found")

st.divider()

# ============================================================================
# KEY INSIGHTS & RECOMMENDATIONS
# ============================================================================

st.markdown("### 💡 Key Insights & Recommendations")

if not comparison_df.empty:
    col1, col2 = st.columns(2)

    with col1:
        # Attend Again section
        attend_again = comparison_df[comparison_df['EQI_Change'] >= 10]
        st.success(f"""
        **✅ ATTEND AGAIN ({len(attend_again)} events)**

        Events that improved quality:
        - ROI proven - quality increased 10%+
        - Established relationships to leverage
        - Higher decision-maker presence now

        **Top Pick:** {attend_again.nlargest(1, 'EQI_Change').iloc[0]['Event'] if len(attend_again) > 0 else 'N/A'}
        """)

        # New Events section
        st.info(f"""
        **🆕 TRY NEW ({new_high_quality}) events**

        High-quality events discovered:
        - Fresh networking opportunities
        - Strong decision-maker presence
        - Expand market reach
        """)

    with col2:
        # Reconsider section
        reconsider = comparison_df[comparison_df['EQI_Change'] <= -10]
        st.warning(f"""
        **⚠️ RECONSIDER ({len(reconsider)} events)**

        Events that declined in quality:
        - Quality dropped 10%+ - not worth budget
        - Fewer C-level speakers than before
        - Consider alternatives

        **Biggest Drop:** {reconsider.nsmallest(1, 'EQI_Change').iloc[0]['Event'] if len(reconsider) > 0 else 'N/A'}
        """)

        # Portfolio Health
        portfolio_health = (len(comparison_df[comparison_df['EQI_Change'] >= 0]) / len(comparison_df)) * 100
        st.metric(
            "📊 Portfolio Health",
            f"{portfolio_health:.0f}%",
            help="% of returning events that maintained or improved quality"
        )

        if portfolio_health >= 70:
            st.success("✅ Strong event selection! Most events maintain quality.")
        elif portfolio_health >= 50:
            st.warning("⚠️ Moderate health. Review declining events.")
        else:
            st.error("❌ Low health. Consider new event strategy.")

st.divider()

# ============================================================================
# DOWNLOAD OPTIONS
# ============================================================================

st.markdown("### 📥 Download Options")

col1, col2, col3 = st.columns(3)

with col1:
    if not comparison_df.empty:
        csv_trends, filename_trends = create_download_link(comparison_df, 'quality_trends')
        st.download_button(
            label="📥 Download Quality Report",
            data=csv_trends,
            file_name=filename_trends,
            mime="text/csv",
            width='stretch'
        )

with col2:
    if not comparison_df.empty:
        improved_events = comparison_df[comparison_df['EQI_Change'] >= 10]
        csv_improved, filename_improved = create_download_link(improved_events, 'improved_events')
        st.download_button(
            label="📈 Download Improved Events",
            data=csv_improved,
            file_name=filename_improved,
            mime="text/csv",
            width='stretch'
        )

with col3:
    csv_new, filename_new = create_download_link(new_high_quality_events, 'new_opportunities')
    st.download_button(
        label="🆕 Download New Opportunities",
        data=csv_new,
        file_name=filename_new,
        mime="text/csv",
        width='stretch'
    )
