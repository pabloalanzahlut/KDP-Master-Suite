"""
Pause IA - Pause Usage Pattern Analyzer
=======================================
Módulo PA19: IA genera insights sobre por qué y cuándo el usuario pausa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class UsagePatternInsight:
    insights: List[str]
    primary_pattern: str
    recommendations: List[str]
    confidence: float


class PauseUsagePatternAnalyzer:
    """Analizador de patrones de uso de pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._pause_log: List[Dict] = []

    def record_pause(self, pause_data: Dict):
        self._pause_log.append(pause_data)

    def analyze(self) -> UsagePatternInsight:
        if self.ai_client and self.ai_client.is_available() and len(self._pause_log) >= 5:
            return self._analyze_with_ai()
        return self._analyze_fallback()

    def _analyze_with_ai(self) -> UsagePatternInsight:
        log_str = "\n".join([str(p) for p in self._pause_log[-20:]])
        prompt = f"""Analiza patrones de uso de pausa:

{log_str}

Responde SOLO con JSON:
{{"insights": ["...", "..."], "primary_pattern": "...", "recommendations": ["...", "..."], "confidence": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "usage_pattern")
            if result.success:
                data = result.metadata
                return UsagePatternInsight(
                    insights=data.get('insights', []),
                    primary_pattern=data.get('primary_pattern', 'unknown'),
                    recommendations=data.get('recommendations', []),
                    confidence=data.get('confidence', 0.5)
                )
        except Exception as e:
            logger.warning(f"IA analysis failed: {e}")

        return self._analyze_fallback()

    def _analyze_fallback(self) -> UsagePatternInsight:
        # Análisis estadístico simple
        by_hour = defaultdict(int)
        by_reason = defaultdict(int)

        for p in self._pause_log:
            by_hour[p.get('hour', 0)] += 1
            by_reason[p.get('reason', 'unknown')] += 1

        insights = []
        if by_hour:
            peak_hour = max(by_hour.items(), key=lambda x: x[1])[0]
            insights.append(f"Pausas más frecuentes a las {peak_hour}:00")

        if by_reason:
            top_reason = max(by_reason.items(), key=lambda x: x[1])[0]
            insights.append(f"Razón principal: {top_reason}")

        return UsagePatternInsight(
            insights=insights,
            primary_pattern="time_based" if by_hour else "manual",
            recommendations=["Monitorear horarios pico", "Ajustar schedule"],
            confidence=0.6
        )


def get_pause_usage_pattern_analyzer(ai_client=None) -> PauseUsagePatternAnalyzer:
    return PauseUsagePatternAnalyzer(ai_client)