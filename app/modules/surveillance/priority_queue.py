"""
Priority Queue Module for KDP_MASTER Surveillance
Implements a priority queue for channel prioritization.
"""

import queue
import threading
from enum import Enum
from dataclasses import dataclass, field
from typing import Any, Optional
import time


class PriorityLevel(Enum):
    """Priority levels for the queue."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class QueuedItem:
    """Item stored in the priority queue."""
    id: str
    data: Any
    priority: PriorityLevel
    timestamp: float = field(default_factory=time.time)
    retry_count: int = 0
    max_retries: int = 3


@dataclass
class QueueConfig:
    """Configuration for priority queue."""
    max_size: int = 1000
    timeout: float = 30.0


class PriorityQueue:
    """Priority queue implementation."""

    def __init__(self, config: Optional[QueueConfig] = None):
        self.config = config or QueueConfig()
        self._queues = {
            PriorityLevel.CRITICAL: queue.PriorityQueue(),
            PriorityLevel.HIGH: queue.PriorityQueue(),
            PriorityLevel.NORMAL: queue.PriorityQueue(),
            PriorityLevel.LOW: queue.PriorityQueue()
        }
        self._lock = threading.RLock()
        self._all_items: Dict[str, QueuedItem] = {}

    def put(self, item: QueuedItem) -> bool:
        """Put an item in the queue based on its priority."""
        try:
            with self._lock:
                if len(self._all_items) >= self.config.max_size:
                    return False
                
                self._queues[item.priority].put((time.time(), item))
                self._all_items[item.id] = item
                return True
        except Exception:
            return False

    def get(self, timeout: Optional[float] = None) -> Optional[QueuedItem]:
        """Get the highest priority item from the queue."""
        try:
            # Check queues in priority order
            for priority in [PriorityLevel.CRITICAL, PriorityLevel.HIGH, 
                           PriorityLevel.NORMAL, PriorityLevel.LOW]:
                try:
                    timestamp, item = self._queues[priority].get(
                        timeout=timeout or 0.1
                    )
                    with self._lock:
                        if item.id in self._all_items:
                            del self._all_items[item.id]
                        return item
                except queue.Empty:
                    continue
            return None
        except Exception:
            return None

    def task_done(self):
        """Mark a task as done."""
        pass  # Simplified implementation

    def qsize(self) -> int:
        """Get approximate size of queue."""
        with self._lock:
            return len(self._all_items)

    def empty(self) -> bool:
        """Check if queue is empty."""
        return self.qsize() == 0

    def remove_item(self, item_id: str) -> bool:
        """Remove an item from the queue by ID."""
        with self._lock:
            if item_id in self._all_items:
                del self._all_items[item_id]
                # Note: Actual removal from priority queues would require
                # rebuilding the queues, which is complex. For simplicity,
                # we just remove from tracking and let stale items be ignored.
                return True
            return False


def create_priority_queue(config: Optional[QueueConfig] = None) -> PriorityQueue:
    """Factory function to create a priority queue."""
    return PriorityQueue(config)