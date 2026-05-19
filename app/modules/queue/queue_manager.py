"""
KDP MASTER - Queue Manager Wrapper
==================================
Wrapper unificado para todos los módulos de cola.
Integra: Filter, Calculator, Auditor, Exporter, Inverter, Templates,
         Conditional, Pagination, Sorter, Transaction.

Versión: 1.0.0
Fecha: 2026-05-19
"""

import logging
from typing import List, Dict, Any, Optional
from app.modules.queue import (
    QueueFilter, create_queue_filter,
    QueueCalculator, create_queue_calculator,
    QueueAuditor, create_queue_auditor,
    QueueExporter, create_queue_exporter,
    QueueInverter, create_queue_inverter,
    QueueTemplates, create_queue_templates,
    QueueConditional, create_queue_conditional,
    QueuePagination, create_queue_pagination,
    QueueSorter, create_queue_sorter,
    QueueTransaction, create_queue_transaction
)

logger = logging.getLogger(__name__)


class QueueManager:
    """
    Wrapper unificado para todos los módulos de cola.
    Proporciona una interfaz única para las operaciones de cola.
    """

    def __init__(self):
        self.filter = create_queue_filter()
        self.calculator = create_queue_calculator()
        self.auditor = create_queue_auditor()
        self.exporter = create_queue_exporter()
        self.inverter = create_queue_inverter()
        self.templates = create_queue_templates()
        self.conditional = create_queue_conditional()
        self.pagination = create_queue_pagination()
        self.sorter = create_queue_sorter()
        self.transaction = create_queue_transaction()

        self._items: List[Dict[str, Any]] = []
        logger.info("QueueManager initialized with all modules")

    def set_items(self, items: List[Dict[str, Any]]):
        self._items = list(items)
        self.pagination.initialize(len(items))
        first_page_items = items[:self.pagination._state.items_per_page]
        self.pagination.cache_page(1, first_page_items)
        logger.info(f"QueueManager items updated: {len(items)}")

    def get_items(self) -> List[Dict[str, Any]]:
        return self._items.copy()

    def get_page_items(self, page: int) -> Optional[List[Dict[str, Any]]]:
        self.pagination.set_page(page)
        return self.pagination.get_page(page)

    def get_current_page_items(self) -> List[Dict[str, Any]]:
        current = self.pagination.get_current_page()
        return self.pagination.get_page(current) or []

    def next_page(self) -> bool:
        return self.pagination.next_page()

    def prev_page(self) -> bool:
        return self.pagination.prev_page()

    def get_page_info(self) -> Dict[str, Any]:
        return self.pagination.get_pagination_info()

    def sort_by_field(self, field: str, order: str = "asc") -> List[Dict[str, Any]]:
        from queue_sorter import SortField, SortOrder
        sort_field = SortField(field)
        sort_order = SortOrder.ASCENDING if order == "asc" else SortOrder.DESCENDING
        return self.sorter.sort(self._items, sort_field, sort_order)

    def begin_transaction(self) -> str:
        return self.transaction.begin_transaction()

    def commit_transaction(self) -> bool:
        return self.transaction.commit_transaction()

    def rollback_transaction(self) -> bool:
        return self.transaction.rollback_transaction()

    def get_stats(self) -> Dict[str, Any]:
        return {
            "total_items": len(self._items),
            "pagination": self.get_page_info(),
            "transaction_active": self.transaction.is_transaction_active()
        }

    def export_to_json(self) -> str:
        return self.exporter.to_json(self._items)

    def export_to_csv(self) -> str:
        return self.exporter.to_csv(self._items)

    def get_filtered_items(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        return self.filter.apply_filters(self._items)

    def invert_selection(self, selected_indices: List[int]) -> List[int]:
        return self.inverter.invert_selection(selected_indices, len(self._items))

    def check_conditions(self, conditions: Dict[str, Any]) -> List[int]:
        return self.conditional.evaluate_conditions(self._items, conditions)


def create_queue_manager() -> QueueManager:
    """Factory function para crear instancia de QueueManager."""
    return QueueManager()