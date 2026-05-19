"""
KDP MASTER - Queue Inverter (Módulo 5)
======================================
Inversión de selección atómica.
Invierte la selección actual de la cola atómicamente.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Set, Dict, Any, Tuple
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class InversionResult:
    previous_selected: int
    new_selected: int
    timestamp: str
    total_items: int


class QueueInverter:
    """
    Módulo 5: Inversión de selección atómica.
    Invierte el estado de selección de todos los items.
    """

    def __init__(self):
        self._inversion_history: List[InversionResult] = []

    def invert_selection(
        self,
        selected_indices: Set[int],
        total_items: int
    ) -> InversionResult:
        previous_count = len(selected_indices)
        
        new_selected = set()
        for i in range(total_items):
            if i not in selected_indices:
                new_selected.add(i)
        
        new_count = len(new_selected)
        
        result = InversionResult(
            previous_selected=previous_count,
            new_selected=new_count,
            timestamp=datetime.now().isoformat(),
            total_items=total_items
        )
        
        self._inversion_history.append(result)
        
        logger.info(
            f"Inverted selection: {previous_count} -> {new_count} "
            f"(total: {total_items})"
        )
        
        return result

    def invert_selection_items(
        self,
        selected_items: List[Any],
        all_items: List[Any]
    ) -> Tuple[List[Any], List[Any]]:
        selected_set = set(selected_items)
        
        new_selected = []
        new_unselected = []
        
        for item in all_items:
            if item in selected_set:
                new_unselected.append(item)
            else:
                new_selected.append(item)
        
        return new_selected, new_unselected

    def invert_by_ids(
        self,
        selected_ids: Set[str],
        all_ids: List[str]
    ) -> Set[str]:
        all_set = set(all_ids)
        
        new_selected = all_set - selected_ids
        
        logger.info(
            f"Inverted {len(selected_ids)} -> {len(new_selected)} "
            f"(total: {len(all_ids)})"
        )
        
        return new_selected

    def invert_range(
        self,
        start: int,
        end: int,
        total_items: int
    ) -> Set[int]:
        selected = set(range(start, end + 1))
        
        inverted = set()
        for i in range(total_items):
            if i not in selected:
                inverted.add(i)
        
        logger.info(f"Inverted range [{start}, {end}]: {len(selected)} -> {len(inverted)}")
        
        return inverted

    def get_history(self) -> List[InversionResult]:
        return self._inversion_history.copy()

    def get_last_inversion(self) -> InversionResult:
        if self._inversion_history:
            return self._inversion_history[-1]
        return InversionResult(0, 0, "", 0)

    def clear_history(self):
        self._inversion_history.clear()
        logger.info("Inversion history cleared")


def create_queue_inverter() -> QueueInverter:
    """Factory function."""
    return QueueInverter()