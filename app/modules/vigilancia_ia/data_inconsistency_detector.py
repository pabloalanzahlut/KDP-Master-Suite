"""
Data Inconsistency Detector Module for KDP_MASTER Vigilancia IA
Detects inconsistencies in downloaded data, metadata, and transcripts.
"""

import logging
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import time


logger = logging.getLogger(__name__)


class InconsistencyType(Enum):
    """Types of data inconsistencies."""
    MISSING_FIELD = "missing_field"
    TYPE_MISMATCH = "type_mismatch"
    VALUE_OUT_OF_RANGE = "value_out_of_range"
    DUPLICATE_ENTRY = "duplicate_entry"
    CROSS_REFERENCE_MISMATCH = "cross_reference_mismatch"
    TIMESTAMP_INCONSISTENCY = "timestamp_inconsistency"
    SIZE_MISMATCH = "size_mismatch"
    CHECKSUM_MISMATCH = "checksum_mismatch"
    METADATA_CONFLICT = "metadata_conflict"
    SCHEMA_VIOLATION = "schema_violation"


@dataclass
class InconsistencyAlert:
    """An alert for a detected inconsistency."""
    inconsistency_type: InconsistencyType
    field_name: str
    expected: Any
    actual: Any
    severity: str = "low"
    description: str = ""
    timestamp: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


@dataclass
class DataConsistencyReport:
    """Report of data consistency analysis."""
    total_records: int = 0
    inconsistencies_found: int = 0
    alerts: List[InconsistencyAlert] = None
    consistency_score: float = 100.0
    analysis_time_ms: float = 0.0

    def __post_init__(self):
        if self.alerts is None:
            self.alerts = []


@dataclass
class DataInconsistencyConfig:
    """Configuration for data inconsistency detection."""
    severity_levels: List[str] = None
    max_alerts: int = 100
    auto_fix: bool = False
    alert_threshold: float = 5.0  # Percentage of inconsistencies before alerting

    def __post_init__(self):
        if self.severity_levels is None:
            self.severity_levels = ["low", "medium", "high", "critical"]


class DataInconsistencyDetector:
    """Detects inconsistencies in data structures and records."""

    def __init__(self, config: Optional[DataInconsistencyConfig] = None):
        self.config = config or DataInconsistencyConfig()
        self._alert_history: List[InconsistencyAlert] = []

    def check_record(self, record: Dict[str, Any], schema: Dict[str, Any]) -> List[InconsistencyAlert]:
        """Check a single record against a schema for inconsistencies."""
        alerts = []
        
        # Check for missing required fields
        required_fields = schema.get("required", [])
        for field in required_fields:
            if field not in record:
                alerts.append(InconsistencyAlert(
                    inconsistency_type=InconsistencyType.MISSING_FIELD,
                    field_name=field,
                    expected="present",
                    actual="missing",
                    severity="high",
                    description=f"Required field '{field}' is missing"
                ))
        
        # Check field types
        properties = schema.get("properties", {})
        for field, expected_type in properties.items():
            if field in record:
                actual_type = type(record[field]).__name__
                if actual_type != expected_type:
                    alerts.append(InconsistencyAlert(
                        inconsistency_type=InconsistencyType.TYPE_MISMATCH,
                        field_name=field,
                        expected=expected_type,
                        actual=actual_type,
                        severity="medium",
                        description=f"Field '{field}' has type {actual_type}, expected {expected_type}"
                    ))
        
        self._alert_history.extend(alerts)
        return alerts

    def check_batch(self, records: List[Dict[str, Any]], schema: Dict[str, Any]) -> DataConsistencyReport:
        """Check a batch of records for inconsistencies."""
        start_time = time.time()
        all_alerts = []
        
        for record in records:
            alerts = self.check_record(record, schema)
            all_alerts.extend(alerts)
        
        analysis_time = (time.time() - start_time) * 1000
        consistency_score = max(0, 100.0 - (len(all_alerts) / max(len(records), 1)) * 100)
        
        return DataConsistencyReport(
            total_records=len(records),
            inconsistencies_found=len(all_alerts),
            alerts=all_alerts,
            consistency_score=consistency_score,
            analysis_time_ms=analysis_time
        )

    def get_alert_history(self, limit: int = 50) -> List[InconsistencyAlert]:
        """Get recent alert history."""
        return self._alert_history[-limit:]

    def clear_history(self):
        """Clear alert history."""
        self._alert_history.clear()


def create_detector(config: Optional[DataInconsistencyConfig] = None) -> DataInconsistencyDetector:
    """Factory function to create a data inconsistency detector."""
    return DataInconsistencyDetector(config)
