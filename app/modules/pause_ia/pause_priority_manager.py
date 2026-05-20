"""
Pause IA - Pause Priority Manager
=================================
Módulo PA18: IA reordena cola durante la pausa para optimizar siguiente batch.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
from typing import List, Dict
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class PriorityOrder:
    new_order: List[Dict]
    reason: str
    expected_improvement_percent: float


class PausePriorityManager:
    """Gestor de prioridades durante pausa."""

    def __init__(self, ai_client=None):
        self.ai_client = ai_client

    def reorder(self, queue: List[Dict], system_state: Dict) -> PriorityOrder:
        if self.ai_client and self.ai_client.is_available():
            return self._reorder_with_ai(queue, system_state)
        return self._reorder_fallback(queue, system_state)

    def _reorder_with_ai(self, queue: List[Dict], state: Dict) -> PriorityOrder:
        queue_str = "\n".join([f"- {v.get('title','')} [{v.get('priority',1)}]" for v in queue[:10]])
        prompt = f"""Reordena la cola para máxima eficiencia:

Cola actual:
{queue_str}

Estado sistema: {state}

Responde SOLO con JSON:
{{"new_order": [{{"video_id": "...", "reason": "..."}}], "reason": "...", "improvement": X.X}}"""

        try:
            result = self.ai_client.analyze(prompt, "priority_manager")
            if result.success:
                data = result.metadata
                return PriorityOrder(
                    new_order=data.get('new_order', queue),
                    reason=data.get('reason', ''),
                    expected_improvement_percent=data.get('improvement', 0)
                )
        except Exception as e:
            logger.warning(f"IA reorder failed: {e}")

        return self._reorder_fallback(queue, state)

    def _reorder_fallback(self, queue: List[Dict], state: Dict) -> PriorityOrder:
        # Ordenar por prioridad descendente
        reordered = sorted(queue, key=lambda x: x.get('priority', 1), reverse=True)

        return PriorityOrder(
            new_order=reordered,
            reason="Ordenado por prioridad descendente",
            expected_improvement_percent=15.0
        )


def get_pause_priority_manager(ai_client=None) -> PausePriorityManager:
    return PausePriorityManager(ai_client)