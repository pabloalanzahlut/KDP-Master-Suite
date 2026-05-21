"""
CC Schema Monitor - Módulo 54: Session Clock Synchronizer
========================================================
Sistema que mide el tiempo real de procesamiento neto frente al
tiempo de espera, generando métricas de eficiencia (throughput)
de la estación de trabajo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import os
import time
import logging
import threading
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class MetricType(Enum):
    THROUGHPUT = "throughput"
    LATENCY = "latency"
    EFFICIENCY = "efficiency"
    UPTIME = "uptime"


@dataclass
class TimeSegment:
    start_time: float
    end_time: float
    duration_ms: int
    segment_type: str
    items_processed: int = 0


@dataclass
class EfficiencyMetrics:
    total_time_ms: int = 0
    processing_time_ms: int = 0
    wait_time_ms: int = 0
    idle_time_ms: int = 0
    items_processed: int = 0
    throughput_items_per_min: float = 0.0
    efficiency_percent: float = 0.0
    avg_processing_time_ms: float = 0.0


class SessionClockSynchronizer:
    """
    Sincronizador de Reloj de Sesión
    Mide tiempo real vs tiempo de procesamiento para métricas de eficiencia.
    """

    def __init__(self):
        self._session_start = time.time()
        self._lock = threading.Lock()
        self._segments: List[TimeSegment] = []
        self._current_segment: Optional[TimeSegment] = None
        self._total_items = 0
        self._total_bytes = 0
        self._stats = {
            "processing_starts": 0,
            "processing_ends": 0,
            "wait_starts": 0,
            "wait_ends": 0
        }

    def start_session(self) -> None:
        """Inicia una nueva sesión."""
        self._session_start = time.time()
        self._segments.clear()
        self._total_items = 0
        self._total_bytes = 0
        self._stats = {
            "processing_starts": 0,
            "processing_ends": 0,
            "wait_starts": 0,
            "wait_ends": 0
        }
        logger.info("Session clock started")

    def start_processing(self, item_count: int = 1) -> None:
        """Inicia un segmento de procesamiento."""
        with self._lock:
            self._current_segment = TimeSegment(
                start_time=time.time(),
                end_time=0,
                duration_ms=0,
                segment_type="processing",
                items_processed=item_count
            )
            self._stats["processing_starts"] += 1

    def end_processing(self) -> None:
        """Finaliza un segmento de procesamiento."""
        with self._lock:
            if self._current_segment and self._current_segment.segment_type == "processing":
                self._current_segment.end_time = time.time()
                self._current_segment.duration_ms = int(
                    (self._current_segment.end_time - self._current_segment.start_time) * 1000
                )
                self._segments.append(self._current_segment)
                self._total_items += self._current_segment.items_processed
                self._stats["processing_ends"] += 1
                self._current_segment = None

    def start_waiting(self) -> None:
        """Inicia un segmento de espera."""
        with self._lock:
            self._current_segment = TimeSegment(
                start_time=time.time(),
                end_time=0,
                duration_ms=0,
                segment_type="waiting"
            )
            self._stats["wait_starts"] += 1

    def end_waiting(self) -> None:
        """Finaliza un segmento de espera."""
        with self._lock:
            if self._current_segment and self._current_segment.segment_type == "waiting":
                self._current_segment.end_time = time.time()
                self._current_segment.duration_ms = int(
                    (self._current_segment.end_time - self._current_segment.start_time) * 1000
                )
                self._segments.append(self._current_segment)
                self._stats["wait_ends"] += 1
                self._current_segment = None

    def add_bytes(self, bytes_count: int) -> None:
        """Agrega bytes procesados."""
        with self._lock:
            self._total_bytes += bytes_count

    def get_efficiency_metrics(self) -> EfficiencyMetrics:
        """
        Obtiene las métricas de eficiencia de la sesión.

        Returns:
            EfficiencyMetrics
        """
        with self._lock:
            total_time_ms = int((time.time() - self._session_start) * 1000)

            processing_time = sum(
                s.duration_ms for s in self._segments if s.segment_type == "processing"
            )
            wait_time = sum(
                s.duration_ms for s in self._segments if s.segment_type == "waiting"
            )
            idle_time = total_time_ms - processing_time - wait_time

            throughput = 0.0
            if total_time_ms > 0:
                throughput = (self._total_items / total_time_ms) * 60000

            efficiency = 0.0
            if total_time_ms > 0:
                efficiency = (processing_time / total_time_ms) * 100

            avg_processing = 0.0
            if self._total_items > 0:
                avg_processing = processing_time / self._total_items

            return EfficiencyMetrics(
                total_time_ms=total_time_ms,
                processing_time_ms=processing_time,
                wait_time_ms=wait_time,
                idle_time_ms=max(0, idle_time),
                items_processed=self._total_items,
                throughput_items_per_min=round(throughput, 2),
                efficiency_percent=round(efficiency, 2),
                avg_processing_time_ms=round(avg_processing, 2)
            )

    def get_throughput(self) -> Dict[str, Any]:
        """Obtiene métricas de throughput."""
        metrics = self.get_efficiency_metrics()
        return {
            "items_per_minute": metrics.throughput_items_per_min,
            "total_items": metrics.items_processed,
            "total_time_seconds": round(metrics.total_time_ms / 1000, 2),
            "bytes_processed": self._total_bytes,
            "mb_per_minute": round(
                (self._total_bytes / (1024 * 1024)) / (metrics.total_time_ms / 60000) if metrics.total_time_ms > 0 else 0,
                2
            )
        }

    def get_session_summary(self) -> Dict[str, Any]:
        """Obtiene un resumen completo de la sesión."""
        metrics = self.get_efficiency_metrics()
        return {
            "session_duration": datetime.now().isoformat(),
            "total_time_ms": metrics.total_time_ms,
            "processing_time_ms": metrics.processing_time_ms,
            "wait_time_ms": metrics.wait_time_ms,
            "idle_time_ms": metrics.idle_time_ms,
            "items_processed": metrics.items_processed,
            "bytes_processed": self._total_bytes,
            "throughput_items_per_min": metrics.throughput_items_per_min,
            "efficiency_percent": metrics.efficiency_percent,
            "avg_processing_time_ms": metrics.avg_processing_time_ms,
            "segments_count": len(self._segments)
        }

    def reset(self) -> None:
        """Reinicia el sincronizador."""
        self._session_start = time.time()
        self._segments.clear()
        self._current_segment = None
        self._total_items = 0
        self._total_bytes = 0
        logger.info("Session clock reset")


def create_clock_synchronizer() -> SessionClockSynchronizer:
    """Factory function para crear el sincronizador."""
    return SessionClockSynchronizer()


__all__ = [
    'SessionClockSynchronizer',
    'MetricType',
    'TimeSegment',
    'EfficiencyMetrics',
    'create_clock_synchronizer'
]