"""
KDP_MASTER - Surveillance Module: CPU Usage Monitor
====================================================
Muestra consumo de CPU del hilo actual.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import threading
import logging
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class CPUSample:
    timestamp: datetime
    cpu_percent: float
    thread_name: str
    thread_id: int


class CPUUsageMonitor:
    """
    Monitor de uso de CPU por thread.
    """

    def __init__(self, history_size: int = 100):
        self.history_size = history_size
        self._history: deque = deque(maxlen=history_size)
        self._is_monitoring = False
        self._monitor_thread: Optional[threading.Thread] = None
        self._current_cpu = 0.0

    def get_current_usage(self) -> float:
        """Obtiene uso de CPU actual del proceso."""
        try:
            import psutil
            return psutil.Process().cpu_percent(interval=0.1)
        except ImportError:
            return 0.0

    def get_thread_usage(self) -> Dict[str, float]:
        """Obtiene uso por thread."""
        try:
            import psutil
            proc = psutil.Process()
            thread_usages = {}
            
            for t in proc.threads():
                try:
                    cpu = proc.cpu_percent(interval=0.01) / psutil.cpu_count()
                    thread_usages[str(t.id)] = cpu
                except:
                    pass
            
            return thread_usages
        except ImportError:
            return {}

    def record_sample(self) -> CPUSample:
        """Registra una muestra de CPU."""
        sample = CPUSample(
            timestamp=datetime.now(),
            cpu_percent=self.get_current_usage(),
            thread_name=threading.current_thread().name,
            thread_id=threading.get_ident()
        )
        self._history.append(sample)
        self._current_cpu = sample.cpu_percent
        return sample

    def get_stats(self, last_seconds: int = 60) -> Dict:
        """Retorna estadísticas de CPU."""
        cutoff = datetime.now().timestamp() - last_seconds
        recent = [s for s in self._history if s.timestamp.timestamp() >= cutoff]
        
        if not recent:
            return {
                "current": 0,
                "average": 0,
                "peak": 0,
                "min": 0,
                "samples": 0
            }
        
        percents = [s.cpu_percent for s in recent]
        
        return {
            "current": round(self._current_cpu, 2),
            "average": round(sum(percents) / len(percents), 2),
            "peak": round(max(percents), 2),
            "min": round(min(percents), 2),
            "samples": len(percents),
            "thread_name": recent[-1].thread_name if recent else "unknown"
        }

    def start_monitoring(self, interval: float = 1.0) -> None:
        """Inicia monitoreo continuo."""
        if self._is_monitoring:
            return
        
        self._is_monitoring = True
        
        def loop():
            while self._is_monitoring:
                self.record_sample()
                time.sleep(interval)
        
        self._monitor_thread = threading.Thread(target=loop, daemon=True)
        self._monitor_thread.start()
        logger.info("CPU monitoring started")

    def stop_monitoring(self) -> None:
        """Detiene monitoreo."""
        self._is_monitoring = False
        logger.info("CPU monitoring stopped")

    def reset(self) -> None:
        """Resetea histórico."""
        self._history.clear()
        self._current_cpu = 0.0

    def is_high_load(self, threshold: float = 80.0) -> bool:
        """Verifica si el CPU está alto."""
        return self._current_cpu > threshold


def create_cpu_monitor() -> CPUUsageMonitor:
    return CPUUsageMonitor()