"""
KDP_MASTER - Surveillance Module: Status Notifier
==================================================
Envía notificaciones cuando cambia el estado.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
from typing import Optional, Dict, List, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import deque

logger = logging.getLogger(__name__)


class NotificationLevel(Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Notification:
    id: str
    level: NotificationLevel
    title: str
    message: str
    source: str
    timestamp: datetime
    metadata: Dict = field(default_factory=dict)
    read: bool = False
    dismissed: bool = False


@dataclass
class StatusNotifierConfig:
    max_history: int = 100
    max_per_source: int = 20
    enable_callbacks: bool = True
    min_level: NotificationLevel = NotificationLevel.INFO


class StatusNotifier:
    """
    Sistema de notificaciones para cambios de estado.
    """

    def __init__(self, config: Optional[StatusNotifierConfig] = None):
        self.config = config or StatusNotifierConfig()
        self._lock = threading.Lock()
        self._notifications: deque = deque(maxlen=self.config.max_history)
        self._callbacks: Dict[str, List[Callable]] = {
            'on_notification': [],
            'on_state_change': [],
        }
        self._last_states: Dict[str, str] = {}

    def notify(
        self,
        level: NotificationLevel,
        title: str,
        message: str,
        source: str = "system",
        metadata: Optional[Dict] = None
    ) -> Notification:
        """Envía notificación."""
        if level.value < self.config.min_level.value:
            return None
        
        notification = Notification(
            id=f"{source}_{datetime.now().timestamp()}",
            level=level,
            title=title,
            message=message,
            source=source,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        with self._lock:
            self._notifications.append(notification)
        
        self._notify_callbacks('on_notification', notification)
        
        log_level = {
            NotificationLevel.DEBUG: logging.DEBUG,
            NotificationLevel.INFO: logging.INFO,
            NotificationLevel.WARNING: logging.WARNING,
            NotificationLevel.ERROR: logging.ERROR,
            NotificationLevel.CRITICAL: logging.CRITICAL,
        }.get(level, logging.INFO)
        
        logger.log(log_level, f"[{source}] {title}: {message}")
        
        return notification

    def state_change(self, source: str, old_state: str, new_state: str, metadata: Optional[Dict] = None) -> None:
        """Notifica cambio de estado."""
        with self._lock:
            self._last_states[source] = new_state
        
        self.notify(
            level=NotificationLevel.INFO,
            title=f"State Changed: {source}",
            message=f"{old_state} → {new_state}",
            source=source,
            metadata={**(metadata or {}), 'old_state': old_state, 'new_state': new_state}
        )
        
        self._notify_callbacks('on_state_change', source, old_state, new_state)

    def get_unread(self) -> List[Notification]:
        """Obtiene notificaciones no leídas."""
        with self._lock:
            return [n for n in self._notifications if not n.read]

    def mark_read(self, notification_id: str) -> bool:
        """Marca notificación como leída."""
        with self._lock:
            for n in self._notifications:
                if n.id == notification_id:
                    n.read = True
                    return True
        return False

    def mark_all_read(self) -> int:
        """Marca todas como leídas."""
        count = 0
        with self._lock:
            for n in self._notifications:
                if not n.read:
                    n.read = True
                    count += 1
        return count

    def dismiss(self, notification_id: str) -> bool:
        """Descarta notificación."""
        with self._lock:
            for n in self._notifications:
                if n.id == notification_id:
                    n.dismissed = True
                    return True
        return False

    def register_callback(self, event: str, callback: Callable) -> None:
        """Registra callback."""
        if event in self._callbacks and callback not in self._callbacks[event]:
            self._callbacks[event].append(callback)

    def _notify_callbacks(self, event: str, *args) -> None:
        if not self.config.enable_callbacks:
            return
        for cb in self._callbacks.get(event, []):
            try:
                cb(*args)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def get_history(self, limit: int = 50) -> List[Notification]:
        """Obtiene historial de notificaciones."""
        with self._lock:
            return list(self._notifications)[-limit:]

    def get_stats(self) -> Dict:
        with self._lock:
            unread = len([n for n in self._notifications if not n.read])
            by_level = {}
            for n in self._notifications:
                by_level[n.level.value] = by_level.get(n.level.value, 0) + 1
            return {
                "total": len(self._notifications),
                "unread": unread,
                "by_level": by_level,
                "last_states": dict(self._last_states)
            }

    def clear(self) -> None:
        """Limpia historial."""
        with self._lock:
            self._notifications.clear()


def create_notifier(**kwargs) -> StatusNotifier:
    return StatusNotifier(StatusNotifierConfig(**kwargs))


_global_notifier: Optional[StatusNotifier] = None

def get_global_notifier() -> StatusNotifier:
    global _global_notifier
    if _global_notifier is None:
        _global_notifier = create_notifier()
    return _global_notifier