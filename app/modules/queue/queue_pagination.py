"""
KDP MASTER - Queue Pagination (Módulo 8)
=======================================
Gestión multi-página para colas con más de 500 elementos.
Carga incremental de 50 items por página para rendimiento óptimo.

Versión: 1.0.0
Fecha: 2026-05-17
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class PageInfo:
    page_number: int
    items_count: int
    total_items: int
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class QueuePaginationState:
    current_page: int = 1
    items_per_page: int = 50
    total_pages: int = 0
    total_items: int = 0
    loaded_pages: List[int] = field(default_factory=list)


class QueuePagination:
    """
    Módulo 8: Gestión multi-página (>500 items).
    Carga incremental para mantener UI fluida.
    """

    DEFAULT_ITEMS_PER_PAGE = 50
    MAX_ITEMS_PER_PAGE = 100
    MIN_ITEMS_PER_PAGE = 10

    def __init__(self, items_per_page: int = DEFAULT_ITEMS_PER_PAGE):
        self._state = QueuePaginationState()
        self._state.items_per_page = min(
            max(items_per_page, self.MIN_ITEMS_PER_PAGE),
            self.MAX_ITEMS_PER_PAGE
        )
        self._cached_pages: Dict[int, List[Dict[str, Any]]] = {}
        self._page_access_history: List[PageInfo] = []

    def initialize(self, total_items: int) -> None:
        self._state.total_items = total_items
        self._state.total_pages = max(1, (total_items + self._state.items_per_page - 1) // self._state.items_per_page)
        self._cached_pages.clear()
        logger.info(f"Pagination initialized: {total_items} items, {self._state.total_pages} pages")

    def get_current_page(self) -> int:
        return self._state.current_page

    def set_page(self, page: int) -> bool:
        if page < 1 or page > self._state.total_pages:
            logger.warning(f"Invalid page request: {page}")
            return False

        self._state.current_page = page
        logger.info(f"Page changed to: {page}")
        return True

    def next_page(self) -> bool:
        if self._state.current_page >= self._state.total_pages:
            return False
        return self.set_page(self._state.current_page + 1)

    def prev_page(self) -> bool:
        if self._state.current_page <= 1:
            return False
        return self.set_page(self._state.current_page - 1)

    def first_page(self) -> bool:
        return self.set_page(1)

    def last_page(self) -> bool:
        return self.set_page(self._state.total_pages)

    def go_to_page(self, page: int) -> bool:
        return self.set_page(page)

    def cache_page(self, page_number: int, items: List[Dict[str, Any]]) -> None:
        self._cached_pages[page_number] = items
        if page_number not in self._state.loaded_pages:
            self._state.loaded_pages.append(page_number)

        self._page_access_history.append(PageInfo(
            page_number=page_number,
            items_count=len(items),
            total_items=self._state.total_items
        ))

        logger.debug(f"Page {page_number} cached with {len(items)} items")

    def get_page(self, page_number: int) -> Optional[List[Dict[str, Any]]]:
        if page_number in self._cached_pages:
            return self._cached_pages[page_number]
        return None

    def is_page_cached(self, page_number: int) -> bool:
        return page_number in self._cached_pages

    def get_page_range(self, start_page: int, end_page: int) -> List[int]:
        return [p for p in range(start_page, end_page + 1) if 1 <= p <= self._state.total_pages]

    def preload_pages(self, current_page: int, preload_count: int = 2) -> List[int]:
        start = max(1, current_page - preload_count)
        end = min(self._state.total_pages, current_page + preload_count)
        pages_to_load = []

        for page in range(start, end + 1):
            if not self.is_page_cached(page):
                pages_to_load.append(page)

        return pages_to_load

    def get_pagination_info(self) -> Dict[str, Any]:
        return {
            "current_page": self._state.current_page,
            "total_pages": self._state.total_pages,
            "total_items": self._state.total_items,
            "items_per_page": self._state.items_per_page,
            "has_next": self._state.current_page < self._state.total_pages,
            "has_prev": self._state.current_page > 1,
            "loaded_pages_count": len(self._state.loaded_pages),
            "cached_pages": self._state.loaded_pages.copy()
        }

    def get_page_bounds(self, page_number: int) -> tuple:
        start_index = (page_number - 1) * self._state.items_per_page
        end_index = min(start_index + self._state.items_per_page, self._state.total_items)
        return (start_index, end_index)

    def get_items_for_page(
        self,
        all_items: List[Dict[str, Any]],
        page_number: int
    ) -> List[Dict[str, Any]]:
        start, end = self.get_page_bounds(page_number)
        return all_items[start:end]

    def set_items_per_page(self, count: int) -> bool:
        new_count = min(max(count, self.MIN_ITEMS_PER_PAGE), self.MAX_ITEMS_PER_PAGE)
        if new_count != self._state.items_per_page:
            self._state.items_per_page = new_count
            self._state.total_pages = max(1, (self._state.total_items + new_count - 1) // new_count)
            self._state.current_page = 1
            self._cached_pages.clear()
            logger.info(f"Items per page changed to: {new_count}")
            return True
        return False

    def get_page_access_history(self) -> List[Dict[str, Any]]:
        return [
            {
                "page": p.page_number,
                "items": p.items_count,
                "total": p.total_items,
                "timestamp": p.timestamp.isoformat()
            }
            for p in self._page_access_history
        ]

    def clear_cache(self) -> None:
        self._cached_pages.clear()
        self._state.loaded_pages.clear()
        logger.info("Pagination cache cleared")

    def get_statistics(self) -> Dict[str, Any]:
        return {
            "total_items": self._state.total_items,
            "total_pages": self._state.total_pages,
            "cached_pages": len(self._cached_pages),
            "memory_usage_estimate_kb": sum(
                len(items) * 200 for items in self._cached_pages.values()
            )
        }


def create_queue_pagination(items_per_page: int = 50) -> QueuePagination:
    """Factory function para crear instancia de QueuePagination."""
    return QueuePagination(items_per_page=items_per_page)