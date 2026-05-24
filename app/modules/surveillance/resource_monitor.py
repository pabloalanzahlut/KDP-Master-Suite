"""
Resource Monitor Module for KDP_MASTER Surveillance
Monitors CPU and RAM usage of the surveillance process.
"""

import psutil
import os
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Callable, Dict, Any
import threading
import time


class ResourceStatus(Enum):
    """Status of resource usage."""
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class ResourceUsage:
    """Current resource usage statistics."""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    disk_usage_percent: float
    timestamp: float


@dataclass
class ResourceAlert:
    """Alert triggered by resource usage."""
    level: ResourceStatus
    resource_type: str  # 'cpu', 'memory', 'disk'
    current_value: float
    threshold: float
    message: str
    timestamp: float


@dataclass
class ResourceConfig:
    """Configuration for resource monitoring."""
    cpu_warning_threshold: float = 80.0
    cpu_critical_threshold: float = 95.0
    memory_warning_threshold: float = 80.0
    memory_critical_threshold: float = 95.0
    disk_warning_threshold: float = 85.0
    disk_critical_threshold: float = 95.0
    check_interval: float = 5.0
    alert_callback: Optional[Callable[[ResourceAlert], None]] = None


class ResourceMonitor:
    """Monitors system resource usage."""

    def __init__(self, config: Optional[ResourceConfig] = None):
        self.config = config or ResourceConfig()
        self._monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._last_usage: Optional[ResourceUsage] = None
        self._process = psutil.Process(os.getpid())

    def start_monitoring(self):
        """Start resource monitoring in a background thread."""
        if self._monitoring:
            return
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitoring(self):
        """Stop resource monitoring."""
        self._monitoring = False
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
            self._monitor_thread = None

    def get_current_usage(self) -> ResourceUsage:
        """Get current resource usage."""
        # Get CPU usage (non-blocking)
        cpu_percent = self._process.cpu_percent()
        
        # Get memory info
        memory_info = self._process.memory_info()
        memory_used_mb = memory_info.rss / 1024 / 1024
        
        # Get system memory for percentage
        system_memory = psutil.virtual_memory()
        memory_percent = (memory_used_mb * 1024 * 1024) / system_memory.total * 100
        memory_total_mb = system_memory.total / 1024 / 1024
        
        # Get disk usage for current directory
        disk_usage = psutil.disk_usage('.')
        disk_usage_percent = (disk_usage.used / disk_usage.total) * 100
        
        usage = ResourceUsage(
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_used_mb=memory_used_mb,
            memory_total_mb=memory_total_mb,
            disk_usage_percent=disk_usage_percent,
            timestamp=time.time()
        )
        
        self._last_usage = usage
        self._check_alerts(usage)
        return usage

    def get_last_usage(self) -> Optional[ResourceUsage]:
        """Get the last recorded resource usage."""
        return self._last_usage

    def add_alert_callback(self, callback: Callable[[ResourceAlert], None]) -> None:
        """Register a callback for resource alerts."""
        self.config.alert_callback = callback

    def _check_alerts(self, usage: ResourceUsage):
        """Check if resource usage exceeds thresholds and trigger alerts."""
        if not self.config.alert_callback:
            return
            
        # Check CPU
        if usage.cpu_percent >= self.config.cpu_critical_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.CRITICAL,
                resource_type='cpu',
                current_value=usage.cpu_percent,
                threshold=self.config.cpu_critical_threshold,
                message=f"CPU usage critical: {usage.cpu_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)
        elif usage.cpu_percent >= self.config.cpu_warning_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.WARNING,
                resource_type='cpu',
                current_value=usage.cpu_percent,
                threshold=self.config.cpu_warning_threshold,
                message=f"CPU usage warning: {usage.cpu_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)
            
        # Check Memory
        if usage.memory_percent >= self.config.memory_critical_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.CRITICAL,
                resource_type='memory',
                current_value=usage.memory_percent,
                threshold=self.config.memory_critical_threshold,
                message=f"Memory usage critical: {usage.memory_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)
        elif usage.memory_percent >= self.config.memory_warning_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.WARNING,
                resource_type='memory',
                current_value=usage.memory_percent,
                threshold=self.config.memory_warning_threshold,
                message=f"Memory usage warning: {usage.memory_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)
            
        # Check Disk
        if usage.disk_usage_percent >= self.config.disk_critical_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.CRITICAL,
                resource_type='disk',
                current_value=usage.disk_usage_percent,
                threshold=self.config.disk_critical_threshold,
                message=f"Disk usage critical: {usage.disk_usage_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)
        elif usage.disk_usage_percent >= self.config.disk_warning_threshold:
            alert = ResourceAlert(
                level=ResourceStatus.WARNING,
                resource_type='disk',
                current_value=usage.disk_usage_percent,
                threshold=self.config.disk_warning_threshold,
                message=f"Disk usage warning: {usage.disk_usage_percent:.1f}%",
                timestamp=usage.timestamp
            )
            self.config.alert_callback(alert)

    def _monitor_loop(self):
        """Main monitoring loop."""
        while self._monitoring:
            self.get_current_usage()
            time.sleep(self.config.check_interval)


def create_resource_monitor(config: Optional[ResourceConfig] = None) -> ResourceMonitor:
    """Factory function to create a resource monitor."""
    return ResourceMonitor(config)