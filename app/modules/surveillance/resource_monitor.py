"""
KDP_MASTER - Surveillance Module 14: Resource Monitor
====================================================
Monitor de Consumo de Recursos: Alerta si el hilo de vigilancia supera 
el 5% de CPU o RAM.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-18
"""

import time
import logging
import threading
import psutil
import os
from typing import Optional, Dict, Any, Callable, List
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum

logger = logging.getLogger(__name__)


class ResourceStatus(Enum):
    NORMAL = "normal"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class ResourceUsage:
    cpu_percent: float
    memory_mb: float
    memory_percent: float
    disk_read_mb: float
    disk_write_mb: float
    timestamp: datetime
    process_id: int


@dataclass
class ResourceAlert:
    level: ResourceStatus
    message: str
    timestamp: datetime
    usage: ResourceUsage


@dataclass
class ResourceConfig:
    cpu_warning_threshold: float = 5.0  # %
    cpu_critical_threshold: float = 10.0  # %
    memory_warning_threshold: float = 5.0  # %
    memory_critical_threshold: float = 10.0  # %
    check_interval_seconds: int = 5
    history_size: int = 60  # Keep 5 minutes of history at 5s intervals
    alert_cooldown_seconds: int = 60  # Don't alert more than once per minute


class ResourceMonitor:
    """
    Monitor de Consumo de Recursos
    Monitorea CPU y RAM del proceso y alerta cuando supera umbrales.
    """

    DEFAULT_CONFIG = ResourceConfig()

    def __init__(self, config: Optional[ResourceConfig] = None):
        self.config = config or self.DEFAULT_CONFIG
        self._lock = threading.RLock()
        self._process = psutil.Process(os.getpid())
        self._last_check: Optional[datetime] = None
        self._usage_history: List[ResourceUsage] = []
        self._last_alert: Dict[ResourceStatus, datetime] = {}
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._alert_callbacks: List[Callable[[ResourceAlert], None]] = []
        self._stats = {
            'total_checks': 0,
            'warnings': 0,
            'criticals': 0,
            'avg_cpu': 0.0,
            'avg_memory_mb': 0.0
        }

    def get_current_usage(self) -> ResourceUsage:
        """Obtiene el uso actual de recursos del proceso."""
        try:
            # Get CPU percent (non-blocking call)
            cpu_percent = self._process.cpu_percent()
            
            # Get memory info
            memory_info = self._process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024  # Convert to MB
            memory_percent = self._process.memory_percent()
            
            # Get disk I/O (if available)
            try:
                io_counters = self._process.io_counters()
                disk_read_mb = (io_counters.read_bytes + io_counters.write_bytes) / 1024 / 1024
            except (AttributeError, psutil.AccessDenied):
                disk_read_mb = 0.0
            
            return ResourceUsage(
                cpu_percent=cpu_percent,
                memory_mb=memory_mb,
                memory_percent=memory_percent,
                disk_read_mb=disk_read_mb,
                disk_write_mb=0.0,  # Simplified for now
                timestamp=datetime.now(),
                process_id=self._process.pid
            )
        except Exception as e:
            logger.error(f"Error getting resource usage: {e}")
            # Return safe defaults
            return ResourceUsage(
                cpu_percent=0.0,
                memory_mb=0.0,
                memory_percent=0.0,
                disk_read_mb=0.0,
                disk_write_mb=0.0,
                timestamp=datetime.now(),
                process_id=self._process.pid
            )

    def check_resources(self) -> ResourceUsage:
        """
        Verifica los recursos y genera alertas si es necesario.

        Returns:
            ResourceUsage actual
        """
        usage = self.get_current_usage()
        
        with self._lock:
            self._last_check = datetime.now()
            self._usage_history.append(usage)
            
            # Keep history size limited
            if len(self._usage_history) > self.config.history_size:
                self._usage_history.pop(0)
            
            # Update running averages
            self._update_running_averages(usage)
            
            # Check for alerts
            self._check_and_alert(usage)
            
            self._stats['total_checks'] += 1

        return usage

    def _update_running_averages(self, usage: ResourceUsage) -> None:
        """Actualiza promedios corridos."""
        count = len(self._usage_history)
        if count > 0:
            self._stats['avg_cpu'] = sum(u.cpu_percent for u in self._usage_history) / count
            self._stats['avg_memory_mb'] = sum(u.memory_mb for u in self._usage_history) / count

    def _check_and_alert(self, usage: ResourceUsage) -> None:
        """Verifica si se deben generar alertas."""
        now = datetime.now()
        
        # Determine alert level
        alert_level = ResourceStatus.NORMAL
        if (usage.cpu_percent >= self.config.cpu_critical_threshold or 
            usage.memory_percent >= self.config.memory_critical_threshold):
            alert_level = ResourceStatus.CRITICAL
        elif (usage.cpu_percent >= self.config.cpu_warning_threshold or 
              usage.memory_percent >= self.config.memory_warning_threshold):
            alert_level = ResourceStatus.WARNING
        
        # Check if we should alert (cooldown)
        should_alert = False
        last_alert_time = self._last_alert.get(alert_level)
        
        if alert_level != ResourceStatus.NORMAL:
            if not last_alert_time or (now - last_alert_time).total_seconds() >= self.config.alert_cooldown_seconds:
                should_alert = True
                self._last_alert[alert_level] = now
        
        if should_alert and alert_level != ResourceStatus.NORMAL:
            message = self._generate_alert_message(usage, alert_level)
            alert = ResourceAlert(
                level=alert_level,
                message=message,
                timestamp=now,
                usage=usage
            )
            
            # Trigger callbacks
            for callback in self._alert_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    logger.error(f"Error in resource alert callback: {e}")
            
            # Update stats
            if alert_level == ResourceStatus.WARNING:
                self._stats['warnings'] += 1
            elif alert_level == ResourceStatus.CRITICAL:
                self._stats['criticals'] += 1
            
            logger.warning(f"Resource alert [{alert_level.value}]: {message}")

    def _generate_alert_message(self, usage: ResourceUsage, level: ResourceStatus) -> str:
        """Genera mensaje de alerta descriptivo."""
        issues = []
        if usage.cpu_percent >= self.config.cpu_warning_threshold:
            issues.append(f"CPU: {usage.cpu_percent:.1f}%")
        if usage.memory_percent >= self.config.memory_warning_threshold:
            issues.append(f"Memory: {usage.memory_mb:.1f}MB ({usage.memory_percent:.1f}%)")
        
        if not issues:
            return f"Resource usage check ({level.value})"
        
        return f"High resource usage: {', '.join(issues)}"

    def add_alert_callback(self, callback: Callable[[ResourceAlert], None]) -> None:
        """Agrega callback para alertas de recursos."""
        self._alert_callbacks.append(callback)

    def start_monitoring(self) -> None:
        """Inicia el monitoreo continuo de recursos."""
        with self._lock:
            if self._is_monitoring:
                logger.warning("Resource monitoring already running")
                return
            
            self._is_monitoring = True
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop,
                daemon=True
            )
            self._monitor_thread.start()
            logger.info("Started resource monitoring")

    def stop_monitoring(self) -> None:
        """Detiene el monitoreo de recursos."""
        with self._lock:
            if not self._is_monitoring:
                return
            
            self._is_monitoring = False
            if self._monitor_thread:
                self._monitor_thread.join(timeout=5)
            logger.info("Stopped resource monitoring")

    def _monitor_loop(self) -> None:
        """Loop principal de monitoreo."""
        while self._is_monitoring:
            self.check_resources()
            time.sleep(self.config.check_interval_seconds)

    def get_average_usage(self, last_n: Optional[int] = None) -> ResourceUsage:
        """Obtiene el uso promedio de los últimos N checks."""
        with self._lock:
            history = self._usage_history[-last_n:] if last_n else self._usage_history
            if not history:
                return ResourceUsage(0, 0, 0, 0, 0, datetime.now(), self._process.pid)
            
            avg_cpu = sum(u.cpu_percent for u in history) / len(history)
            avg_memory_mb = sum(u.memory_mb for u in history) / len(history)
            avg_memory_percent = sum(u.memory_percent for u in history) / len(history)
            avg_disk_read = sum(u.disk_read_mb for u in history) / len(history)
            
            return ResourceUsage(
                cpu_percent=avg_cpu,
                memory_mb=avg_memory_mb,
                memory_percent=avg_memory_percent,
                disk_read_mb=avg_disk_read,
                disk_write_mb=0.0,
                timestamp=datetime.now(),
                process_id=self._process.pid
            )

    def get_current_status(self) -> ResourceStatus:
        """Obtiene el estado actual basado en los últimos checks."""
        with self._lock:
            if not self._usage_history:
                return ResourceStatus.UNKNOWN
            
            latest = self._usage_history[-1]
            
            if (latest.cpu_percent >= self.config.cpu_critical_threshold or 
                latest.memory_percent >= self.config.memory_critical_threshold):
                return ResourceStatus.CRITICAL
            elif (latest.cpu_percent >= self.config.cpu_warning_threshold or 
                  latest.memory_percent >= self.config.memory_warning_threshold):
                return ResourceStatus.WARNING
            else:
                return ResourceStatus.NORMAL

    def get_status_summary(self) -> Dict:
        """Obtiene resumen del estado de recursos."""
        with self._lock:
            return {
                "current_status": self.get_current_status().value,
                "current_usage": {
                    "cpu_percent": self._usage_history[-1].cpu_percent if self._usage_history else 0,
                    "memory_mb": self._usage_history[-1].memory_mb if self._usage_history else 0,
                    "memory_percent": self._usage_history[-1].memory_percent if self._usage_history else 0
                },
                "average_usage": {
                    "cpu_percent": self._stats['avg_cpu'],
                    "memory_mb": self._stats['avg_memory_mb']
                },
                "is_monitoring": self._is_monitoring,
                "history_size": len(self._usage_history),
                "stats": self._stats.copy()
            }

    def reset(self) -> None:
        """Resetea el monitor."""
        with self._lock:
            self._usage_history.clear()
            self._last_alert.clear()
            self._stats = {
                'total_checks': 0,
                'warnings': 0,
                'critials': 0,
                'avg_cpu': 0.0,
                'avg_memory_mb': 0.0
            }
            logger.info("Resource monitor reset")


def create_resource_monitor(config: Optional[ResourceConfig] = None) -> ResourceMonitor:
    """Factory function para crear ResourceMonitor."""
    return ResourceMonitor(config=config)