"""
Pause IA - Roadmap Impact Estimator
===================================
Módulo PA7: IA que calcula el retraso proyectado en la entrega de la 
base de conocimiento total basándose en la duración de la pausa.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ImpactEstimate:
    """Estimación de impacto en roadmap."""
    delay_minutes: float
    new_completion_date: str
    affected_videos: int
    priority_impact: str
    recovery_suggestions: List[str]


class RoadmapImpactEstimator:
    """
    Estimador de impacto en roadmap.
    Calcula retraso en entrega de KB basado en pausa.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._target_completion = None

    def estimate(self, pause_duration_minutes: int, kb_progress: Dict) -> ImpactEstimate:
        """
        Estima el impacto de la pausa en el roadmap.

        Args:
            pause_duration_minutes: Duración de la pausa
            kb_progress: Progreso de KB {total_videos, completed, pending, avg_time_per_video}

        Returns:
            ImpactEstimate
        """
        if self.ai_client and self.ai_client.is_available():
            return self._estimate_with_ai(pause_duration_minutes, kb_progress)
        return self._estimate_fallback(pause_duration_minutes, kb_progress)

    def _estimate_with_ai(self, duration: int, progress: Dict) -> ImpactEstimate:
        """Estima usando Ollama."""
        prompt = f"""Calcula el impacto en el roadmap:

Pausa: {duration} minutos
KB Progress: {progress.get('completed', 0)}/{progress.get('total_videos', 0)} videos completados
Tiempo promedio por video: {progress.get('avg_time_per_video', 5)} minutos

Responde SOLO con JSON:
{{"delay_min": X, "new_completion": "YYYY-MM-DD HH:MM", "affected": N, "priority_impact": "low/medium/high", "recovery": ["...", "..."]}}"""

        try:
            result = self.ai_client.analyze(prompt, "roadmap_impact")
            if result.success:
                data = result.metadata
                return ImpactEstimate(
                    delay_minutes=data.get('delay_min', duration),
                    new_completion_date=data.get('new_completion', ''),
                    affected_videos=data.get('affected', 0),
                    priority_impact=data.get('priority_impact', 'low'),
                    recovery_suggestions=data.get('recovery', [])
                )
        except Exception as e:
            logger.warning(f"IA impact estimation failed: {e}")

        return self._estimate_fallback(duration, progress)

    def _estimate_fallback(self, duration: int, progress: Dict) -> ImpactEstimate:
        """Estima usando cálculos simples."""
        total = progress.get('total_videos', 0)
        completed = progress.get('completed', 0)
        pending = total - completed
        avg_time = progress.get('avg_time_per_video', 5)

        # Calcular delay basado en tiempo perdido
        # Asumir que durante la pausa se podrían haber hecho X videos
        potential_videos = duration / avg_time if avg_time > 0 else 0

        return ImpactEstimate(
            delay_minutes=min(duration, pending * avg_time),
            new_completion_date="",
            affected_videos=int(min(potential_videos, pending)),
            priority_impact="medium" if duration > 30 else "low",
            recovery_suggestions=[
                "Aumentar velocidad de descarga al reanudar",
                "Procesar videos de alta prioridad primero"
            ]
        )


def get_roadmap_impact_estimator(ai_client=None) -> RoadmapImpactEstimator:
    return RoadmapImpactEstimator(ai_client)