"""
Activity Summary Generator Module for KDP_MASTER Vigilancia IA
Generates summaries of system activity, downloads, and surveillance operations.
"""

import logging
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import time


logger = logging.getLogger(__name__)


@dataclass
class ActivityEvent:
    """A single activity event."""
    event_type: str
    timestamp: float
    description: str
    severity: str = "info"
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ActivitySummary:
    """Summary of activity over a time period."""
    start_time: float
    end_time: float
    total_events: int
    events_by_type: Dict[str, int]
    events_by_severity: Dict[str, int]
    key_findings: List[str]
    recommendations: List[str]


@dataclass
class ActivitySummaryConfig:
    """Configuration for activity summary generation."""
    time_window_hours: float = 24.0
    max_events: int = 1000
    include_recommendations: bool = True
    severity_threshold: str = "info"


class ActivitySummaryGenerator:
    """Generates summaries of system activity."""

    def __init__(self, config: Optional[ActivitySummaryConfig] = None):
        self.config = config or ActivitySummaryConfig()
        self._events: List[ActivityEvent] = []

    def add_event(self, event: ActivityEvent):
        """Add an activity event."""
        self._events.append(event)

    def add_events(self, events: List[ActivityEvent]):
        """Add multiple activity events."""
        self._events.extend(events)

    def generate_summary(self, start_time: Optional[float] = None, 
                        end_time: Optional[float] = None) -> ActivitySummary:
        """Generate an activity summary for a time period."""
        if start_time is None:
            start_time = time.time() - (self.config.time_window_hours * 3600)
        if end_time is None:
            end_time = time.time()

        # Filter events by time window
        filtered_events = [
            e for e in self._events 
            if start_time <= e.timestamp <= end_time
        ]

        # Count by type
        events_by_type = {}
        for event in filtered_events:
            events_by_type[event.event_type] = events_by_type.get(event.event_type, 0) + 1

        # Count by severity
        events_by_severity = {}
        for event in filtered_events:
            events_by_severity[event.severity] = events_by_severity.get(event.severity, 0) + 1

        # Generate key findings
        key_findings = []
        if events_by_severity.get("error", 0) > 0:
            key_findings.append(f"{events_by_severity['error']} error(s) detected")
        if events_by_severity.get("warning", 0) > 0:
            key_findings.append(f"{events_by_severity['warning']} warning(s) issued")
        if len(filtered_events) == 0:
            key_findings.append("No activity recorded in time window")

        # Generate recommendations
        recommendations = []
        if self.config.include_recommendations:
            if events_by_severity.get("error", 0) > 5:
                recommendations.append("Investigate high error rate")
            if events_by_severity.get("warning", 0) > 10:
                recommendations.append("Review warning patterns")

        return ActivitySummary(
            start_time=start_time,
            end_time=end_time,
            total_events=len(filtered_events),
            events_by_type=events_by_type,
            events_by_severity=events_by_severity,
            key_findings=key_findings,
            recommendations=recommendations
        )

    def clear_events(self):
        """Clear stored events."""
        self._events.clear()


def create_summary_generator(config: Optional[ActivitySummaryConfig] = None) -> ActivitySummaryGenerator:
    """Factory function to create an activity summary generator."""
    return ActivitySummaryGenerator(config)
