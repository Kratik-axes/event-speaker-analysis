"""
Page 3: Speaker Intelligence & Networking Strategy
Who to connect with: KNOWN vs NEW vs JOB CHANGES
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.data_loader import get_data
from utils.metrics import compute_speaker_metrics, categorize_seniority, categorize_company_type
from utils.helpers import (
    create_download_link, create_relationship_badge,
    calculate_priority_score, get_priority_label
)

st.set_page_config(page_title="Speaker Intelligence", page_icon="👥", layout="wide")

# Get data
dataframes = get_data()
if not dataframes:
    st.warning("⚠️ Please upload data from the home page first")
    st.stop()

df_master = dataframes['Master_Data']
df_new = dataframes['Master_Data_New']

# ============================================================================
# SIDEBAR FILTERS
# ============================================================================

with st.sidebar:
    st.header("🔍 Filters")

    # Relationship Status Filter
    st.subheader("🤝 Relationship Status")
    show_known = st.checkbox("🔄 Known (met before)", value=True)
    show_new = st.checkbox("🆕 New (never met)", value=True)

    st.divider()

    # Seniority Filter
    st.subheader("👔 Seniority Level")
    seniority_options = ['👔 C-Level', '👤 Senior', '📊 Manager']
    selected_seniority = st.multiselect(
        "Select seniority:",
        seniority_options,
        default=['👔 C-Level', '👤 Senior'],
        help="Filter by job level"
    )

    st.divider()

    # Activity Filter
    st.subheader("📊 Activity Level")
    min_events = st.slider(
        "Minimum events attended:",
        min_value=1,
        max_value=5,
        value=1,
        help="Filter by number of events"
    )

    st.divider()

    # Company Filter
    st.subheader("🏢 Filter by Company")
    company_search = st.text_input(
        "Search company name:",
        placeholder="e.g., Reliance, Tata, Mahindra",
        help="Filter speakers from specific companies"
    )

# ============================================================================
# COMPUTE SPEAKER METRICS
# ============================================================================

# Compute speaker metrics with relationship status
speaker_metrics = compute_speaker_metrics(df_new, df_master, df_new)

# Add priority scoring
speaker_metrics['Priority_Score'] = speaker_metrics.apply(
    lambda row: calculate_priority_score(row.to_dict()), axis=1
)
speaker_metrics['Priority_Label'] = speaker_metrics['Priority_Score'].apply(get_priority_label)

# Detect job changes (same person, different company/designation)
job_changes = []
for idx, current_speaker in speaker_metrics.iterrows():
    if current_speaker['Relationship_Status'] == 'KNOWN':
        # Find past info
        past_info = df_master[df_master['Speaker Name'] == current_speaker['Speaker_Name']]
        if not past_info.empty:
            past_company = past_info.iloc[-1]['Company Name']
            past_designation = past_info.iloc[-1]['Designation']

            current_company = current_speaker['Company']
            current_designation = current_speaker['Designation']

            # Check for changes
            company_changed = past_company != current_company
            designation_changed = past_designation != current_designation

            if company_changed or designation_changed:
                change_type = []
                if company_changed:
                    change_type.append(f"🏢 {past_company} → {current_company}")
                if designation_changed:
                    change_type.append(f"👔 {past_designation[:30]} → {current_designation[:30]}")

                job_changes.append({
                    'Speaker_Name': current_speaker['Speaker_Name'],
                    'Past_Company': past_company,
                    'Current_Company': current_company,
                    'Past_Designation': past_designation,
                    'Current_Designation': current_designation,
                    'Change_Type': ' | '.join(change_type),
                    'Opportunity': '📈 PROMOTED' if not company_changed else '🔄 MOVED',
                    'Priority': '⭐⭐⭐ HIGH'
                })

job_changes_df = pd.DataFrame(job_changes)

# Apply filters
filtered_speakers = speaker_metrics.copy()

# Relationship status filter
if not show_known:
    filtered_speakers = filtered_speakers[filtered_speakers['Relationship_Status'] != 'KNOWN']
if not show_new:
    filtered_speakers = filtered_speakers[filtered_speakers['Relationship_Status'] != 'NEW']

# Seniority filter
if selected_seniority:
    filtered_speakers = filtered_speakers[filtered_speakers['Seniority'].isin(selected_seniority)]

# Activity filter
filtered_speakers = filtered_speakers[filtered_speakers['Event_Count'] >= min_events]

# Company filter
if company_search:
    filtered_speakers = filtered_speakers[
        filtered_speakers['Company'].str.contains(company_search, case=False, na=False)
    ]

# ============================================================================
# HEADER
# ============================================================================

st.title("👥 Speaker Intelligence & Networking Strategy")
st.markdown("Who to reconnect with + New contacts to target")
st.divider()

# ============================================================================
# NETWORKING SUMMARY
# ============================================================================

st.markdown("### 🤝 Networking Summary")

col1, col2, col3, col4 = st.columns(4)

with col1:
    known_count = len(speaker_metrics[speaker_metrics['Relationship_Status'] == 'KNOWN'])
    st.metric("🔄 Known Contacts", known_count, help="People you met before")

with col2:
    new_count = len(speaker_metrics[speaker_metrics['Relationship_Status'] == 'NEW'])
    st.metric("🆕 New Contacts", new_count, help="Fresh networking opportunities")

with col3:
    job_change_count = len(job_changes_df)
    st.metric("🚀 Job Changes", job_change_count, help="People who moved/promoted")

with col4:
    c_level_count = len(speaker_metrics[speaker_metrics['Seniority'] == '👔 C-Level'])
    st.metric("👔 C-Level Total", c_level_count, help="Senior decision makers")

st.divider()

# ============================================================================
# SPEAKERS BY SENIORITY (VISUAL DISTRIBUTION)
# ============================================================================

st.markdown("### 🏢 Speakers by Seniority")

seniority_breakdown = speaker_metrics.groupby(['Seniority', 'Relationship_Status']).size().reset_index(name='Count')

fig_seniority = px.bar(
    seniority_breakdown,
    x='Seniority',
    y='Count',
    color='Relationship_Status',
    barmode='stack',
    color_discrete_map={'KNOWN': '#1f77b4', 'NEW': '#2ca02c'},
    text='Count',
    category_orders={'Seniority': ['👔 C-Level', '👤 Senior', '📊 Manager']}
)

fig_seniority.update_traces(textposition='inside')
fig_seniority.update_layout(
    height=300,
    xaxis_title="",
    yaxis_title="Number of Speakers",
    legend_title="Status"
)

st.plotly_chart(fig_seniority, width='stretch')

col1, col2, col3 = st.columns(3)

with col1:
    c_level_known = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '👔 C-Level') & 
        (speaker_metrics['Relationship_Status'] == 'KNOWN')
    ])
    c_level_new = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '👔 C-Level') & 
        (speaker_metrics['Relationship_Status'] == 'NEW')
    ])
    st.caption(f"👔 **C-Level**: {c_level_known} known | {c_level_new} new")

with col2:
    senior_known = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '👤 Senior') & 
        (speaker_metrics['Relationship_Status'] == 'KNOWN')
    ])
    senior_new = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '👤 Senior') & 
        (speaker_metrics['Relationship_Status'] == 'NEW')
    ])
    st.caption(f"👤 **Senior**: {senior_known} known | {senior_new} new")

with col3:
    manager_known = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '📊 Manager') & 
        (speaker_metrics['Relationship_Status'] == 'KNOWN')
    ])
    manager_new = len(speaker_metrics[
        (speaker_metrics['Seniority'] == '📊 Manager') & 
        (speaker_metrics['Relationship_Status'] == 'NEW')
    ])
    st.caption(f"📊 **Manager**: {manager_known} known | {manager_new} new")

st.divider()

# ============================================================================
# TOP INFLUENCERS (MOST ACTIVE)
# ============================================================================

st.markdown("### 🎤 Top Influencers (Most Active)")

top_influencers = filtered_speakers.nlargest(10, 'Priority_Score')

if not top_influencers.empty:
    for idx, speaker in top_influencers.iterrows():
        with st.container():
            # Header
            status_badge = create_relationship_badge(speaker['Relationship_Status'])
            st.markdown(f"#### {idx+1}️⃣ {speaker['Speaker_Name']} {status_badge}")

            # Details
            col1, col2 = st.columns([2, 1])

            with col1:
                st.markdown(f"👔 **{speaker['Designation']}**")
                st.markdown(f"🏢 **{speaker['Company']}**")
                st.markdown(f"📊 **Appears at:** {speaker['Event_Count']} events")

                # Show events
                events_list = speaker['All_Events'][:3]
                st.caption(f"   Events: {', '.join(events_list)}" + 
                          (f" (+{speaker['Event_Count']-3} more)" if speaker['Event_Count'] > 3 else ""))

                # Priority and context
                if speaker['Relationship_Status'] == 'KNOWN':
                    st.success(f"💡 **Priority: {speaker['Priority_Label']}** - Warm relationship (met before)")
                else:
                    st.info(f"💡 **Priority: {speaker['Priority_Label']}** - Cold outreach (new contact)")

            with col2:
                st.markdown(f"**Seniority:** {speaker['Seniority']}")
                st.markdown(f"**Industry:** {speaker['Company_Type']}")
                st.markdown(f"**Score:** {speaker['Priority_Score']}/100")

                # Action buttons
                if speaker['Relationship_Status'] == 'KNOWN':
                    st.button("📧 Reconnect Email", key=f"reconnect_{idx}", width='stretch')
                else:
                    st.button("📧 Cold Outreach", key=f"outreach_{idx}", width='stretch')

            st.divider()
else:
    st.info("No speakers match your filter criteria")

# ============================================================================
# RECONNECT OPPORTUNITIES
# ============================================================================

st.markdown("### 🔄 Reconnect Opportunities - People You Met Before")

known_speakers = filtered_speakers[filtered_speakers['Relationship_Status'] == 'KNOWN'].nlargest(20, 'Priority_Score')

if not known_speakers.empty:
    display_known = known_speakers[[
        'Speaker_Name', 'Designation', 'Company', 'Event_Count',
        'Seniority', 'Priority_Label'
    ]].copy()

    display_known = display_known.rename(columns={
        'Speaker_Name': 'Name',
        'Event_Count': 'Events',
        'Priority_Label': 'Priority'
    })

    st.dataframe(
        display_known,
        width='stretch',
        height=400
    )

    st.caption(f"📊 Showing {len(known_speakers)} warm leads you can reconnect with")
else:
    st.info("No known contacts match your filter criteria")

st.divider()

# ============================================================================
# NEW CONTACT OPPORTUNITIES
# ============================================================================

st.markdown("### 🆕 New Contact Opportunities - Fresh Prospects")

new_speakers = filtered_speakers[filtered_speakers['Relationship_Status'] == 'NEW'].nlargest(20, 'Priority_Score')

if not new_speakers.empty:
    display_new = new_speakers[[
        'Speaker_Name', 'Designation', 'Company', 'Event_Count',
        'Seniority', 'Priority_Label'
    ]].copy()

    display_new = display_new.rename(columns={
        'Speaker_Name': 'Name',
        'Event_Count': 'Events',
        'Priority_Label': 'Priority'
    })

    st.dataframe(
        display_new,
        width='stretch',
        height=400
    )

    st.caption(f"📊 Showing {len(new_speakers)} cold leads for outreach")
else:
    st.info("No new contacts match your filter criteria")

st.divider()

# ============================================================================
# JOB CHANGES DETECTED
# ============================================================================

st.markdown("### 🚀 Job Changes Detected - Hot Leads!")

if not job_changes_df.empty:
    st.success(f"🎯 {len(job_changes_df)} people changed jobs or got promoted!")

    display_changes = job_changes_df[[
        'Speaker_Name', 'Change_Type', 'Opportunity', 'Priority'
    ]].copy()

    display_changes = display_changes.rename(columns={
        'Speaker_Name': 'Name',
        'Change_Type': 'What Changed'
    })

    st.dataframe(
        display_changes,
        width='stretch'
    )

    st.info("""
    💡 **Why this matters:**
    - People who changed jobs are open to new relationships
    - Promoted individuals have more decision-making power
    - Congratulating them creates warm introduction opportunity

    **Action:** Send congratulations email + reconnect!
    """)
else:
    st.info("No job changes detected in current data")

st.divider()

# ============================================================================
# DOWNLOAD OPTIONS
# ============================================================================

st.markdown("### 📥 Export Contact Lists")

col1, col2, col3 = st.columns(3)

with col1:
    # Reconnect list
    if not known_speakers.empty:
        csv_known, filename_known = create_download_link(known_speakers, 'reconnect_list')
        st.download_button(
            label="🔄 Download Reconnect List",
            data=csv_known,
            file_name=filename_known,
            mime="text/csv",
            width='stretch',
            help=f"{len(known_speakers)} warm leads"
        )

with col2:
    # New leads list
    if not new_speakers.empty:
        csv_new, filename_new = create_download_link(new_speakers, 'new_leads_list')
        st.download_button(
            label="🆕 Download New Leads",
            data=csv_new,
            file_name=filename_new,
            mime="text/csv",
            width='stretch',
            help=f"{len(new_speakers)} cold leads"
        )

with col3:
    # C-Level only
    c_level_speakers = filtered_speakers[filtered_speakers['Seniority'] == '👔 C-Level']
    if not c_level_speakers.empty:
        csv_clevel, filename_clevel = create_download_link(c_level_speakers, 'c_level_contacts')
        st.download_button(
            label="👔 Download C-Level Only",
            data=csv_clevel,
            file_name=filename_clevel,
            mime="text/csv",
            width='stretch',
            help=f"{len(c_level_speakers)} executives"
        )

# Job changes export
if not job_changes_df.empty:
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        csv_changes, filename_changes = create_download_link(job_changes_df, 'job_changes')
        st.download_button(
            label="🚀 Download Job Changes Report",
            data=csv_changes,
            file_name=filename_changes,
            mime="text/csv",
            width='stretch',
            help="Hot leads who changed roles"
        )

st.divider()

# ============================================================================
# NETWORKING STRATEGY
# ============================================================================

st.markdown("### 💡 Networking Strategy")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 🎯 Prioritization Framework")
    st.markdown("""
    **Priority Levels Explained:**

    **⭐⭐⭐ HIGH Priority:**
    - 🔄 Known + C-Level + 3+ events
    - Warm relationship with decision power
    - **Action:** Reconnect immediately

    **⭐⭐ MEDIUM Priority:**
    - 🆕 New + C-Level
    - 🔄 Known + Senior + 2+ events
    - **Action:** Research & personalize outreach

    **⭐ LOW Priority:**
    - Manager level + 1 event
    - **Action:** Add to general mailing list
    """)

with col2:
    st.markdown("#### 📧 Email Strategy")
    st.markdown("""
    **For 🔄 KNOWN Contacts:**
    - Subject: "Great seeing you at [Last Event]!"
    - Reference past meeting
    - Suggest coffee/call
    - High conversion rate (50%+)

    **For 🆕 NEW Contacts:**
    - Subject: "Noticed your work in [Industry]"
    - Mention mutual events
    - Provide value first
    - Lower conversion (10-20%)

    **For 🚀 JOB CHANGERS:**
    - Subject: "Congratulations on your new role!"
    - Acknowledge achievement
    - Offer assistance
    - HIGHEST conversion (60%+)
    """)

# Statistics
st.markdown("---")
st.markdown("#### 📊 Your Networking Potential")

total_known = len(speaker_metrics[speaker_metrics['Relationship_Status'] == 'KNOWN'])
total_new = len(speaker_metrics[speaker_metrics['Relationship_Status'] == 'NEW'])
total_c_level = len(speaker_metrics[speaker_metrics['Seniority'] == '👔 C-Level'])

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("🔄 Warm Leads", total_known, delta="50% conv. rate")

with col2:
    st.metric("🆕 Cold Leads", total_new, delta="15% conv. rate")

with col3:
    st.metric("🚀 Hot Leads", len(job_changes_df), delta="60% conv. rate")

with col4:
    expected_conversions = (total_known * 0.5) + (total_new * 0.15) + (len(job_changes_df) * 0.6)
    st.metric("📈 Expected Contacts", f"{expected_conversions:.0f}", delta="connections")

st.info(f"""
💡 **Strategic Insight:**
You have **{total_known} warm relationships** to leverage and **{total_new} new prospects** to approach.
Focus on the **{len(job_changes_df)} job changers** first (highest ROI), then warm leads, then cold outreach.

**Estimated networking ROI:** {expected_conversions:.0f} quality connections from {total_known + total_new + len(job_changes_df)} total contacts.
""")
