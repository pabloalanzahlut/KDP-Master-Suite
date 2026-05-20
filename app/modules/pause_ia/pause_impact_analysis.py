"""
Pause IA - Pause Impact Analysis
================================
Módulo PA13: IA calcula cómo afectará pausar ahora vs. en 10 minutos (métricas de eficiencia).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ImpactAnalysis:
    now_vs_later_diff_percent: float
    recommendation: str
    efficiency_impact: str
    confidence: float


class PauseImpactAnalyzer:
    """Analizador de impacto de pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def analyze(self, current_stats: Dict) -> ImpactAnalysis:
        if self.ai_client and self.ai_client.is_available():
            return self._analyze_with_ai(current_stats)
        return self._analyze_fallback(current_stats)

    def _analyze_with_ai(self, stats: Dict) -> ImpactAnalysis:
        prompt = f"""Compara impacto de pausar ahora vs en 10 min:

Stats: {stats}

Responde SOLO con JSON:
{{"diff_percent": X.X, "recommendation": "...", "impact": "positive/negative/neutral", "confidence": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "impact_analysis")
            if result.success:
                data = result.metadata
                return ImpactAnalysis(
                    now_vs_later_diff_percent=data.get('diff_percent', 0),
                    recommendation=data.get('recommendation', ''),
                    efficiency_impact=data.get('impact', 'neutral'),
                    confidence=data.get('confidence', 0.5)
                )
        except Exception as e:
            logger.warning(f"IA analysis failed: {e}")

        return self._analyze_fallback(stats)

    def _analyze_fallback(self, stats: Dict) -> ImpactAnalysis:
        buffer = stats.get('buffer_fill_percent', 0)

        if buffer > 80:
            return ImpactAnalysis(15, "Pausar ahora - buffer lleno", "positive", 0.8)

        return ImpactAnalysis(5, "Diferencia mínima, cualquier momento", "neutral", 0.6)


def get_pause_impact_analyzer(ai_client=None) -> PauseImpactAnalyzer:
    return PauseImpactAnalyzer(ai_client)