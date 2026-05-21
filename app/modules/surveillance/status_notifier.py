"""
Status Notifier Module for KDP_MASTER Surveillance
Sends notifications when surveillance state changes.
"""

import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Callable, List, Dict, Any
import threading
import logging


logger = logging.getLogger(__name__)


class NotificationLevel(Enum):
    """Levels of notifications."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    SUCCESS = "success"


@dataclass
class Notification:
    """A notification message."""
    level: NotificationLevel
    message: str
    timestamp: float = field(default_factory=time.time)
    source: str = ""
    details: Dict[str, Any] = None

    def __post_init__(self):
        if self.details is None:
            self.details = {}


@dataclass
class StatusNotifierConfig:
    """Configuration for status notifier."""
    enable_toast: bool = True
    enable_log: bool = True
    enable_callback: bool = False
    callback: Optional[Callable[[Notification], None]] = None
    max_history: int = 100
    min_level: NotificationLevel = NotificationLevel.INFO


class StatusNotifier:
    """Sends notifications when surveillance state changes."""

    def __init__(self, config: Optional[StatusNotifierConfig] = None):
        self.config = config or StatusNotifierConfig()
        self._history: List[Notification] = []
        self._lock = threading.RLock()
        self._subscribers: List[Callable[[Notification], None]] = []

    def notify(self, level: NotificationLevel, message: str, 
               source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send a notification."""
        notification = Notification(
            level=level,
            message=message,
            source=source,
            details=details or {}
        )
        
        # Add to history
        with self._lock:
            self._history.append(notification)
            # Trim history if needed
            if len(self._history) > self.config.max_history:
                self._history = self._history[-self.config.max_history:]
        
        # Log if enabled
        if self.config.enable_log:
            log_func = {
                NotificationLevel.INFO: logger.info,
                NotificationLevel.WARNING: logger.warning,
                NotificationLevel.ERROR: logger.error,
                NotificationLevel.CRITICAL: logger.critical,
                NotificationLevel.SUCCESS: logger.info,
            }.get(level, logger.info)
            log_func(f"[{level.value.upper()}] {message}")
        
        # Call callback if enabled
        if self.config.enable_callback and self.config.callback:
            try:
                self.config.callback(notification)
            except Exception as e:
                logger.error(f"Error in notification callback: {e}")
        
        # Notify subscribers
        for subscriber in self._subscribers:
            try:
                subscriber(notification)
            except Exception as e:
                logger.error(f"Error notifying subscriber: {e}")

    def info(self, message: str, source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send an info notification."""
        self.notify(NotificationLevel.INFO, message, source, details)

    def warning(self, message: str, source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send a warning notification."""
        self.notify(NotificationLevel.WARNING, message, source, details)

    def error(self, message: str, source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send an error notification."""
        self.notify(NotificationLevel.ERROR, message, source, details)

    def critical(self, message: str, source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send a critical notification."""
        self.notify(NotificationLevel.CRITICAL, message, source, details)

    def success(self, message: str, source: str = "", details: Optional[Dict[str, Any]] = None):
        """Send a success notification."""
        self.notify(NotificationLevel.SUCCESS, message, source, details)

    def subscribe(self, callback: Callable[[Notification], None]):
        """Subscribe to notifications."""
        self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[Notification], None]):
        """Unsubscribe from notifications."""
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    def get_history(self, level: Optional[NotificationLevel] = None) -> List[Notification]:
        """Get notification history, optionally filtered by level."""
        with self._lock:
            if level:
                return [n for n in self._history if n.level == level]
            return list(self._history)

    def clear_history(self):
        """Clear notification history."""
        with self._lock:
            self._history.clear()


def create_notifier(config: Optional[StatusNotifierConfig] = None) -> StatusNotifier:
    """Factory function to create a status notifier."""
    return StatusNotifier(config)


# Global notifier instance
_global_notifier: Optional[StatusNotifier] = None

def get_global_notifier() -> StatusNotifier:
    """Get or create the global notifier instance."""
    global _global_notifier
    if _global_notifier is None:
        _global_notifier = StatusNotifier()
    return _global_notifier