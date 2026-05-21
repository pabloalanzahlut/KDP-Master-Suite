"""
Disk Space Monitor Module for KDP_MASTER Surveillance
Monitors disk space and pauses operations if disk is full.
"""

import shutil
import os
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable
import threading
import time


class DiskSpaceAlert(Enum):
    """Disk space alert levels."""
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    PAUSE = "pause"  # Below pause threshold


class DiskHealthStatus(Enum):
    """Disk health status."""
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class DiskSpaceInfo:
    """Disk space information."""
    total: float  # in GB
    used: float   # in GB
    free: float   # in GB
    percent_used: float
    path: str
    timestamp: float
    health: DiskHealthStatus = DiskHealthStatus.HEALTHY
    status: DiskHealthStatus = DiskHealthStatus.HEALTHY  # Alias for health


@dataclass
class DiskSpaceConfig:
    """Configuration for disk space monitoring."""
    warning_threshold: float = 80.0   # percent
    critical_threshold: float = 90.0  # percent
    pause_threshold: float = 95.0     # percent
    check_interval: float = 30.0      # seconds
    path: str = "."                   # path to monitor
    pause_callback: Optional[Callable[[], None]] = None
    resume_callback: Optional[Callable[[], None]] = None


class DiskSpaceMonitor:
    """Monitors disk space and can pause operations when thresholds are exceeded."""

    def __init__(self, config: Optional[DiskSpaceConfig] = None):
        self.config = config or DiskSpaceConfig()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._last_info: Optional[DiskSpaceInfo] = None
        self._is_paused = False
        self._pause_lock = threading.Lock()

    def start_monitoring(self):
        """Start disk space monitoring in a background thread."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop disk space monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def get_disk_info(self, path: str = ".") -> DiskSpaceInfo:
        """Get disk information for a specific path."""
        try:
            usage = shutil.disk_usage(path)
            total_gb = usage.total / (1024 ** 3)
            used_gb = usage.used / (1024 ** 3)
            free_gb = usage.free / (1024 ** 3)
            percent_used = (usage.used / usage.total) * 100

            if percent_used >= self.config.critical_threshold:
                health = DiskHealthStatus.CRITICAL
            elif percent_used >= self.config.warning_threshold:
                health = DiskHealthStatus.WARNING
            else:
                health = DiskHealthStatus.HEALTHY

            return DiskSpaceInfo(
                total=total_gb,
                used=used_gb,
                free=free_gb,
                percent_used=percent_used,
                path=path,
                timestamp=time.time(),
                health=health
            )
        except Exception as e:
            return DiskSpaceInfo(
                total=0.0,
                used=0.0,
                free=0.0,
                percent_used=0.0,
                path=path,
                timestamp=time.time(),
                health=DiskHealthStatus.CRITICAL
            )

    def get_disk_space_info(self) -> DiskSpaceInfo:
        """Get current disk space information."""
        try:
            usage = shutil.disk_usage(self.config.path)
            total_gb = usage.total / (1024 ** 3)
            used_gb = usage.used / (1024 ** 3)
            free_gb = usage.free / (1024 ** 3)
            percent_used = (usage.used / usage.total) * 100

            # Determine health status
            if percent_used >= self.config.critical_threshold:
                health = DiskHealthStatus.CRITICAL
            elif percent_used >= self.config.warning_threshold:
                health = DiskHealthStatus.WARNING
            else:
                health = DiskHealthStatus.HEALTHY

            info = DiskSpaceInfo(
                total=total_gb,
                used=used_gb,
                free=free_gb,
                percent_used=percent_used,
                path=self.config.path,
                timestamp=time.time(),
                health=health
            )
            self._last_info = info
            self._check_thresholds(info)
            return info
        except Exception as e:
            # Return a default/error state
            return DiskSpaceInfo(
                total=0.0,
                used=0.0,
                free=0.0,
                percent_used=0.0,
                path=self.config.path,
                timestamp=time.time(),
                health=DiskHealthStatus.CRITICAL
            )

    def get_last_info(self) -> Optional[DiskSpaceInfo]:
        """Get the last recorded disk space info."""
        return self._last_info

    def is_paused(self) -> bool:
        """Check if operations should be paused due to disk space."""
        with self._pause_lock:
            return self._is_paused

    def can_write(self, required_bytes: int = 0) -> bool:
        """Check if we can write the required bytes."""
        info = self.get_disk_space_info()
        free_bytes = info.free * 1024 ** 3
        return free_bytes >= required_bytes and not self._is_paused

    def _check_thresholds(self, info: DiskSpaceInfo):
        """Check disk space against thresholds and trigger callbacks."""
        if info.percent_used >= self.config.pause_threshold:
            if not self._is_paused:
                with self._pause_lock:
                    self._is_paused = True
                if self.config.pause_callback:
                    try:
                        self.config.pause_callback()
                    except Exception as e:
                        print(f"Error in pause callback: {e}")
        elif info.percent_used < self.config.critical_threshold:
            # Only resume if we were paused and now below critical (not just warning)
            if self._is_paused:
                with self._pause_lock:
                    self._is_paused = False
                if self.config.resume_callback:
                    try:
                        self.config.resume_callback()
                    except Exception as e:
                        print(f"Error in resume callback: {e}")

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            self.get_disk_space_info()
            time.sleep(self.config.check_interval)


def get_disk_space_monitor(config: Optional[DiskSpaceConfig] = None) -> DiskSpaceMonitor:
    """Factory function to get a disk space monitor (singleton-like)."""
    # In a real implementation, this might return a shared instance
    return DiskSpaceMonitor(config)