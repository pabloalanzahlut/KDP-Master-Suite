"""
Request Queue Manager - Módulo 32 de URL Intelligence
=================================================
Encola peticiones de verificación para procesamiento ordenado.
Evitar race conditions.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import logging
import uuid
from typing import Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from queue import Queue, Empty
from threading import Lock

logger = logging.getLogger(__name__)


class RequestPriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3


class RequestStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class QueuedRequest:
    request_id: str
    url: str
    priority: RequestPriority
    status: RequestStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Any = None
    error: Optional[str] = None


class RequestQueueManager:
    """
    Gestor de cola de peticiones.
    Procesa verificaciones de URLs en orden.
    """

    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._queue: list = []
        self._processing: dict = {}
        self._completed: dict = {}
        self._lock = Lock()

    def enqueue(self, url: str, priority: RequestPriority = RequestPriority.NORMAL) -> str:
        """Encola request."""
        with self._lock:
            if len(self._queue) >= self.max_size:
                raise Exception("Cola llena")

            request_id = str(uuid.uuid4())[:8]
            request = QueuedRequest(
                request_id=request_id,
                url=url,
                priority=priority,
                status=RequestStatus.PENDING,
                created_at=datetime.now()
            )

            self._queue.append(request)
            self._queue.sort(key=lambda r: r.priority.value, reverse=True)

            return request_id

    def dequeue(self) -> Optional[QueuedRequest]:
        """Desencola próximo request."""
        with self._lock:
            if not self._queue:
                return None

            request = self._queue.pop(0)
            request.status = RequestStatus.PROCESSING
            request.started_at = datetime.now()
            self._processing[request.request_id] = request

            return request

    def complete(self, request_id: str, result: Any = None):
        """Marca request como completado."""
        with self._lock:
            if request_id in self._processing:
                request = self._processing.pop(request_id)
                request.status = RequestStatus.COMPLETED
                request.completed_at = datetime.now()
                request.result = result
                self._completed[request_id] = request

    def fail(self, request_id: str, error: str):
        """Marca request como fallido."""
        with self._lock:
            if request_id in self._processing:
                request = self._processing.pop(request_id)
                request.status = RequestStatus.FAILED
                request.completed_at = datetime.now()
                request.error = error
                self._completed[request_id] = request

    def get_status(self, request_id: str) -> Optional[RequestStatus]:
        """Obtiene estado de request."""
        with self._lock:
            for r in self._queue:
                if r.request_id == request_id:
                    return r.status
            if request_id in self._processing:
                return self._processing[request_id].status
            if request_id in self._completed:
                return self._completed[request_id].status
            return None

    def get_pending_count(self) -> int:
        """Obtiene cantidad de requests pendientes."""
        return len(self._queue)

    def clear_completed(self, max_age_seconds: int = 3600):
        """Limpia requests completados antiguos."""
        with self._lock:
            now = datetime.now()
            to_remove = []
            for req_id, req in self._completed.items():
                if req.completed_at and (now - req.completed_at).total_seconds() > max_age_seconds:
                    to_remove.append(req_id)
            for req_id in to_remove:
                self._completed.pop(req_id, None)


def create_request_queue_manager(max_size: int = 1000) -> RequestQueueManager:
    """Factory function."""
    return RequestQueueManager(max_size=max_size)