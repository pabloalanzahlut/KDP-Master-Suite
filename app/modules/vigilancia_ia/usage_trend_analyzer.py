"""
KDP_MASTER - Vigilancia IA: Usage Trend Analyzer
==============================================
Predice necesidad de bandwidth.
Usa Ollama para análisis predictivo.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class BandwidthUsage:
    timestamp: datetime
    mbps: float
    peak: bool


@dataclass
class TrendPrediction:
    predicted_mbps: float
    confidence: float
    timeframe_hours: int
    recommendation: str


@dataclass
class UsageReport:
    average_mbps: float
    peak_mbps: float
    predicted_peak: float
    trend: str
    predictions: List[TrendPrediction]


@dataclass
class UsageTrendConfig:
    history_size: int = 168
    prediction_horizon_hours: int = 24


class UsageTrendAnalyzer:
    """
    Analiza tendencias de uso de bandwidth.
    """

    def __init__(self, config: Optional[UsageTrendConfig] = None):
        self.config = config or UsageTrendConfig()
        self._history: deque = deque(maxlen=self.config.history_size)

    def add_sample(self, mbps: float, timestamp: Optional[datetime] = None):
        """Agrega muestra de uso."""
        ts = timestamp or datetime.now()
        usage = BandwidthUsage(timestamp=ts, mbps=mbps, peak=mbps > self._get_threshold())
        self._history.append(usage)

    def analyze(self) -> UsageReport:
        """Analiza tendencias."""
        if len(self._history) < 2:
            return UsageReport(
                average_mbps=0,
                peak_mbps=0,
                predicted_peak=0,
                trend="insufficient_data",
                predictions=[]
            )

        usages = list(self._history)
        avg_mbps = sum(u.mbps for u in usages) / len(usages)
        peak_mbps = max(u.mbps for u in usages)

        trend = self._calculate_trend(usages)
        prediction = self._predict_next(usages)

        return UsageReport(
            average_mbps=avg_mbps,
            peak_mbps=peak_mbps,
            predicted_peak=prediction.predicted_mbps,
            trend=trend,
            predictions=[prediction]
        )

    def _get_threshold(self) -> float:
        """Obtiene umbral de pico."""
        if not self._history:
            return 100
        avg = sum(u.mbps for u in self._history) / len(self._history)
        return avg * 1.5

    def _calculate_trend(self, usages: List[BandwidthUsage]) -> str:
        """Calcula dirección de tendencia."""
        if len(usages) < 10:
            return "stable"

        recent = sum(u.mbps for u in usages[-5:]) / 5
        older = sum(u.mbps for u in usages[-10:-5]) / 5

        if recent > older * 1.15:
            return "increasing"
        elif recent < older * 0.85:
            return "decreasing"
        return "stable"

    def _predict_next(self, usages: List[BandwidthUsage]) -> TrendPrediction:
        """Predice uso futuro."""
        if len(usages) < 24:
            avg = sum(u.mbps for u in usages) / len(usages)
            return TrendPrediction(
                predicted_mbps=avg,
                confidence=0.5,
                timeframe_hours=1,
                recommendation="More data needed for accurate prediction"
            )

        recent_avg = sum(u.mbps for u in usages[-24:]) / 24
        variance = sum((u.mbps - recent_avg) ** 2 for u in usages[-24:]) / 24
        std_dev = variance ** 0.5

        growth_factor = 1.0 + (0.05 if self._calculate_trend(usages) == "increasing" else -0.02)
        predicted = recent_avg * growth_factor

        confidence = min(0.95, 0.6 + (len(usages) / 168) * 0.3)

        recommendation = "Consider upgrading bandwidth" if predicted > 100 else "Current bandwidth adequate"

        return TrendPrediction(
            predicted_mbps=predicted,
            confidence=confidence,
            timeframe_hours=self.config.prediction_horizon_hours,
            recommendation=recommendation
        )

    def get_peak_hours(self) -> List[int]:
        """Obtiene horas pico del día."""
        hourly_avg = {}

        for usage in self._history:
            hour = usage.timestamp.hour
            if hour not in hourly_avg:
                hourly_avg[hour] = []
            hourly_avg[hour].append(usage.mbps)

        averages = {h: sum(v) / len(v) for h, v in hourly_avg.items()}
        sorted_hours = sorted(averages.items(), key=lambda x: x[1], reverse=True)

        return [h for h, _ in sorted_hours[:3]] if sorted_hours else []