"""
KDP_MASTER - Surveillance Module: Request Prioritizer
======================================================
Prioriza .vtt/.srt sobre metadatos en cola de requests.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
from enum import Enum, IntEnum
from typing import Optional, Dict, List, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque

logger = logging.getLogger(__name__)


class RequestPriority(IntEnum):
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4


class RequestType(Enum):
    SUBTITLE = "subtitle"
    CAPTION = "caption"
    METADATA = "metadata"
    THUMBNAIL = "thumbnail"
    INFO = "info"


@dataclass
class PrioritizedRequest:
    id: str
    url: str
    priority: RequestPriority
    request_type: RequestType
    created_at: datetime
    metadata: Dict = field(default_factory=dict)


@dataclass
class RequestPrioritizerConfig:
    high_priority_types: List[str] = None
    max_queue_size: int = 1000
    process_timeout: int = 300


class RequestPrioritizer:
    """
    Priorizador de requests para提取.
    """

    EXTENSION_PRIORITY = {
        '.vtt': RequestPriority.HIGH,
        '.srt': RequestPriority.HIGH,
        '.ttml': RequestPriority.HIGH,
        '.json': RequestPriority.NORMAL,
        '.xml': RequestPriority.NORMAL,
        '.html': RequestPriority.LOW,
    }

    def __init__(self, config: Optional[RequestPrioritizerConfig] = None):
        self.config = config or RequestPrioritizerConfig()
        if self.config.high_priority_types is None:
            self.config.high_priority_types = ['subtitle', 'caption']
        self._lock = threading.Lock()
        self._queues: Dict[RequestPriority, deque] = {
            p: deque() for p in RequestPriority
        }
        self._all_requests: Dict[str, PrioritizedRequest] = {}
        self._processed: int = 0

    def _detect_priority(self, url: str, request_type: RequestType) -> RequestPriority:
        """Detecta prioridad por URL y tipo."""
        url_lower = url.lower()
        
        for ext, priority in self.EXTENSION_PRIORITY.items():
            if ext in url_lower:
                return priority
        
        type_priority_map = {
            RequestType.SUBTITLE: RequestPriority.HIGH,
            RequestType.CAPTION: RequestPriority.HIGH,
            RequestType.METADATA: RequestPriority.NORMAL,
            RequestType.THUMBNAIL: RequestPriority.LOW,
            RequestType.INFO: RequestPriority.BACKGROUND,
        }
        
        return type_priority_map.get(request_type, RequestPriority.NORMAL)

    def add(self, request_id: str, url: str, request_type: RequestType, metadata: Optional[Dict] = None) -> None:
        """Agrega request a la cola."""
        with self._lock:
            priority = self._detect_priority(url, request_type)
            
            request = PrioritizedRequest(
                id=request_id,
                url=url,
                priority=priority,
                request_type=request_type,
                created_at=datetime.now(),
                metadata=metadata or {}
            )
            
            self._queues[priority].append(request)
            self._all_requests[request_id] = request
            
            logger.debug(f"Added {request_type.value} request {request_id} with priority {priority.name}")

    def get_next(self) -> Optional[PrioritizedRequest]:
        """Obtiene siguiente request de mayor prioridad."""
        with self._lock:
            for priority in RequestPriority:
                if self._queues[priority]:
                    request = self._queues[priority].popleft()
                    return request
            return None

    def get_next_batch(self, count: int) -> List[PrioritizedRequest]:
        """Obtiene batch de requests."""
        batch = []
        for _ in range(count):
            req = self.get_next()
            if req:
                batch.append(req)
            else:
                break
        return batch

    def reprioritize(self, request_id: str, new_priority: RequestPriority) -> bool:
        """Cambia prioridad de un request."""
        with self._lock:
            if request_id not in self._all_requests:
                return False
            
            request = self._all_requests[request_id]
            
            for q in self._queues.values():
                if request in q:
                    q.remove(request)
            
            request.priority = new_priority
            self._queues[new_priority].append(request)
            return True

    def remove(self, request_id: str) -> bool:
        """Remueve request de la cola."""
        with self._lock:
            if request_id in self._all_requests:
                request = self._all_requests[request_id]
                try:
                    self._queues[request.priority].remove(request)
                    del self._all_requests[request_id]
                    return True
                except ValueError:
                    pass
            return False

    def get_queue_sizes(self) -> Dict[str, int]:
        """Retorna tamaños de colas."""
        with self._lock:
            return {p.name: len(self._queues[p]) for p in RequestPriority}

    def get_stats(self) -> Dict:
        with self._lock:
            total = sum(len(q) for q in self._queues.values())
            return {
                "total_pending": total,
                "queue_sizes": self.get_queue_sizes(),
                "processed": self._processed
            }


def create_prioritizer(**kwargs) -> RequestPrioritizer:
    return RequestPrioritizer(RequestPrioritizerConfig(**kwargs))