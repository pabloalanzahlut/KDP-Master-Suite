"""
KDP MASTER - Queue Sorter (Módulo 9)
====================================
Reordenamiento de elementos en cola con botones Up/Down.
Soporta múltiples criterios de ordenación.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class SortOrder(Enum):
    ASCENDING = "asc"
    DESCENDING = "desc"


class SortField(Enum):
    DURATION = "duration"
    DATE = "date"
    CHANNEL = "channel"
    TITLE = "title"
    SIZE = "size"
    STATE = "state"
    PRIORITY = "priority"
    CUSTOM = "custom"


@dataclass
class SortCriteria:
    field: SortField
    order: SortOrder = SortOrder.ASCENDING


@dataclass
class QueueSorterState:
    current_order: Optional[SortCriteria] = None
    manual_order: List[str] = field(default_factory=list)
    sort_count: int = 0
    last_sort_time: Optional[datetime] = None


class QueueSorter:
    """
    Módulo 9: Reordenamiento con botones Up/Down.
    Soporta ordenación por múltiples criterios.
    """

    def __init__(self):
        self._state = QueueSorterState()
        self._sort_history: List[Dict[str, Any]] = []

    def sort(
        self,
        items: List[Dict[str, Any]],
        field: SortField,
        order: SortOrder = SortOrder.ASCENDING
    ) -> List[Dict[str, Any]]:
        if not items:
            return items

        criteria = SortCriteria(field=field, order=order)
        self._state.current_order = criteria
        self._state.sort_count += 1
        self._state.last_sort_time = datetime.now()

        sorted_items = self._apply_sort(items.copy(), field, order)

        self._sort_history.append({
            "timestamp": datetime.now(),
            "field": field.value,
            "order": order.value,
            "items_count": len(items)
        })

        logger.info(f"Sorted {len(items)} items by {field.value} ({order.value})")
        return sorted_items

    def _apply_sort(
        self,
        items: List[Dict[str, Any]],
        field: SortField,
        order: SortOrder
    ) -> List[Dict[str, Any]]:
        reverse = order == SortOrder.DESCENDING

        if field == SortField.DURATION:
            return sorted(items, key=lambda x: x.get("duration", 0), reverse=reverse)

        elif field == SortField.DATE:
            return sorted(
                items,
                key=lambda x: x.get("date", ""),
                reverse=reverse
            )

        elif field == SortField.CHANNEL:
            return sorted(
                items,
                key=lambda x: x.get("channel", "").lower(),
                reverse=reverse
            )

        elif field == SortField.TITLE:
            return sorted(
                items,
                key=lambda x: x.get("title", "").lower(),
                reverse=reverse
            )

        elif field == SortField.SIZE:
            return sorted(items, key=lambda x: x.get("size", 0), reverse=reverse)

        elif field == SortField.STATE:
            return sorted(
                items,
                key=lambda x: x.get("state", "").lower(),
                reverse=reverse
            )

        elif field == SortField.PRIORITY:
            return sorted(items, key=lambda x: x.get("priority", 0), reverse=reverse)

        elif field == SortField.CUSTOM:
            return self._sort_by_manual_order(items)

        return items

    def _sort_by_manual_order(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not self._state.manual_order:
            return items

        order_map = {item_id: idx for idx, item_id in enumerate(self._state.manual_order)}

        def get_order(item: Dict[str, Any]) -> int:
            item_id = item.get("id", item.get("url", ""))
            return order_map.get(item_id, len(self._state.manual_order))

        return sorted(items, key=get_order)

    def move_up(self, items: List[Dict[str, Any]], index: int) -> Optional[List[Dict[str, Any]]]:
        if index <= 0 or index >= len(items):
            return None

        items_copy = items.copy()
        items_copy[index], items_copy[index - 1] = items_copy[index - 1], items_copy[index]
        logger.debug(f"Moved item at index {index} up to {index - 1}")
        return items_copy

    def move_down(self, items: List[Dict[str, Any]], index: int) -> Optional[List[Dict[str, Any]]]:
        if index < 0 or index >= len(items) - 1:
            return None

        items_copy = items.copy()
        items_copy[index], items_copy[index + 1] = items_copy[index + 1], items_copy[index]
        logger.debug(f"Moved item at index {index} down to {index + 1}")
        return items_copy

    def move_to_top(self, items: List[Dict[str, Any]], index: int) -> Optional[List[Dict[str, Any]]]:
        if index <= 0 or index >= len(items):
            return None

        items_copy = items.copy()
        item = items_copy.pop(index)
        items_copy.insert(0, item)
        logger.debug(f"Moved item at index {index} to top")
        return items_copy

    def move_to_bottom(self, items: List[Dict[str, Any]], index: int) -> Optional[List[Dict[str, Any]]]:
        if index < 0 or index >= len(items) - 1:
            return None

        items_copy = items.copy()
        item = items_copy.pop(index)
        items_copy.append(item)
        logger.debug(f"Moved item at index {index} to bottom")
        return items_copy

    def set_manual_order(self, item_ids: List[str]) -> None:
        self._state.manual_order = item_ids.copy()
        logger.info(f"Manual order set with {len(item_ids)} items")

    def get_current_order(self) -> Optional[Dict[str, str]]:
        if self._state.current_order:
            return {
                "field": self._state.current_order.field.value,
                "order": self._state.current_order.order.value
            }
        return None

    def get_sort_count(self) -> int:
        return self._state.sort_count

    def get_history(self) -> List[Dict[str, Any]]:
        return self._sort_history.copy()

    def sort_by_duration_asc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.DURATION, SortOrder.ASCENDING)

    def sort_by_duration_desc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.DURATION, SortOrder.DESCENDING)

    def sort_by_date_asc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.DATE, SortOrder.ASCENDING)

    def sort_by_date_desc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.DATE, SortOrder.DESCENDING)

    def sort_by_channel_asc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.CHANNEL, SortOrder.ASCENDING)

    def sort_by_channel_desc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.CHANNEL, SortOrder.DESCENDING)

    def sort_by_title_asc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.TITLE, SortOrder.ASCENDING)

    def sort_by_title_desc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.TITLE, SortOrder.DESCENDING)

    def sort_by_size_asc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.SIZE, SortOrder.ASCENDING)

    def sort_by_size_desc(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return self.sort(items, SortField.SIZE, SortOrder.DESCENDING)

    def invert_order(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return items[::-1]

    def reset_order(self) -> None:
        self._state.current_order = None
        self._state.manual_order.clear()
        logger.info("Sort order reset")


def create_queue_sorter() -> QueueSorter:
    """Factory function para crear instancia de QueueSorter."""
    return QueueSorter()