"""
AI Analysis - Módulo 59: Dynamic Concurrency Scaler
==================================================
Ollama monitorea la temperatura de la GPU/CPU y la presión de RAM
para decidir si aumenta de 4 a 16 workers o si reduce la marcha
para proteger la vida útil del hardware.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import psutil
from typing import Optional, Dict, Any
from dataclasses import dataclass
from app.modules.ai_analysis.ai_client import OllamaAIClient

logger = logging.getLogger(__name__)


@dataclass
class ConcurrencyRecommendation:
    current_workers: int
    recommended_workers: int
    reason: str
    cpu_percent: float
    memory_percent: float
    is_safe_to_increase: bool
    should_decrease: bool


class DynamicConcurrencyScaler:
    """
    Escalador Dinámico de Concurrencia
    Ajusta workers basado en condiciones del hardware.
    """

    MIN_WORKERS = 1
    MAX_WORKERS = 16
    DEFAULT_WORKERS = 4

    CPU_THRESHOLD_HIGH = 80
    CPU_THRESHOLD_LOW = 40
    MEMORY_THRESHOLD_HIGH = 85
    MEMORY_THRESHOLD_LOW = 60

    AI_SYSTEM_PROMPT = """Eres un optimizador de concurrencia. Analiza:
1. Uso de CPU
2. Uso de memoria RAM
3. Número actual de workers
4. Tareas en cola

Recomienda el número óptimo de workers (1-16). Responde SOLO con JSON: {"workers": X, "reason": "...", "safe_to_increase": true/false, "should_decrease": true/false}"""

    def __init__(self, ai_client: Optional[OllamaAIClient] = None):
        self._ai = ai_client
        self._current_workers = self.DEFAULT_WORKERS

    def analyze(self, current_workers: Optional[int] = None) -> ConcurrencyRecommendation:
        """
        Analiza condiciones del hardware y recomienda workers.

        Args:
            current_workers: Workers actuales (usa el interno si no se especifica)

        Returns:
            ConcurrencyRecommendation
        """
        workers = current_workers or self._current_workers
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent

        recommended = workers
        reason = "Condiciones estables"
        is_safe = True
        should_decrease = False

        if cpu_percent > self.CPU_THRESHOLD_HIGH:
            recommended = max(self.MIN_WORKERS, workers - 2)
            reason = f"CPU alta ({cpu_percent:.0f}%), reduciendo workers"
            should_decrease = True
            is_safe = False
        elif memory_percent > self.MEMORY_THRESHOLD_HIGH:
            recommended = max(self.MIN_WORKERS, workers - 1)
            reason = f"RAM alta ({memory_percent:.0f}%), reduciendo workers"
            should_decrease = True
            is_safe = False
        elif cpu_percent < self.CPU_THRESHOLD_LOW and memory_percent < self.MEMORY_THRESHOLD_LOW:
            recommended = min(self.MAX_WORKERS, workers + 2)
            reason = f"Recursos disponibles (CPU: {cpu_percent:.0f}%, RAM: {memory_percent:.0f}%), aumentando workers"
            is_safe = True

        if self._ai and self._ai.is_available:
            ai_result = self._ai_analyze(cpu_percent, memory_percent, workers)
            if ai_result:
                recommended = ai_result.get("workers", recommended)
                reason = ai_result.get("reason", reason)
                is_safe = ai_result.get("safe_to_increase", is_safe)
                should_decrease = ai_result.get("should_decrease", should_decrease)

        recommended = max(self.MIN_WORKERS, min(self.MAX_WORKERS, recommended))

        return ConcurrencyRecommendation(
            current_workers=workers,
            recommended_workers=recommended,
            reason=reason,
            cpu_percent=round(cpu_percent, 1),
            memory_percent=round(memory_percent, 1),
            is_safe_to_increase=is_safe,
            should_decrease=should_decrease
        )

    def apply_recommendation(self, callback=None) -> bool:
        """Aplica la recomendación de concurrencia."""
        recommendation = self.analyze()

        if recommendation.recommended_workers != recommendation.current_workers:
            self._current_workers = recommendation.recommended_workers
            if callback:
                callback(self._current_workers)
            logger.info(f"Concurrency adjusted to {self._current_workers} workers")
            return True

        return False

    def _ai_analyze(self, cpu: float, memory: float, workers: int) -> Optional[Dict]:
        """Análisis usando IA."""
        try:
            import json
            context = f"CPU: {cpu}%, Memory: {memory}%, Current workers: {workers}"

            result = self._ai.analyze(
                text=context,
                task_type="action",
                system_prompt=self.AI_SYSTEM_PROMPT
            )

            if result and result.success:
                content = result.content.strip()
                if content.startswith("```"):
                    content = content.split("\n", 1)[1].rsplit("```", 1)[0]
                return json.loads(content)
        except Exception as e:
            logger.warning(f"AI concurrency analysis failed: {e}")

        return None

    def get_system_status(self) -> Dict[str, Any]:
        """Obtiene el estado actual del sistema."""
        return {
            "cpu_percent": psutil.cpu_percent(interval=0.5),
            "memory_percent": psutil.virtual_memory().percent,
            "memory_available_mb": round(psutil.virtual_memory().available / (1024*1024), 1),
            "current_workers": self._current_workers,
            "cpu_count": psutil.cpu_count()
        }


def create_concurrency_scaler(ai_client: Optional[OllamaAIClient] = None) -> DynamicConcurrencyScaler:
    """Factory function para crear el escalador."""
    return DynamicConcurrencyScaler(ai_client=ai_client)


__all__ = [
    'DynamicConcurrencyScaler',
    'ConcurrencyRecommendation',
    'create_concurrency_scaler'
]