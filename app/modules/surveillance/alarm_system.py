"""
Alarm System - Notifies if >3 consecutive failures
CRÍTICO - Módulo de alertas

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import time
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class Alarm:
    alarm_id: str
    severity: str
    message: str
    timestamp: float
    source: str


class AlarmSystem:
    """
    Sistema de alarmas para detectar fallos consecutivos.
    """

    def __init__(self, failure_threshold: int = 3):
        self.failure_threshold = failure_threshold
        self._consecutive_failures = 0
        self._alarm_callback: Optional[Callable] = None
        self._alarms: List[Alarm] = []
        self._last_alarm_time = 0
        self._cooldown_seconds = 60

    def record_failure(self, source: str, error_message: str) -> Optional[Alarm]:
        self._consecutive_failures += 1
        
        if self._consecutive_failures >= self.failure_threshold:
            # Check cooldown
            if time.time() - self._last_alarm_time < self._cooldown_seconds:
                return None

            alarm = Alarm(
                alarm_id=f"alarm_{int(time.time())}",
                severity="CRITICAL",
                message=f"{self._consecutive_failures} fallos consecutivos en {source}: {error_message}",
                timestamp=time.time(),
                source=source
            )
            
            self._alarms.append(alarm)
            self._last_alarm_time = time.time()
            
            logger.critical(f"ALARM: {alarm.message}")
            
            if self._alarm_callback:
                self._alarm_callback(alarm)
            
            return alarm

        return None

    def record_success(self) -> None:
        self._consecutive_failures = 0

    def set_alarm_callback(self, callback: Callable) -> None:
        self._alarm_callback = callback

    def get_active_alarms(self) -> List[Alarm]:
        return [a for a in self._alarms if time.time() - a.timestamp < 3600]

    def clear_alarms(self) -> None:
        self._alarms.clear()


def create_alarm_system(failure_threshold: int = 3) -> AlarmSystem:
    return AlarmSystem(failure_threshold)