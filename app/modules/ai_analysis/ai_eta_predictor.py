"""
AI Analysis - Módulo 56: AI Time Predictor (AI-ETA)
==================================================
La IA analiza el rendimiento histórico del hardware, el tamaño
de los videos y la latencia de red actual para dar un tiempo de
finalización exacto basado en probabilidad estadística.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import time
import logging
import statistics
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from datetime import datetime, timedelta
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ETAPrediction:
    estimated_minutes: float
    estimated_completion: str
    confidence_percent: float
    factors: List[str]
    is_realistic: bool


class AITimePredictor:
    """
    Predictor Inteligente de Tiempo de Finalización (AI-ETA)
    Predice tiempo exacto basado en análisis histórico y condiciones actuales.
    """

    AI_SYSTEM_PROMPT = """Eres un predictor de tiempo de procesamiento. Analiza:
1. Tamaño de videos
2. Velocidad histórica de descarga
3. Condiciones de red actuales
4. Número de items restantes

Estima el tiempo total en minutos. Responde SOLO con JSON: {"minutes": X, "confidence": 0-100, "factors": ["..."]}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client
        self._history: List[Dict[str, Any]] = []
        self._current_speed_mbps = 0.0

    def add_history_entry(self, duration_ms: int, items_count: int, bytes_processed: int) -> None:
        """Agrega una entrada al historial de rendimiento."""
        self._history.append({
            "timestamp": time.time(),
            "duration_ms": duration_ms,
            "items_count": items_count,
            "bytes_processed": bytes_processed,
            "speed_mbps": (bytes_processed * 8) / (duration_ms * 1000) if duration_ms > 0 else 0
        })

        if len(self._history) > 100:
            self._history = self._history[-100:]

    def set_current_speed(self, speed_mbps: float) -> None:
        """Establece la velocidad actual de red."""
        self._current_speed_mbps = speed_mbps

    def predict(
        self,
        remaining_items: int,
        avg_item_size_mb: float = 50.0,
        current_item_index: int = 0
    ) -> ETAPrediction:
        """
        Predice el tiempo de finalización.

        Args:
            remaining_items: Items restantes
            avg_item_size_mb: Tamaño promedio por item en MB
            current_item_index: Índice del item actual

        Returns:
            ETAPrediction
        """
        factors = []
        estimated_minutes = 0.0
        confidence = 50.0

        historical_speed = self._get_historical_speed()

        if historical_speed > 0:
            effective_speed = (historical_speed + self._current_speed_mbps) / 2
            total_mb = remaining_items * avg_item_size_mb
            estimated_minutes = total_mb / (effective_speed * 60)
            factors.append(f"Velocidad histórica: {historical_speed:.1f} Mbps")
            confidence = min(90, 50 + len(self._history) * 2)
        else:
            estimated_minutes = remaining_items * 0.5
            factors.append("Sin historial, usando estimación base")
            confidence = 30

        if self._current_speed_mbps < 5:
            estimated_minutes *= 1.5
            factors.append("Red lenta detectada (+50% tiempo)")
        elif self._current_speed_mbps > 50:
            estimated_minutes *= 0.8
            factors.append("Red rápida detectada (-20% tiempo)")

        if remaining_items > 50:
            estimated_minutes *= 1.1
            factors.append("Lote grande, posible degradación (+10%)")

        if self._ai and self._ai.is_available:
            ai_prediction = self._ai_predict(remaining_items, avg_item_size_mb, historical_speed)
            if ai_prediction:
                estimated_minutes = ai_prediction.get("minutes", estimated_minutes)
                confidence = ai_prediction.get("confidence", confidence)
                factors.extend(ai_prediction.get("factors", []))

        now = datetime.now()
        completion_time = now + timedelta(minutes=estimated_minutes)

        return ETAPrediction(
            estimated_minutes=round(estimated_minutes, 1),
            estimated_completion=completion_time.strftime("%H:%M:%S"),
            confidence_percent=round(confidence, 1),
            factors=factors,
            is_realistic=estimated_minutes < 480
        )

    def _get_historical_speed(self) -> float:
        """Obtiene la velocidad histórica promedio."""
        if not self._history:
            return 0.0

        speeds = [h["speed_mbps"] for h in self._history if h["speed_mbps"] > 0]
        if not speeds:
            return 0.0

        recent = speeds[-10:]
        return statistics.mean(recent)

    def _ai_predict(self, remaining: int, avg_size: float, hist_speed: float) -> Optional[Dict]:
        """Predicción usando IA."""
        try:
            import json
            context = (
                f"Remaining items: {remaining}, Avg size: {avg_size}MB, "
                f"Historical speed: {hist_speed:.1f} Mbps, Current speed: {self._current_speed_mbps:.1f} Mbps"
            )

            result = self._ai.analyze(
                text=context,
                task_type="time",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI prediction failed: {e}")

        return None

    def get_prediction_summary(self) -> Dict[str, Any]:
        """Obtiene un resumen de las capacidades de predicción."""
        return {
            "history_entries": len(self._history),
            "historical_speed_mbps": self._get_historical_speed(),
            "current_speed_mbps": self._current_speed_mbps,
            "ai_available": self._ai.is_available if self._ai else False
        }


def create_time_predictor(ai_client: Optional[OllamaAIClient] = None) -> AITimePredictor:
    """Factory function para crear el predictor."""
    return AITimePredictor(ai_client=ai_client)


__all__ = [
    'AITimePredictor',
    'ETAPrediction',
    'create_time_predictor'
]