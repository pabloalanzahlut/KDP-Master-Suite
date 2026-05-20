"""
Pause IA - Anomaly Pause Detector
=================================
Módulo PA15: IA identifica si el usuario pausa frecuentemente en 
ciertos tipos de contenido (posible problema).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AnomalyDetection:
    is_anomaly: bool
    anomaly_type: str
    description: str
    confidence: float
    suggested_action: str


class AnomalyPauseDetector:
    """Detector de pausas anómalas."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._pause_by_category: Dict[str, int] = {}

    def record_pause(self, category: str):
        self._pause_by_category[category] = self._pause_by_category.get(category, 0) + 1

    def detect(self, content_type: str, video_duration: int) -> AnomalyDetection:
        if self.ai_client and self.ai_client.is_available():
            return self._detect_with_ai(content_type, video_duration)
        return self._detect_fallback(content_type, video_duration)

    def _detect_with_ai(self, ctype: str, duration: int) -> AnomalyDetection:
        prompt = f"""Analiza si esta pausa es anómala:

Tipo contenido: {ctype}
Duración: {duration} minutos
Historial por tipo: {self._pause_by_category}

Responde SOLO con JSON:
{{"is_anomaly": true/false, "type": "...", "description": "...", "confidence": X.X, "action": "..."}}"""

        try:
            result = self.ai_client.analyze(prompt, "anomaly_detector")
            if result.success:
                data = result.metadata
                return AnomalyDetection(
                    is_anomaly=data.get('is_anomaly', False),
                    anomaly_type=data.get('type', ''),
                    description=data.get('description', ''),
                    confidence=data.get('confidence', 0.5),
                    suggested_action=data.get('action', '')
                )
        except Exception as e:
            logger.warning(f"IA detection failed: {e}")

        return self._detect_fallback(ctype, duration)

    def _detect_fallback(self, ctype: str, duration: int) -> AnomalyDetection:
        category_pauses = self._pause_by_category.get(ctype, 0)
        total_pauses = sum(self._pause_by_category.values())

        if total_pauses > 5 and category_pauses / total_pauses > 0.5:
            return AnomalyDetection(True, "frequent_category", f"50%+ pausas en {ctype}", 0.8, "Revisar filtros")

        if duration > 60 and category_pauses > 3:
            return AnomalyDetection(True, "long_video_pattern", "Pausas frecuentes en videos largos", 0.7, "Ajustar timeout")

        return AnomalyDetection(False, "none", "Patrón normal", 0.6, "Ninguna")


def get_anomaly_pause_detector(ai_client=None) -> AnomalyPauseDetector:
    return AnomalyPauseDetector(ai_client)