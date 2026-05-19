"""
KDP MASTER - Queue Filter (Módulo 1)
=====================================
Filtrado multi-criterio para cola de descargas.
Filtra por: duración, canal, fecha, formato, estado.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class FilterOperator(Enum):
    EQUALS = "equals"
    CONTAINS = "contains"
    GREATER_THAN = ">"
    LESS_THAN = "<"
    BETWEEN = "between"
    IN = "in"


class DurationUnit(Enum):
    SECONDS = "seconds"
    MINUTES = "minutes"
    HOURS = "hours"


@dataclass
class FilterCriteria:
    field: str
    operator: FilterOperator
    value: Any
    unit: Optional[DurationUnit] = None


@dataclass
class QueueFilterState:
    active_filters: List[FilterCriteria] = field(default_factory=list)
    filter_count: int = 0
    last_filter_time: Optional[datetime] = None


class QueueFilter:
    """
    Módulo 1: Filtrado avanzado multi-criterio.
    Filtra elementos de la cola según criterios configurables.
    """

    SUPPORTED_FIELDS = [
        "duration",
        "channel",
        "date",
        "format",
        "state",
        "title",
        "size",
        "category"
    ]

    def __init__(self):
        self._state = QueueFilterState()
        self._history: List[Dict[str, Any]] = []

    def add_filter(
        self,
        field: str,
        operator: FilterOperator,
        value: Any,
        unit: Optional[DurationUnit] = None
    ) -> bool:
        if field not in self.SUPPORTED_FIELDS:
            logger.warning(f"Field '{field}' not supported for filtering")
            return False

        criteria = FilterCriteria(
            field=field,
            operator=operator,
            value=value,
            unit=unit
        )

        self._state.active_filters.append(criteria)
        self._state.filter_count += 1
        self._state.last_filter_time = datetime.now()

        logger.info(f"Filter added: {field} {operator.value} {value}")
        return True

    def remove_filter(self, field: str, operator: FilterOperator, value: Any) -> bool:
        for i, f in enumerate(self._state.active_filters):
            if f.field == field and f.operator == operator and f.value == value:
                self._state.active_filters.pop(i)
                logger.info(f"Filter removed: {field}")
                return True
        return False

    def clear_filters(self):
        count = len(self._state.active_filters)
        self._state.active_filters.clear()
        logger.info(f"Cleared {count} filters")

    def apply_filters(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if not self._state.active_filters:
            return items

        filtered = items

        for criteria in self._state.active_filters:
            filtered = self._apply_single_filter(filtered, criteria)

        self._history.append({
            "timestamp": datetime.now(),
            "filters_applied": len(self._state.active_filters),
            "input_count": len(items),
            "output_count": len(filtered)
        })

        logger.info(f"Filtered {len(items)} -> {len(filtered)} items")
        return filtered

    def _apply_single_filter(
        self,
        items: List[Dict[str, Any]],
        criteria: FilterCriteria
    ) -> List[Dict[str, Any]]:
        field_value = criteria.value

        if criteria.operator == FilterOperator.EQUALS:
            return [item for item in items if item.get(criteria.field) == field_value]

        elif criteria.operator == FilterOperator.CONTAINS:
            item_value = str(item.get(criteria.field, "")).lower()
            search_value = str(field_value).lower()
            return [item for item in items if search_value in item_value]

        elif criteria.operator == FilterOperator.GREATER_THAN:
            return self._compare_numeric(items, criteria, lambda x, y: x > y)

        elif criteria.operator == FilterOperator.LESS_THAN:
            return self._compare_numeric(items, criteria, lambda x, y: x < y)

        elif criteria.operator == FilterOperator.BETWEEN:
            return self._between_numeric(items, criteria)

        elif criteria.operator == FilterOperator.IN:
            return [item for item in items if item.get(criteria.field) in field_value]

        return items

    def _compare_numeric(
        self,
        items: List[Dict[str, Any]],
        criteria: FilterCriteria,
        compare_fn: Callable[[Any, Any], bool]
    ) -> List[Dict[str, Any]]:
        value = self._normalize_duration(criteria.value, criteria.unit)
        result = []

        for item in items:
            item_value = item.get(criteria.field, 0)
            if item_value is not None:
                item_value = self._normalize_duration(item_value, criteria.unit)
                if compare_fn(item_value, value):
                    result.append(item)

        return result

    def _between_numeric(
        self,
        items: List[Dict[str, Any]],
        criteria: FilterCriteria
    ) -> List[Dict[str, Any]]:
        if not isinstance(criteria.value, (list, tuple)) or len(criteria.value) != 2:
            return items

        min_val, max_val = criteria.value

        result = []
        for item in items:
            item_value = item.get(criteria.field, 0)
            if item_value is not None and min_val <= item_value <= max_val:
                result.append(item)

        return result

    def _normalize_duration(self, value: Any, unit: Optional[DurationUnit]) -> float:
        if unit == DurationUnit.MINUTES:
            return float(value) * 60
        elif unit == DurationUnit.HOURS:
            return float(value) * 3600
        return float(value)

    def get_active_filters(self) -> List[Dict[str, str]]:
        return [
            {
                "field": f.field,
                "operator": f.operator.value,
                "value": str(f.value)
            }
            for f in self._state.active_filters
        ]

    def get_filter_count(self) -> int:
        return self._state.filter_count

    def get_history(self) -> List[Dict[str, Any]]:
        return self._history.copy()

    def filter_by_duration(
        self,
        items: List[Dict[str, Any]],
        min_seconds: Optional[int] = None,
        max_seconds: Optional[int] = None,
        unit: DurationUnit = DurationUnit.SECONDS
    ) -> List[Dict[str, Any]]:
        if min_seconds is not None:
            self.add_filter("duration", FilterOperator.GREATER_THAN, min_seconds, unit)
        if max_seconds is not None:
            self.add_filter("duration", FilterOperator.LESS_THAN, max_seconds, unit)

        return self.apply_filters(items)

    def filter_by_channel(
        self,
        items: List[Dict[str, Any]],
        channels: List[str]
    ) -> List[Dict[str, Any]]:
        self.add_filter("channel", FilterOperator.IN, channels)
        return self.apply_filters(items)

    def filter_by_title_contains(
        self,
        items: List[Dict[str, Any]],
        search_term: str
    ) -> List[Dict[str, Any]]:
        self.add_filter("title", FilterOperator.CONTAINS, search_term)
        return self.apply_filters(items)

    def filter_by_state(
        self,
        items: List[Dict[str, Any]],
        states: List[str]
    ) -> List[Dict[str, Any]]:
        self.add_filter("state", FilterOperator.IN, states)
        return self.apply_filters(items)

    def filter_by_category(
        self,
        items: List[Dict[str, Any]],
        categories: List[str]
    ) -> List[Dict[str, Any]]:
        self.add_filter("category", FilterOperator.IN, categories)
        return self.apply_filters(items)


def create_queue_filter() -> QueueFilter:
    """Factory function para crear instancia de QueueFilter."""
    return QueueFilter()