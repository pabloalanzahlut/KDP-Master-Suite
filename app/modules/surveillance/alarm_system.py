"""
Alarm System Module for KDP_MASTER Surveillance
Triggers alarms when consecutive failures exceed thresholds.
"""

import time
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, List
import threading
import logging


logger = logging.getLogger(__name__)


class Alarm(Enum):
    """Types of alarms that can be triggered."""
    CONSECUTIVE_FAILURES = "consecutive_failures"
    RESPONSE_TIME_HIGH = "response_time_high"
    DNS_FAILURES = "dns_failures"
    CONNECTION_FAILURES = "connection_failures"
    RESOURCE_EXHAUSTION = "resource_exhaustion"


@dataclass
class AlarmConfig:
    """Configuration for alarm system."""
    failure_threshold: int = 3          # Number of consecutive failures to trigger alarm
    consecutive_failure_threshold: int = 3  # Alias for failure_threshold
    failure_reset_time: float = 300.0   # Seconds after which failure count resets
    check_interval: float = 60.0        # How often to check for alarm conditions
    enable_notifications: bool = True   # Whether to send notifications
    notification_callback: Optional[Callable[[Alarm, dict], None]] = None
    cooldown_period: float = 0.0      # Seconds to wait before re-triggering same alarm

    def __post_init__(self):
        # Sync the two threshold fields
        if self.consecutive_failure_threshold != 3:
            self.failure_threshold = self.consecutive_failure_threshold
        else:
            self.consecutive_failure_threshold = self.failure_threshold


# Alias for backward compatibility
AlarmSystemConfig = AlarmConfig


class AlarmSystem:
    """System for tracking failures and triggering alarms."""

    def __init__(self, config: Optional[AlarmConfig] = None):
        self.config = config or AlarmConfig()
        self._failure_counts: dict = {}  # Track failures by type
        self._last_failure_time: dict = {}  # Last time each failure type occurred
        self._last_alarm_time: dict = {}  # Last time each alarm was triggered
        self._lock = threading.RLock()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        # Alias for backward compatibility
        self._failure_counters = self._failure_counts

    def start_monitoring(self):
        """Start alarm monitoring in a background thread."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop alarm monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def record_failure(self, failure_type: str = "general"):
        """Record a failure of the specified type."""
        with self._lock:
            current_time = time.time()
            self._failure_counts[failure_type] = self._failure_counts.get(failure_type, 0) + 1
            self._last_failure_time[failure_type] = current_time
            logger.debug(f"Recorded failure of type '{failure_type}'. Count: {self._failure_counts[failure_type]}")
            
            # Check if we should trigger an alarm immediately
            alarm = self._check_and_trigger_alarm(failure_type, current_time)
            return alarm

    def record_success(self, failure_type: str = "general"):
        """Record a success, which resets the failure count for that type."""
        with self._lock:
            if failure_type in self._failure_counts:
                logger.debug(f"Resetting failure count for type '{failure_type}' (was {self._failure_counts[failure_type]})")
                self._failure_counts[failure_type] = 0
                # Note: We don't reset last_failure_time on success, only on threshold

    def _check_and_trigger_alarm(self, failure_type: str, current_time: float):
        """Check if an alarm should be triggered for the given failure type."""
        count = self._failure_counts.get(failure_type, 0)
        last_time = self._last_failure_time.get(failure_type, 0)
        last_alarm = self._last_alarm_time.get(failure_type, 0)
        
        # Check if we've reached the threshold
        if count >= self.config.failure_threshold:
            # Check if we're in cooldown period for this alarm type
            if (current_time - last_alarm) < self.config.cooldown_period:
                return None  # Still in cooldown
            
            # Check if failures are recent enough (within reset time)
            if (current_time - last_time) <= self.config.failure_reset_time:
                # Trigger the alarm
                alarm = self._trigger_alarm(Alarm.CONSECUTIVE_FAILURES, {
                    'failure_type': failure_type,
                    'count': count,
                    'threshold': self.config.failure_threshold,
                    'time_window': self.config.failure_reset_time
                })
                self._last_alarm_time[failure_type] = current_time
                return alarm
        
        return None

    def _trigger_alarm(self, alarm_type: Alarm, details: dict):
        """Trigger an alarm of the specified type."""
        logger.warning(f"ALARM TRIGGERED: {alarm_type.value} - {details}")
        
        alarm = {"type": alarm_type, "details": details, "timestamp": time.time()}
        
        if self.config.enable_notifications and self.config.notification_callback:
            try:
                self.config.notification_callback(alarm_type, details)
            except Exception as e:
                logger.error(f"Error in alarm notification callback: {e}")
        
        return alarm

    def get_failure_count(self, failure_type: str = "general") -> int:
        """Get current failure count for a type."""
        with self._lock:
            return self._failure_counts.get(failure_type, 0)

    def reset_failure_count(self, failure_type: str = "general"):
        """Manually reset failure count for a type."""
        with self._lock:
            if failure_type in self._failure_counts:
                self._failure_counts[failure_type] = 0

    def _monitor_loop(self):
        """Main monitoring loop to check for stale failures."""
        while self._monitoring:
            current_time = time.time()
            with self._lock:
                # Check each failure type for reset conditions
                for failure_type, last_time in list(self._last_failure_time.items()):
                    # If failures are old enough, reset the count
                    if (current_time - last_time) > self.config.failure_reset_time:
                        if self._failure_counts.get(failure_type, 0) > 0:
                            logger.debug(f"Resetting stale failure count for '{failure_type}' after {self.config.failure_reset_time}s")
                            self._failure_counts[failure_type] = 0
            time.sleep(self.config.check_interval)


def create_alarm_system(config: Optional[AlarmConfig] = None) -> AlarmSystem:
    """Factory function to create an alarm system."""
    return AlarmSystem(config)