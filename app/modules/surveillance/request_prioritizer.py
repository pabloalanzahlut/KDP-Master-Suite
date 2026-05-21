"""
Request Prioritizer Module for KDP_MASTER Surveillance
Prioritizes different types of surveillance requests (e.g., .vtt/.srt over metadata).
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import time


class RequestPriority(Enum):
    """Priority levels for requests."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class RequestType(Enum):
    """Types of surveillance requests."""
    METADATA = "metadata"
    SUBTITLE = "subtitle"
    SUBTITLE_VTT = "subtitle_vtt"
    SUBTITLE_SRT = "subtitle_srt"
    TRANSCRIPT = "transcript"
    THUMBNAIL = "thumbnail"
    PAGE_CONTENT = "page_content"
    API_CALL = "api_call"
    HEALTH_CHECK = "health_check"


@dataclass
class PrioritizedRequest:
    """A request with assigned priority."""
    id: str
    request_type: RequestType
    data: Any
    priority: RequestPriority
    timestamp: float = 0.0
    retry_count: int = 0
    max_retries: int = 3

    def __post_init__(self):
        if self.timestamp == 0.0:
            self.timestamp = time.time()


@dataclass
class RequestPrioritizerConfig:
    """Configuration for request prioritization."""
    type_priorities: Dict[RequestType, RequestPriority] = None
    default_priority: RequestPriority = RequestPriority.NORMAL
    aging_factor: float = 0.1  # How much to boost priority with age (0.0-1.0)
    max_age_boost: float = 2.0  # Maximum priority boost from aging

    def __post_init__(self):
        if self.type_priorities is None:
            # Default priorities: subtitle files highest, then transcripts, etc.
            self.type_priorities = {
                RequestType.SUBTITLE: RequestPriority.HIGH,
                RequestType.SUBTITLE_VTT: RequestPriority.HIGH,
                RequestType.SUBTITLE_SRT: RequestPriority.HIGH,
                RequestType.TRANSCRIPT: RequestPriority.NORMAL,
                RequestType.PAGE_CONTENT: RequestPriority.NORMAL,
                RequestType.THUMBNAIL: RequestPriority.LOW,
                RequestType.METADATA: RequestPriority.LOW,
                RequestType.API_CALL: RequestPriority.NORMAL,
                RequestType.HEALTH_CHECK: RequestPriority.HIGH
            }


class RequestPrioritizer:
    """Prioritizes surveillance requests based on type and other factors."""

    def __init__(self, config: Optional[RequestPrioritizerConfig] = None):
        self.config = config or RequestPrioritizerConfig()
        self._queue: List[PrioritizedRequest] = []

    def add(self, request_id: str, url: str, request_type: RequestType) -> PrioritizedRequest:
        """Add a request to the prioritizer queue."""
        req = self.prioritize_request(request_id, request_type, {"url": url})
        self._queue.append(req)
        return req

    def get_queue_sizes(self) -> dict:
        """Get the sizes of queues by priority level."""
        sizes = {}
        for priority in RequestPriority:
            sizes[priority.name] = sum(1 for r in self._queue if r.priority == priority)
        return sizes

    def get_next(self) -> Optional[PrioritizedRequest]:
        """Get the next highest priority request from the queue."""
        if not self._queue:
            return None
        # Sort by priority (descending) then timestamp (ascending)
        self._queue.sort(key=lambda x: (-x.priority.value, x.timestamp))
        return self._queue.pop(0)

    def prioritize_request(self, request_id: str, request_type: RequestType, 
                          data: Any, timestamp: Optional[float] = None) -> PrioritizedRequest:
        """Assign priority to a request based on its type and other factors."""
        # Get base priority from type
        base_priority = self.config.type_priorities.get(
            request_type, 
            self.config.default_priority
        )
        
        # Calculate age-based priority boost
        age_boost = 0.0
        if timestamp is not None:
            age = time.time() - timestamp
            # Boost priority for older requests (to prevent starvation)
            age_boost = min(age * self.config.aging_factor, self.config.max_age_boost)
        
        # Apply age boost (but don't exceed CRITICAL)
        priority_value = base_priority.value + int(age_boost)
        priority_value = min(priority_value, RequestPriority.CRITICAL.value)
        priority = RequestPriority(priority_value)
        
        return PrioritizedRequest(
            id=request_id,
            request_type=request_type,
            data=data,
            priority=priority,
            timestamp=timestamp if timestamp is not None else time.time()
        )

    def prioritize_requests(self, requests: List[tuple]) -> List[PrioritizedRequest]:
        """Prioritize multiple requests.
        
        Args:
            requests: List of (id, request_type, data, timestamp) tuples
            
        Returns:
            List of PrioritizedRequest objects sorted by priority (highest first)
        """
        prioritized = []
        for req in requests:
            if len(req) >= 3:
                req_id, req_type, req_data = req[0], req[1], req[2]
                req_timestamp = req[3] if len(req) > 3 else None
                prioritized.append(self.prioritize_request(req_id, req_type, req_data, req_timestamp))
        
        # Sort by priority (descending) then timestamp (ascending for FIFO within same priority)
        prioritized.sort(key=lambda x: (-x.priority.value, x.timestamp))
        return prioritized

    def update_type_priority(self, request_type: RequestType, priority: RequestPriority):
        """Update the priority for a specific request type."""
        self.config.type_priorities[request_type] = priority

    def get_priority_for_type(self, request_type: RequestType) -> RequestPriority:
        """Get the configured priority for a request type."""
        return self.config.type_priorities.get(request_type, self.config.default_priority)


def create_prioritizer(config: Optional[RequestPrioritizerConfig] = None) -> RequestPrioritizer:
    """Factory function to create a request prioritizer."""
    return RequestPrioritizer(config)