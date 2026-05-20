"""
Pause IA - Post-Pause Reprioritizer
====================================
Módulo PA3: Al reanudar, la IA escanea nuevamente los nichos KDP y sugiere 
reordenar la cola si han appeared tendencias más urgentes durante el tiempo de inactividad.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Optional, Dict, List
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ReprioritizationSuggestion:
    """Sugerencia de reordenamiento de cola."""
    should_reorder: bool
    new_order: List[str]  # Lista de video_ids en nuevo orden
    reasons: List[str]
    trends_detected: List[str]
    confidence: float


class PostPauseReprioritizer:
    """
    Re-priorizador post-pausa.
    Escanea tendencias y sugiere reordenar la cola al reanudar.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._last_trends: List[str] = []

    def analyze_and_suggest(self, current_queue: List[Dict], 
                          pause_duration_seconds: float) -> ReprioritizationSuggestion:
        """
        Analiza la cola y sugiere reordenamiento.

        Args:
            current_queue: Cola actual de descargas
            pause_duration_seconds: Duración de la pausa

        Returns:
            ReprioritizationSuggestion
        """
        if self.ai_client and self.ai_client.is_available():
            return self._analyze_with_ai(current_queue, pause_duration_seconds)
        return self._analyze_fallback(current_queue, pause_duration_seconds)

    def _analyze_with_ai(self, queue: List[Dict], pause_duration: float) -> ReprioritizationSuggestion:
        """Analiza usando Ollama."""
        queue_info = "\n".join([f"- {v.get('title', 'Unknown')[:50]} ({v.get('channel', '')})" 
                                for v in queue[:10]])

        prompt = f"""Analiza esta cola de descargas después de una pausa de {pause_duration/60:.1f} minutos:

{queue_info}

¿Hay videos que deberían moverse arriba por ser más relevantes o urgentes ahora?
Responde SOLO con JSON:
{{"should_reorder": true/false, "new_order_indices": [0, 3, 1, 2], "reasons": ["...", "..."], "trends": ["...", "..."], "confidence": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "reprioritize")
            if result.success:
                data = result.metadata
                # Convertir índices a video_ids
                indices = data.get('new_order_indices', [])
                new_order = [queue[i].get('video_id', f'id_{i}') for i in indices if i < len(queue)]

                return ReprioritizationSuggestion(
                    should_reorder=data.get('should_reorder', False),
                    new_order=new_order,
                    reasons=data.get('reasons', []),
                    trends_detected=data.get('trends', []),
                    confidence=data.get('confidence', 0.6)
                )
        except Exception as e:
            logger.warning(f"IA reprioritization failed: {e}")

        return self._analyze_fallback(queue, pause_duration)

    def _analyze_fallback(self, queue: List[Dict], pause_duration: float) -> ReprioritizationSuggestion:
        """Analiza usando heurísticas."""
        # Si la pausa fue muy corta, no hay cambios significativos
        if pause_duration < 300:  # < 5 minutos
            return ReprioritizationSuggestion(
                should_reorder=False,
                new_order=[v.get('video_id', '') for v in queue],
                reasons=["Pausa muy corta para cambios significativos"],
                trends_detected=[],
                confidence=0.9
            )

        # Si la pausa fue larga, detectar si hay videos "calientes"
        # (alta prioridad o marcada como urgente)
        urgent_videos = [v for v in queue if v.get('priority', 1) >= 5]

        if urgent_videos:
            return ReprioritizationSuggestion(
                should_reorder=True,
                new_order=[v.get('video_id', '') for v in queue],
                reasons=[f"{len(urgent_videos)} videos de alta prioridad detectados"],
                trends_detected=["Videos de alta prioridad en cola"],
                confidence=0.7
            )

        return ReprioritizationSuggestion(
            should_reorder=False,
            new_order=[v.get('video_id', '') for v in queue],
            reasons=["No se detectaron tendencias urgentes"],
            trends_detected=[],
            confidence=0.6
        )


def get_post_pause_reprioritizer(ai_client=None) -> PostPauseReprioritizer:
    return PostPauseReprioritizer(ai_client)