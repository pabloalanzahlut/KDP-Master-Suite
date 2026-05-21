"""
Dynamic Priority Engine Module for KDP_MASTER CC Schema
Manages dynamic prioritization of queue items based on multiple factors.
"""

import logging
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any


logger = logging.getLogger(__name__)


class Priority(Enum):
    """Priority levels for queue items."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4
    URGENT = 5


class ItemStatus(Enum):
    """Status of queue items."""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RETRYING = "retrying"


@dataclass
class QueueItem:
    """An item in the priority queue."""
    item_id: str
    url: str
    priority: Priority = Priority.NORMAL
    status: ItemStatus = ItemStatus.PENDING
    created_at: float = 0.0
    started_at: Optional[float] = None
    completed_at: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.created_at == 0.0:
            self.created_at = time.time()
        if self.metadata is None:
            self.metadata = {}


@dataclass
class PriorityResult:
    """Result of priority calculation."""
    item_id: str
    original_priority: Priority
    adjusted_priority: Priority
    priority_boost: float
    factors: Dict[str, float]
    timestamp: float = 0.0

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


class DynamicPriorityEngine:
    """Dynamically adjusts priority of queue items based on multiple factors."""

    def __init__(self):
        self._queue: List[QueueItem] = []
        self._history: List[PriorityResult] = []

    def add_item(self, item: QueueItem):
        """Add an item to the queue."""
        self._queue.append(item)

    def add_items(self, items: List[QueueItem]):
        """Add multiple items to the queue."""
        self._queue.extend(items)

    def calculate_priority(self, item: QueueItem, factors: Optional[Dict[str, float]] = None) -> PriorityResult:
        """Calculate adjusted priority for an item based on factors."""
        if factors is None:
            factors = {}

        original_priority = item.priority
        boost = 0.0

        # Age factor: older items get priority boost
        age_hours = (time.time() - item.created_at) / 3600
        age_boost = min(age_hours * 0.1, 1.0)  # Max 1.0 boost
        boost += age_boost
        factors['age'] = age_boost

        # Retry factor: items with more retries get boost
        if item.retry_count > 0:
            retry_boost = min(item.retry_count * 0.2, 0.6)
            boost += retry_boost
            factors['retry'] = retry_boost

        # User-defined factors
        for factor_name, factor_value in factors.items():
            if factor_name not in ['age', 'retry']:
                boost += factor_value * 0.1

        # Calculate new priority
        new_priority_value = min(original_priority.value + int(boost), Priority.URGENT.value)
        adjusted_priority = Priority(new_priority_value)

        result = PriorityResult(
            item_id=item.item_id,
            original_priority=original_priority,
            adjusted_priority=adjusted_priority,
            priority_boost=boost,
            factors=factors
        )

        self._history.append(result)
        return result

    def get_next_item(self) -> Optional[QueueItem]:
        """Get the next highest priority item from the queue."""
        if not self._queue:
            return None

        # Sort by priority (descending) then created_at (ascending)
        self._queue.sort(key=lambda x: (-x.priority.value, x.created_at))
        return self._queue.pop(0)

    def get_queue_stats(self) -> Dict[str, Any]:
        """Get statistics about the current queue."""
        stats = {
            'total_items': len(self._queue),
            'by_priority': {},
            'by_status': {}
        }

        for item in self._queue:
            stats['by_priority'][item.priority.name] = stats['by_priority'].get(item.priority.name, 0) + 1
            stats['by_status'][item.status.name] = stats['by_status'].get(item.status.name, 0) + 1

        return stats

    def get_history(self, limit: int = 20) -> List[PriorityResult]:
        """Get priority calculation history."""
        return self._history[-limit:]


def create_priority_engine() -> DynamicPriorityEngine:
    """Factory function to create a priority engine."""
    return DynamicPriorityEngine()
