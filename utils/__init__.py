"""
Utility modules for Event & Speaker Analysis Dashboard
"""

from .data_loader import load_csv_file, save_to_session, get_data, compare_datasets
from .metrics import (
    compute_event_metrics,
    compute_speaker_metrics,
    is_c_level,
    is_sc_focused,
    categorize_event_topic,
    categorize_seniority
)
from .helpers import (
    create_download_link,
    format_percentage,
    format_change,
    get_recommendation,
    create_event_badge,
    create_relationship_badge,
    calculate_priority_score,
    get_priority_label
)

__all__ = [
    'load_csv_file',
    'save_to_session',
    'get_data',
    'compare_datasets',
    'compute_event_metrics',
    'compute_speaker_metrics',
    'is_c_level',
    'is_sc_focused',
    'categorize_event_topic',
    'categorize_seniority',
    'create_download_link',
    'format_percentage',
    'format_change',
    'get_recommendation',
    'create_event_badge',
    'create_relationship_badge',
    'calculate_priority_score',
    'get_priority_label'
]
