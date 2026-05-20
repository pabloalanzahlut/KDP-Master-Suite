"""
Pause IA - Pause Duration Recommender
=====================================
Módulo PA14: IA sugiere cuánto tiempo pausar basándose en histórico de rendimiento.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class DurationRecommendation:
    recommended_minutes: float
    reason: str
    confidence: float
    alternatives: List[str]


class PauseDurationRecommender:
    """Recomendador de duración de pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._history: List[Dict] = []

    def record_pause(self, duration_minutes: int, outcome: str):
        self._history.append({'duration': duration_minutes, 'outcome': outcome, 'timestamp': None})

    def recommend(self, current_context: Dict) -> DurationRecommendation:
        if self.ai_client and self.ai_client.is_available():
            return self._recommend_with_ai(current_context)
        return self._recommend_fallback(current_context)

    def _recommend_with_ai(self, context: Dict) -> DurationRecommendation:
        history_str = f"Historial: {len(self._history)} pausas"
        prompt = f"""Sugiere duración de pausa:

{history_str}
Contexto: {context}

Responde SOLO con JSON:
{{"recommended_min": X.X, "reason": "...", "confidence": X.X, "alternatives": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(prompt, "duration_recommender")
            if result.success:
                data = result.metadata
                return DurationRecommendation(
                    recommended_minutes=data.get('recommended_min', 5),
                    reason=data.get('reason', ''),
                    confidence=data.get('confidence', 0.5),
                    alternatives=data.get('alternatives', [])
                )
        except Exception as e:
            logger.warning(f"IA recommendation failed: {e}")

        return self._recommend_fallback(context)

    def _recommend_fallback(self, context: Dict) -> DurationRecommendation:
        # Basado en historial simple
        if self._history:
            avg_duration = sum(h['duration'] for h in self._history) / len(self._history)
            return DurationRecommendation(avg_duration, "Basado en historial", 0.7, ["5 min", "15 min", "30 min"])

        return DurationRecommendation(5, "Duración por defecto", 0.5, ["2 min", "5 min", "10 min"])


def get_pause_duration_recommender(ai_client=None) -> PauseDurationRecommender:
    return PauseDurationRecommender(ai_client)