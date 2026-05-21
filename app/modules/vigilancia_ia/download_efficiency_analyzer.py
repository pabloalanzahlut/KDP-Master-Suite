"""
KDP_MASTER - Vigilancia IA: Download Efficiency Analyzer
========================================================
Mide texto útil vs tiempo de descarga.
Usa Ollama para análisis de calidad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


@dataclass
class DownloadMetrics:
    url: str
    duration_seconds: float
    bytes_downloaded: int
    useful_bytes: int
    retries: int
    timestamp: datetime


@dataclass
class EfficiencyScore:
    score: float
    utilization_percent: float
    quality_rating: str
    recommendations: List[str]


@dataclass
class EfficiencyConfig:
    min_useful_ratio: float = 0.3
    max_download_time_seconds: float = 30.0


class DownloadEfficiencyAnalyzer:
    """
    Analiza eficiencia de descargas.
    """

    def __init__(self, config: Optional[EfficiencyConfig] = None):
        self.config = config or EfficiencyConfig()
        self._history: List[DownloadMetrics] = []

    def analyze(self, metrics: DownloadMetrics) -> EfficiencyScore:
        """Analiza eficiencia de una descarga."""
        if metrics.bytes_downloaded == 0:
            return EfficiencyScore(
                score=0.0,
                utilization_percent=0.0,
                quality_rating="FAIL",
                recommendations=["No data downloaded"]
            )

        utilization = (metrics.useful_bytes / metrics.bytes_downloaded) * 100

        base_score = utilization
        if metrics.retries > 0:
            base_score *= (1 - (metrics.retries * 0.1))

        if metrics.duration_seconds > self.config.max_download_time_seconds:
            base_score *= 0.8

        score = min(100, max(0, base_score))

        rating = "EXCELLENT" if score >= 90 else "GOOD" if score >= 70 else "FAIR" if score >= 50 else "POOR"

        recommendations = []
        if utilization < 50:
            recommendations.append("Consider filtering useless content")
        if metrics.retries > 2:
            recommendations.append("Investigate network stability")
        if metrics.duration_seconds > 20:
            recommendations.append("Optimize connection settings")

        return EfficiencyScore(
            score=score,
            utilization_percent=utilization,
            quality_rating=rating,
            recommendations=recommendations
        )

    def get_average_efficiency(self, last_n: int = 50) -> float:
        """Obtiene eficiencia promedio."""
        recent = self._history[-last_n:] if len(self._history) > last_n else self._history

        if not recent:
            return 0.0

        total_utilization = sum(
            (m.useful_bytes / max(1, m.bytes_downloaded)) * 100
            for m in recent
        )

        return total_utilization / len(recent)

    def get_trend(self) -> str:
        """Analiza tendencia de eficiencia."""
        if len(self._history) < 10:
            return "insufficient_data"

        recent = self._history[-5:]
        older = self._history[-10:-5]

        recent_avg = sum(m.useful_bytes / max(1, m.bytes_downloaded) for m in recent) / len(recent)
        older_avg = sum(m.useful_bytes / max(1, m.bytes_downloaded) for m in older) / len(older)

        if recent_avg > older_avg * 1.1:
            return "improving"
        elif recent_avg < older_avg * 0.9:
            return "declining"
        return "stable"

    def add_metrics(self, metrics: DownloadMetrics):
        """Agrega métricas a historial."""
        self._history.append(metrics)
        if len(self._history) > 1000:
            self._history = self._history[-500:]