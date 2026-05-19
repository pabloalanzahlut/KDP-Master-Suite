"""
KDP MASTER - Queue Calculator (Módulo 2)
=========================================
Cálculo de carga total en tiempo real.
Muestra: tiempo estimado, tamaño acumulado, canales únicos.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@dataclass
class QueueLoadMetrics:
    total_items: int = 0
    total_duration_seconds: int = 0
    total_size_mb: float = 0.0
    unique_channels: int = 0
    unique_categories: int = 0
    estimated_minutes: int = 0
    processed_count: int = 0
    pending_count: int = 0
    failed_count: int = 0
    last_updated: Optional[datetime] = None


@dataclass
class CapacityWarning:
    warning_type: str
    message: str
    severity: str
    threshold_exceeded: float


class QueueCalculator:
    """
    Módulo 2: Cálculo de carga total en tiempo real.
    Calcula métricas de la cola para mostrar al usuario.
    """

    DEFAULT_AVG_DOWNLOAD_SPEED_MBPS = 2.5

    def __init__(self, avg_download_speed_mbps: float = DEFAULT_AVG_DOWNLOAD_SPEED_MBPS):
        self._metrics = QueueLoadMetrics()
        self._avg_speed = avg_download_speed_mbps
        self._history: List[QueueLoadMetrics] = []

    def calculate(self, items: List[Dict[str, Any]]) -> QueueLoadMetrics:
        total_duration = 0
        total_size = 0.0
        channels = set()
        categories = set()
        processed = 0
        pending = 0
        failed = 0

        for item in items:
            duration = item.get("duration", 0) or 0
            size = item.get("size_mb", 0) or 0
            channel = item.get("channel", "")
            category = item.get("category", "")
            state = item.get("state", "pending")

            total_duration += int(duration)
            total_size += float(size)

            if channel:
                channels.add(channel)
            if category:
                categories.add(category)

            if state == "completed":
                processed += 1
            elif state == "failed":
                failed += 1
            else:
                pending += 1

        download_time_seconds = total_size / self._avg_speed if self._avg_speed > 0 else 0
        estimated_minutes = int((total_duration + download_time_seconds) / 60)

        self._metrics = QueueLoadMetrics(
            total_items=len(items),
            total_duration_seconds=total_duration,
            total_size_mb=total_size,
            unique_channels=len(channels),
            unique_categories=len(categories),
            estimated_minutes=estimated_minutes,
            processed_count=processed,
            pending_count=pending,
            failed_count=failed,
            last_updated=datetime.now()
        )

        self._history.append(self._metrics)

        logger.info(
            f"Queue calculated: {len(items)} items, "
            f"{total_size:.1f}MB, ~{estimated_minutes}min"
        )

        return self._metrics

    def get_metrics(self) -> QueueLoadMetrics:
        return self._metrics

    def get_formatted_summary(self) -> str:
        m = self._metrics

        duration_str = self._format_duration(m.total_duration_seconds)
        size_str = f"{m.total_size_mb:.1f} MB"

        summary = f"📊 Cola: {m.total_items} items | "
        summary += f"⏱️ {duration_str} | "
        summary += f"💾 {size_str} | "
        summary += f"📺 {m.unique_channels} canales"

        if m.pending_count > 0:
            summary += f" | ⏳ {m.pending_count} pendientes"

        if m.estimated_minutes > 0:
            summary += f" | 🕐 ~{m.estimated_minutes}min"

        return summary

    def _format_duration(self, seconds: int) -> str:
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            mins = seconds // 60
            secs = seconds % 60
            return f"{mins}m {secs}s"
        else:
            hours = seconds // 3600
            mins = (seconds % 3600) // 60
            return f"{hours}h {mins}m"

    def check_capacity(
        self,
        available_space_mb: float,
        max_items: int = 500
    ) -> List[CapacityWarning]:
        warnings = []

        if self._metrics.total_size_mb > available_space_mb:
            exceeded = self._metrics.total_size_mb - available_space_mb
            warnings.append(CapacityWarning(
                warning_type="storage",
                message=f"Excedes espacio disponible por {exceeded:.1f} MB",
                severity="high",
                threshold_exceeded=exceeded
            ))

        if self._metrics.total_items > max_items:
            exceeded = self._metrics.total_items - max_items
            warnings.append(CapacityWarning(
                warning_type="item_count",
                message=f"Excede límite de {max_items} items por {exceeded}",
                severity="medium",
                threshold_exceeded=exceeded
            ))

        if self._metrics.estimated_minutes > 240:
            warnings.append(CapacityWarning(
                warning_type="time",
                message=f"Tiempo estimado > 4 horas ({self._metrics.estimated_minutes}min)",
                severity="low",
                threshold_exceeded=self._metrics.estimated_minutes
            ))

        return warnings

    def estimate_completion_time(self, download_speed_mbps: float = None) -> Optional[datetime]:
        speed = download_speed_mbps or self._avg_speed
        if speed <= 0 or self._metrics.total_size_mb <= 0:
            return None

        download_seconds = self._metrics.total_size_mb / speed
        processing_seconds = self._metrics.total_duration_seconds

        total_seconds = download_seconds + processing_seconds

        return datetime.now() + timedelta(seconds=total_seconds)

    def get_progress_percentage(self) -> float:
        total = self._metrics.processed_count + self._metrics.pending_count + self._metrics.failed_count
        if total == 0:
            return 0.0

        return (self._metrics.processed_count / total) * 100

    def get_history(self) -> List[QueueLoadMetrics]:
        return self._history.copy()


def create_queue_calculator(avg_speed: float = 2.5) -> QueueCalculator:
    """Factory function."""
    return QueueCalculator(avg_download_speed_mbps=avg_speed)