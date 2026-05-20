"""
Pause IA - Interruption Pattern Detector
========================================
Módulo PA8: La IA identifica si el usuario pausa frecuentemente contenidos 
específicos (ej. videos de larga duración), sugiriendo un ajuste automático en los filtros.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class PatternDetection:
    """Detección de patrón."""
    pattern_type: str
    frequency: float
    confidence: float
    suggested_adjustments: List[str]


class InterruptionPatternDetector:
    """
    Detector de patrones de interrupción.
    Identifica patrones de pausa por tipo de contenido.
    """

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._pause_history: List[Dict] = []
        self._content_patterns: Dict[str, int] = defaultdict(int)

    def record_pause(self, video_metadata: Dict):
        """Registra una pausa para análisis."""
        self._pause_history.append({
            'video_id': video_metadata.get('video_id'),
            'duration': video_metadata.get('duration', 0),
            'category': video_metadata.get('category', 'unknown'),
            'timestamp': video_metadata.get('timestamp')
        })

        # Contar patrones por categoría
        category = video_metadata.get('category', 'unknown')
        self._content_patterns[category] += 1

    def detect_patterns(self) -> List[PatternDetection]:
        """Detecta patrones de pausa."""
        if self.ai_client and self.ai_client.is_available():
            return self._detect_with_ai()
        return self._detect_fallback()

    def _detect_with_ai(self) -> List[PatternDetection]:
        """Detecta usando Ollama."""
        history = self._pause_history[-20:]
        history_str = "\n".join([f"- {h.get('category', 'unknown')}: {h.get('duration', 0)}s" for h in history])

        prompt = f"""Analiza patrones de pausa:

{history_str}

Responde SOLO con JSON:
{{"patterns": [{{"type": "long_videos/evening_pauses/frequent_stops", "frequency": X.X, "confidence": X.X, "adjustments": ["...", "..."]}}]}}"""

        try:
            result = self.ai_client.analyze(prompt, "pattern_detector")
            if result.success:
                patterns = result.metadata.get('patterns', [])
                return [
                    PatternDetection(
                        pattern_type=p.get('type', 'unknown'),
                        frequency=p.get('frequency', 0),
                        confidence=p.get('confidence', 0),
                        suggested_adjustments=p.get('adjustments', [])
                    )
                    for p in patterns
                ]
        except Exception as e:
            logger.warning(f"IA pattern detection failed: {e}")

        return self._detect_fallback()

    def _detect_fallback(self) -> List[PatternDetection]:
        """Detecta usando análisis estadístico simple."""
        patterns = []

        # Detectar si hay preferencia por videos cortos
        short_pauses = sum(1 for h in self._pause_history if h.get('duration', 0) < 600)  # < 10 min
        if short_pauses / max(len(self._pause_history), 1) > 0.6:
            patterns.append(PatternDetection(
                pattern_type="short_video_preference",
                frequency=short_pauses / max(len(self._pause_history), 1),
                confidence=0.7,
                suggested_adjustments=["Filtrar videos > 15 minutos", "Priorizar contenido corto"]
            ))

        # Detectar pausas frecuentes
        if len(self._pause_history) > 5:
            patterns.append(PatternDetection(
                pattern_type="frequent_pauses",
                frequency=len(self._pause_history) / 10,
                confidence=0.6,
                suggested_adjustments=["Reducir tamaño de lote", "Aumentar intervalos de pausa"]
            ))

        return patterns


def get_interruption_pattern_detector(ai_client=None) -> InterruptionPatternDetector:
    return InterruptionPatternDetector(ai_client)