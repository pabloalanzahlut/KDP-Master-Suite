"""
DynamicPriorityController - Módulo 29
======================================
Controlador dinámico de prioridades post-eliminación.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class QueueItem:
    id: str
    priority: int
    estimated_time: float
    video_data: Dict[str, Any]


class DynamicPriorityController:
    """
    Controlador de prioridades dinámico.
    Recalcula prioridades y tiempos estimados tras eliminaciones.
    """

    PRIORITY_LOW = 1
    PRIORITY_MEDIUM = 5
    PRIORITY_HIGH = 9
    PRIORITY_CRITICAL = 10

    def __init__(self):
        self._last_recalculation: Optional[datetime] = None

    def recalculate_priorities(
        self,
        items: List[Dict[str, Any]],
        removed_ids: List[str]
    ) -> List[Dict[str, Any]]:
        """
        Recalcula prioridades después de eliminaciones.

        Args:
            items: Lista de items en cola
            removed_ids: IDs de items eliminados

        Returns:
            Lista de items con prioridades actualizadas
        """
        remaining = [item for item in items if item.get("id") not in removed_ids]

        if not remaining:
            return []

        total_estimated = sum(item.get("estimated_time", 0) for item in remaining)

        for i, item in enumerate(remaining):
            position = i + 1
            remaining_count = len(remaining)

            base_priority = item.get("priority", self.PRIORITY_MEDIUM)

            position_bonus = self._calculate_position_bonus(position, remaining_count)
            time_bonus = self._calculate_time_bonus(item.get("estimated_time", 0), total_estimated)

            new_priority = min(10, max(1, base_priority + position_bonus + time_bonus))
            item["priority"] = new_priority

            new_estimated_finish = self._estimate_finish_time(
                position, item.get("estimated_time", 0), remaining
            )
            item["estimated_finish"] = new_estimated_finish

        self._last_recalculation = datetime.now()
        logger.info(f"Recalculated priorities for {len(remaining)} items")

        return remaining

    def _calculate_position_bonus(self, position: int, total: int) -> int:
        """Calcula bonus por posición."""
        if position == 1:
            return 2
        elif position <= 3:
            return 1
        elif position > total * 0.8:
            return -1
        return 0

    def _calculate_time_bonus(self, item_time: float, total_time: float) -> int:
        """Calcula bonus por tiempo de procesamiento."""
        if total_time == 0:
            return 0

        ratio = item_time / total_time
        if ratio > 0.3:
            return -1
        elif ratio < 0.05:
            return 1
        return 0

    def _estimate_finish_time(
        self,
        position: int,
        item_time: float,
        remaining: List[Dict[str, Any]]
    ) -> float:
        """Estima tiempo de finalización."""
        time_before = sum(
            item.get("estimated_time", 0)
            for item in remaining[:position-1]
        )
        return time_before + item_time

    def get_queue_timeline(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Genera timeline de la cola.

        Args:
            items: Items en cola

        Returns:
            Lista con timeline actualizado
        """
        timeline = []
        cumulative_time = 0.0

        for i, item in enumerate(items):
            item_time = item.get("estimated_time", 0)
            start_time = cumulative_time
            cumulative_time += item_time

            timeline.append({
                "id": item.get("id"),
                "position": i + 1,
                "priority": item.get("priority", self.PRIORITY_MEDIUM),
                "start_time": start_time,
                "duration": item_time,
                "finish_time": cumulative_time
            })

        return timeline

    def suggest_reorder(
        self,
        items: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Sugiere reordenamiento óptimo de la cola.

        Args:
            items: Items actuales

        Returns:
            Lista reordenada
        """
        sorted_items = sorted(
            items,
            key=lambda x: (
                -(x.get("priority", self.PRIORITY_MEDIUM)),
                x.get("estimated_time", 0)
            )
        )

        logger.info(f"Suggested reorder: first={sorted_items[0].get('id') if sorted_items else 'none'}")
        return sorted_items

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas."""
        return {
            "last_recalculation": self._last_recalculation.isoformat() if self._last_recalculation else None,
            "controller_ready": True
        }


_singleton: Optional[DynamicPriorityController] = None


def get_dynamic_priority_controller() -> DynamicPriorityController:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = DynamicPriorityController()
    return _singleton