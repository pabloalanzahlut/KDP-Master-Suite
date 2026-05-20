"""
Pause IA - Pause Moment Optimizer
=================================
Módulo PA12: IA sugiere el mejor momento para pausar según 
carga del sistema y prioridades.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import Dict, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class MomentOptimization:
    optimal_time_seconds: float
    reason: str
    system_impact: str
    priority_match: float


class PauseMomentOptimizer:
    """Optimizador de momento de pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def optimize(self, system_load: Dict, queue_priorities: List[int]) -> MomentOptimization:
        if self.ai_client and self.ai_client.is_available():
            return self._optimize_with_ai(system_load, queue_priorities)
        return self._optimize_fallback(system_load, queue_priorities)

    def _optimize_with_ai(self, load: Dict, priorities: List[int]) -> MomentOptimization:
        prompt = f"""Optimiza el momento de pausa:

Carga sistema: CPU {load.get('cpu', 0)}%, RAM {load.get('ram', 0)}%
Prioridades cola: {prioridades}

Responde SOLO con JSON:
{{"optimal_seconds": X, "reason": "...", "impact": "low/medium/high", "priority_match": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "moment_optimizer")
            if result.success:
                data = result.metadata
                return MomentOptimization(
                    optimal_time_seconds=data.get('optimal_seconds', 0),
                    reason=data.get('reason', ''),
                    system_impact=data.get('impact', 'low'),
                    priority_match=data.get('priority_match', 0.5)
                )
        except Exception as e:
            logger.warning(f"IA optimization failed: {e}")

        return self._optimize_fallback(load, priorities)

    def _optimize_fallback(self, load: Dict, priorities: List[int]) -> MomentOptimization:
        cpu = load.get('cpu', 0)
        ram = load.get('ram', 0)

        if cpu > 80 or ram > 85:
            return MomentOptimization(0, "Pausar ahora - recursos altos", "high", 0.9)

        if priorities and max(priorities) > 3:
            return MomentOptimization(5, "Terminar alta prioridad primero", "medium", 0.7)

        return MomentOptimization(10, "Momento óptimo según carga", "low", 0.6)


def get_pause_moment_optimizer(ai_client=None) -> PauseMomentOptimizer:
    return PauseMomentOptimizer(ai_client)