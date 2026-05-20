"""
Pause IA - Optimal Pause Predictor
===================================
Módulo PA1: La IA analiza el buffer de descarga y decide esperar unos milisegundos 
para completar un bloque lógico de datos antes de pausar físicamente.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import time
from typing import Optional, Dict, List, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PausePrediction:
    """Predicción de momento óptimo de pausa."""
    should_pause: bool
    optimal_delay_ms: float
    reason: str
    confidence: float
    block_completion_percent: float


class OptimalPausePredictor:
    """
    Predictor de momento óptimo de pausa.
    Analiza el buffer de descarga para determinar el mejor momento para pausar.
    """

    BLOCK_SIZE_THRESHOLD = 1024 * 1024  # 1MB blocks
    MIN_CONFIDENCE = 0.5

    def __init__(self, ai_client=None):
        self.ai_client = ai_client
        self._history: List[Dict] = []

    def predict(self, buffer_stats: Dict, current_download_rate: float) -> PausePrediction:
        """
        Predice si es el momento óptimo para pausar.

        Args:
            buffer_stats: Estadísticas del buffer {size, chunks, last_chunk_size}
            current_download_rate: Velocidad de descarga actual en bytes/s

        Returns:
            PausePrediction con decisión y parámetros
        """
        if self.ai_client and self.ai_client.is_available():
            return self._predict_with_ai(buffer_stats, current_download_rate)
        return self._predict_fallback(buffer_stats, current_download_rate)

    def _predict_with_ai(self, buffer_stats: Dict, current_download_rate: float) -> PausePrediction:
        """Predice usando Ollama."""
        prompt = f"""Analiza el estado de descarga y determina si es buen momento para pausar.

Estado del buffer:
- Tamaño total buffer: {buffer_stats.get('size', 0)} bytes
- Número de chunks: {buffer_stats.get('chunks', 0)}
- Último chunk: {buffer_stats.get('last_chunk_size', 0)} bytes
- Velocidad de descarga: {current_download_rate} bytes/s

Responde SOLO con JSON:
{{"should_pause": true/false, "optimal_delay_ms": X, "reason": "...", "confidence": X.X, "block_completion": X}}"""

        try:
            result = self.ai_client.analyze(prompt, "pause_predictor")
            if result.success:
                data = result.metadata
                return PausePrediction(
                    should_pause=data.get('should_pause', False),
                    optimal_delay_ms=data.get('optimal_delay_ms', 0),
                    reason=data.get('reason', 'Predicción IA'),
                    confidence=data.get('confidence', 0.7),
                    block_completion_percent=data.get('block_completion', 0)
                )
        except Exception as e:
            logger.warning(f"IA prediction failed: {e}")

        return self._predict_fallback(buffer_stats, current_download_rate)

    def _predict_fallback(self, buffer_stats: Dict, current_download_rate: float) -> PausePrediction:
        """Predice usando heurísticas."""
        buffer_size = buffer_stats.get('size', 0)
        last_chunk = buffer_stats.get('last_chunk_size', 0)

        # Si el último chunk está cerca del threshold, esperar a completarlo
        if last_chunk > 0 and last_chunk < self.BLOCK_SIZE_THRESHOLD:
            remaining = self.BLOCK_SIZE_THRESHOLD - last_chunk
            delay_ms = (remaining / current_download_rate * 1000) if current_download_rate > 0 else 0

            return PausePrediction(
                should_pause=True,
                optimal_delay_ms=min(delay_ms, 5000),
                reason=f"Completar chunk: {last_chunk}/{self.BLOCK_SIZE_THRESHOLD} bytes",
                confidence=0.8,
                block_completion_percent=(last_chunk / self.BLOCK_SIZE_THRESHOLD) * 100
            )

        # Si buffer está vacío o muy pequeño, pausar inmediatamente
        if buffer_size < self.BLOCK_SIZE_THRESHOLD * 0.5:
            return PausePrediction(
                should_pause=True,
                optimal_delay_ms=0,
                reason="Buffer casi vacío, pausa segura",
                confidence=0.9,
                block_completion_percent=100
            )

        # En cualquier otro caso, no pausar
        return PausePrediction(
            should_pause=False,
            optimal_delay_ms=0,
            reason="Buffer en buen estado, continuar descarga",
            confidence=0.6,
            block_completion_percent=0
        )

    def record_prediction(self, prediction: PausePrediction, actual_action: str):
        """Registra predicción para aprendizaje."""
        self._history.append({
            'prediction': prediction,
            'action': actual_action,
            'timestamp': time.time()
        })

    def get_stats(self) -> Dict:
        return {
            'total_predictions': len(self._history),
            'pause_decisions': sum(1 for p in self._history if p['prediction'].should_pause)
        }


def get_optimal_pause_predictor(ai_client=None) -> OptimalPausePredictor:
    return OptimalPausePredictor(ai_client)