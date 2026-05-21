"""
Thread Stability Monitor Module for KDP_MASTER Surveillance
Monitors thread health and restarts frozen threads.
"""

import threading
import time
from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, Callable, Dict, Any, List
import logging


logger = logging.getLogger(__name__)


class ThreadStatus(Enum):
    """Status of a monitored thread."""
    RUNNING = "running"
    FROZEN = "frozen"
    STOPPED = "stopped"
    ERROR = "error"
    RESTARTING = "restarting"


@dataclass
class ThreadSnapshot:
    """Snapshot of thread state."""
    thread_id: int
    thread_name: str
    status: ThreadStatus
    last_heartbeat: float
    cpu_percent: float = 0.0
    memory_usage: float = 0.0
    stack_trace: str = ""


@dataclass
class ThreadMonitorConfig:
    """Configuration for thread stability monitor."""
    heartbeat_interval: float = 5.0  # Expected interval between heartbeats
    freeze_threshold: float = 15.0  # Time without heartbeat to consider frozen
    check_interval: float = 10.0  # How often to check threads
    max_restarts: int = 3  # Maximum restart attempts before giving up
    restart_callback: Optional[Callable[[str, ThreadStatus], None]] = None


class ThreadStabilityMonitor:
    """Monitors thread health and restarts frozen threads."""

    def __init__(self, config: Optional[ThreadMonitorConfig] = None):
        self.config = config or ThreadMonitorConfig()
        self._monitored_threads: Dict[str, Dict[str, Any]] = {}
        self._heartbeats: Dict[str, float] = {}
        self._restart_counts: Dict[str, int] = {}
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._lock = threading.RLock()

    def get_stats(self) -> dict:
        """Get thread monitoring statistics."""
        with self._lock:
            total = len(self._monitored_threads)
            running = sum(1 for tid in self._monitored_threads if self.get_thread_status(tid) == ThreadStatus.RUNNING)
            frozen = sum(1 for tid in self._monitored_threads if self.get_thread_status(tid) == ThreadStatus.FROZEN)
            return {
                "total_threads": total,
                "running": running,
                "frozen": frozen,
                "stopped": total - running - frozen,
                "restart_counts": dict(self._restart_counts)
            }

    def start_monitoring(self):
        """Start thread monitoring."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop thread monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def register_thread(self, thread_id: str, thread: threading.Thread, 
                       heartbeat_callback: Optional[Callable] = None):
        """Register a thread for monitoring."""
        with self._lock:
            self._monitored_threads[thread_id] = {
                'thread': thread,
                'heartbeat_callback': heartbeat_callback,
                'registered_at': time.time()
            }
            self._heartbeats[thread_id] = time.time()
            self._restart_counts[thread_id] = 0

    def heartbeat(self, thread_id: str):
        """Record a heartbeat from a monitored thread."""
        with self._lock:
            if thread_id in self._heartbeats:
                self._heartbeats[thread_id] = time.time()

    def get_thread_status(self, thread_id: str) -> ThreadStatus:
        """Get status of a monitored thread."""
        with self._lock:
            if thread_id not in self._monitored_threads:
                return ThreadStatus.STOPPED
            
            thread_info = self._monitored_threads[thread_id]
            thread = thread_info['thread']
            
            if not thread.is_alive():
                return ThreadStatus.STOPPED
            
            last_heartbeat = self._heartbeats.get(thread_id, 0)
            time_since_heartbeat = time.time() - last_heartbeat
            
            if time_since_heartbeat > self.config.freeze_threshold:
                return ThreadStatus.FROZEN
            
            return ThreadStatus.RUNNING

    def get_snapshot(self, thread_id: str) -> Optional[ThreadSnapshot]:
        """Get a snapshot of thread state."""
        with self._lock:
            if thread_id not in self._monitored_threads:
                return None
            
            thread_info = self._monitored_threads[thread_id]
            thread = thread_info['thread']
            status = self.get_thread_status(thread_id)
            
            return ThreadSnapshot(
                thread_id=id(thread),
                thread_name=thread.name,
                status=status,
                last_heartbeat=self._heartbeats.get(thread_id, 0)
            )

    def restart_thread(self, thread_id: str, thread_factory: Callable[[], threading.Thread]) -> bool:
        """Restart a frozen or stopped thread."""
        with self._lock:
            # Check restart limit
            if self._restart_counts.get(thread_id, 0) >= self.config.max_restarts:
                logger.error(f"Thread {thread_id} exceeded max restarts ({self.config.max_restarts})")
                return False
            
            # Stop old thread if alive
            if thread_id in self._monitored_threads:
                old_thread = self._monitored_threads[thread_id]['thread']
                if old_thread.is_alive():
                    # Can't force stop a thread in Python, but we can try to signal it
                    pass
            
            # Create and start new thread
            try:
                new_thread = thread_factory()
                new_thread.daemon = True
                new_thread.start()
                
                # Update monitoring info
                self._monitored_threads[thread_id] = {
                    'thread': new_thread,
                    'heartbeat_callback': None,
                    'registered_at': time.time()
                }
                self._heartbeats[thread_id] = time.time()
                self._restart_counts[thread_id] = self._restart_counts.get(thread_id, 0) + 1
                
                logger.info(f"Thread {thread_id} restarted (attempt {self._restart_counts[thread_id]})")
                
                # Notify callback
                if self.config.restart_callback:
                    try:
                        self.config.restart_callback(thread_id, ThreadStatus.RESTARTING)
                    except Exception as e:
                        logger.error(f"Error in restart callback: {e}")
                
                return True
                
            except Exception as e:
                logger.error(f"Failed to restart thread {thread_id}: {e}")
                return False

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            with self._lock:
                for thread_id in list(self._monitored_threads.keys()):
                    status = self.get_thread_status(thread_id)
                    
                    if status == ThreadStatus.FROZEN:
                        logger.warning(f"Thread {thread_id} appears to be frozen")
                        # Could trigger automatic restart here if configured
            
            time.sleep(self.config.check_interval)


def create_thread_monitor(config: Optional[ThreadMonitorConfig] = None) -> ThreadStabilityMonitor:
    """Factory function to create a thread stability monitor."""
    return ThreadStabilityMonitor(config)