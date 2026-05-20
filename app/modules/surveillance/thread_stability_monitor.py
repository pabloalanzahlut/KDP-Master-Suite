"""
KDP_MASTER - Surveillance Module: Thread Stability Monitor
==========================================================
Monitorea threads y reinicia si detectan freeze.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import threading
import time
import traceback
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from collections import deque

logger = logging.getLogger(__name__)


class ThreadStatus(Enum):
    RUNNING = "running"
    FROZEN = "frozen"
    DEAD = "dead"
    UNKNOWN = "unknown"


@dataclass
class ThreadSnapshot:
    name: str
    thread_id: int
    status: ThreadStatus
    last_activity: datetime
    cpu_time: float = 0.0
    error_count: int = 0
    last_error: Optional[str] = None


@dataclass
class ThreadMonitorConfig:
    freeze_threshold_seconds: float = 30.0
    check_interval: float = 5.0
    max_restart_attempts: int = 3
    restart_delay: float = 2.0
    track_cpu_time: bool = True


class ThreadStabilityMonitor:
    """
    Monitor de estabilidad de threads.
    """

    def __init__(self, config: Optional[ThreadMonitorConfig] = None):
        self.config = config or ThreadMonitorConfig()
        self._lock = threading.Lock()
        self._tracked_threads: Dict[str, ThreadSnapshot] = {}
        self._thread_functions: Dict[str, Callable] = {}
        self._activity_markers: Dict[str, datetime] = {}
        self._callbacks: Dict[str, List[Callable]] = {
            'on_freeze': [],
            'on_death': [],
            'on_restart': [],
        }
        self._is_monitoring = False

    def register_thread(self, name: str, func: Callable, args: tuple = (), kwargs: dict = None) -> threading.Thread:
        """Registra y inicia un thread para monitoreo."""
        if kwargs is None:
            kwargs = {}
        
        def wrapped():
            self._activity_markers[name] = datetime.now()
            try:
                func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Thread {name} error: {e}")
                with self._lock:
                    if name in self._tracked_threads:
                        self._tracked_threads[name].error_count += 1
                        self._tracked_threads[name].last_error = str(e)
        
        thread = threading.Thread(target=wrapped, name=name, daemon=True)
        self._thread_functions[name] = func
        self._activity_markers[name] = datetime.now()
        
        with self._lock:
            self._tracked_threads[name] = ThreadSnapshot(
                name=name,
                thread_id=thread.ident or 0,
                status=ThreadStatus.RUNNING,
                last_activity=datetime.now()
            )
        
        thread.start()
        logger.info(f"Registered and started thread: {name}")
        return thread

    def mark_activity(self, name: str) -> None:
        """Marca actividad en un thread."""
        with self._lock:
            self._activity_markers[name] = datetime.now()
            if name in self._tracked_threads:
                self._tracked_threads[name].last_activity = datetime.now()

    def _check_threads(self) -> Dict[str, ThreadStatus]:
        """Verifica estado de todos los threads."""
        now = datetime.now()
        statuses = {}
        
        with self._lock:
            for name in list(self._tracked_threads.keys()):
                last_activity = self._activity_markers.get(name)
                if not last_activity:
                    statuses[name] = ThreadStatus.UNKNOWN
                    continue
                
                elapsed = (now - last_activity).total_seconds()
                
                if elapsed > self.config.freeze_threshold_seconds:
                    self._tracked_threads[name].status = ThreadStatus.FROZEN
                    statuses[name] = ThreadStatus.FROZEN
                    self._notify_callbacks('on_freeze', name, elapsed)
                else:
                    self._tracked_threads[name].status = ThreadStatus.RUNNING
                    statuses[name] = ThreadStatus.RUNNING
        
        return statuses

    def restart_thread(self, name: str) -> bool:
        """Reinicia un thread congelado."""
        with self._lock:
            if name not in self._tracked_threads:
                return False
            
            snapshot = self._tracked_threads[name]
            snapshot.error_count += 1
            
            if snapshot.error_count > self.config.max_restart_attempts:
                snapshot.status = ThreadStatus.DEAD
                self._notify_callbacks('on_death', name)
                return False
        
        logger.warning(f"Restarting frozen thread: {name}")
        
        if name in self._thread_functions:
            self._activity_markers[name] = datetime.now()
            
            thread = threading.Thread(
                target=self._thread_functions[name],
                name=name,
                daemon=True
            )
            with self._lock:
                self._tracked_threads[name].thread_id = thread.ident or 0
                self._tracked_threads[name].status = ThreadStatus.RUNNING
                self._tracked_threads[name].last_activity = datetime.now()
            
            thread.start()
            self._notify_callbacks('on_restart', name)
            return True
        
        return False

    def register_callback(self, event: str, callback: Callable) -> None:
        """Registra callback."""
        if event in self._callbacks and callback not in self._callbacks[event]:
            self._callbacks[event].append(callback)

    def _notify_callbacks(self, event: str, *args) -> None:
        for cb in self._callbacks.get(event, []):
            try:
                cb(*args)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def start_monitoring(self) -> None:
        """Inicia monitoreo de threads."""
        if self._is_monitoring:
            return
        
        self._is_monitoring = True
        
        def loop():
            while self._is_monitoring:
                self._check_threads()
                time.sleep(self.config.check_interval)
        
        t = threading.Thread(target=loop, daemon=True)
        t.start()
        logger.info("Thread monitoring started")

    def stop_monitoring(self) -> None:
        """Detiene monitoreo."""
        self._is_monitoring = False
        logger.info("Thread monitoring stopped")

    def get_stats(self) -> Dict:
        with self._lock:
            frozen = sum(1 for s in self._tracked_threads.values() if s.status == ThreadStatus.FROZEN)
            dead = sum(1 for s in self._tracked_threads.values() if s.status == ThreadStatus.DEAD)
            return {
                "total_threads": len(self._tracked_threads),
                "frozen": frozen,
                "dead": dead,
                "threads": {
                    name: {
                        "status": s.status.value,
                        "last_activity": s.last_activity.isoformat(),
                        "errors": s.error_count
                    }
                    for name, s in self._tracked_threads.items()
                }
            }

    def unregister_thread(self, name: str) -> None:
        """Desregistra un thread."""
        with self._lock:
            self._tracked_threads.pop(name, None)
            self._activity_markers.pop(name, None)
            self._thread_functions.pop(name, None)


def create_thread_monitor(**kwargs) -> ThreadStabilityMonitor:
    return ThreadStabilityMonitor(ThreadMonitorConfig(**kwargs))