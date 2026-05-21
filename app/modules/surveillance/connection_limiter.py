"""
KDP_MASTER - Surveillance Module: Connection Limiter
=====================================================
Limita conexiones simultáneas a un mismo dominio/endpoint.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import threading
from enum import Enum
from typing import Optional, Dict, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta


logger = logging.getLogger(__name__)


class LimitAction(Enum):
    ALLOW = "allow"
    QUEUE = "queue"
    REJECT = "reject"


@dataclass
class ConnectionSlot:
    connection_id: str
    target: str
    started_at: datetime
    timeout_at: datetime


@dataclass
class LimiterStats:
    total_allowed: int
    total_queued: int
    total_rejected: int
    current_active: int
    current_queued: int


@dataclass
class ConnectionLimiterConfig:
    max_connections_per_target: int = 3
    max_total_connections: int = 20
    connection_timeout_s: float = 30.0
    queue_timeout_s: float = 10.0
    reject_when_full: bool = False


class ConnectionLimiter:
    """Limita conexiones simultáneas por target y total."""

    def __init__(self, config: Optional[ConnectionLimiterConfig] = None):
        self.config = config or ConnectionLimiterConfig()
        self._lock = threading.Lock()
        self._active: Dict[str, List[ConnectionSlot]] = {}
        self._queue: List[tuple] = []
        self._stats = LimiterStats(0, 0, 0, 0, 0)

    def acquire(self, target: str) -> LimitAction:
        """Intenta adquirir un slot de conexión."""
        with self._lock:
            self._cleanup_stale()

            active_target = len(self._active.get(target, []))
            active_total = sum(len(v) for v in self._active.values())

            if active_target >= self.config.max_connections_per_target:
                if self.config.reject_when_full:
                    self._stats.total_rejected += 1
                    return LimitAction.REJECT
                else:
                    self._stats.total_queued += 1
                    return LimitAction.QUEUE

            if active_total >= self.config.max_total_connections:
                if self.config.reject_when_full:
                    self._stats.total_rejected += 1
                    return LimitAction.REJECT
                else:
                    self._stats.total_queued += 1
                    return LimitAction.QUEUE

            now = datetime.now()
            slot = ConnectionSlot(
                connection_id=f"{target}-{int(time.time()*1000)}",
                target=target,
                started_at=now,
                timeout_at=now + timedelta(seconds=self.config.connection_timeout_s),
            )
            self._active.setdefault(target, []).append(slot)
            self._stats.total_allowed += 1
            return LimitAction.ALLOW

    def release(self, target: str) -> None:
        """Libera un slot de conexión."""
        with self._lock:
            if target in self._active and self._active[target]:
                self._active[target].pop(0)
                if not self._active[target]:
                    del self._active[target]

    def _cleanup_stale(self) -> None:
        """Limpia conexiones expiradas."""
        now = datetime.now()
        for target in list(self._active.keys()):
            self._active[target] = [
                s for s in self._active[target]
                if s.timeout_at > now
            ]
            if not self._active[target]:
                del self._active[target]

    def get_stats(self) -> LimiterStats:
        """Retorna estadísticas actuales."""
        with self._lock:
            self._cleanup_stale()
            current_active = sum(len(v) for v in self._active.values())
            return LimiterStats(
                total_allowed=self._stats.total_allowed,
                total_queued=self._stats.total_queued,
                total_rejected=self._stats.total_rejected,
                current_active=current_active,
                current_queued=len(self._queue),
            )


def create_connection_limiter(**kwargs) -> ConnectionLimiter:
    return ConnectionLimiter(ConnectionLimiterConfig(**kwargs))
