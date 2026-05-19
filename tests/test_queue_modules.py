"""
Test Suite para Queue Modules - Módulos 8-10
============================================
Tests para validar los módulos de paginación, ordenamiento y transacción.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestQueuePagination(unittest.TestCase):
    """Tests para Módulo 8: QueuePagination"""

    def test_pagination_creation(self):
        """Test de creación del paginador."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(50)
        self.assertIsNotNone(paginator)
        info = paginator.get_pagination_info()
        self.assertEqual(info["items_per_page"], 50)

    def test_initialize(self):
        """Test de inicialización."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(10)
        paginator.initialize(25)
        info = paginator.get_pagination_info()
        self.assertEqual(info["total_items"], 25)
        self.assertEqual(info["total_pages"], 3)

    def test_page_navigation(self):
        """Test de navegación entre páginas."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(5)
        paginator.initialize(12)

        self.assertTrue(paginator.next_page())
        self.assertEqual(paginator.get_current_page(), 2)

        self.assertTrue(paginator.prev_page())
        self.assertEqual(paginator.get_current_page(), 1)

    def test_first_last_page(self):
        """Test de primera y última página."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(5)
        paginator.initialize(25)

        result = paginator.set_page(3)
        self.assertTrue(result)
        self.assertEqual(paginator.get_current_page(), 3)

        result = paginator.set_page(1)
        self.assertTrue(result)
        self.assertEqual(paginator.get_current_page(), 1)

    def test_cache_page(self):
        """Test de caché de páginas."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(5)
        paginator.initialize(10)

        items = [{"url": f"url_{i}"} for i in range(5)]
        paginator.cache_page(1, items)

        self.assertTrue(paginator.is_page_cached(1))
        cached = paginator.get_page(1)
        self.assertEqual(len(cached), 5)

    def test_pagination_info(self):
        """Test de información de paginación."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(10)
        paginator.initialize(25)

        info = paginator.get_pagination_info()
        self.assertEqual(info["current_page"], 1)
        self.assertEqual(info["total_pages"], 3)
        self.assertTrue(info["has_next"])
        self.assertFalse(info["has_prev"])

    def test_preload_pages(self):
        """Test de pre-carga de páginas."""
        from app.modules.queue.queue_pagination import QueuePagination
        paginator = QueuePagination(5)
        paginator.initialize(30)

        pages = paginator.preload_pages(2, preload_count=2)
        self.assertIn(1, pages)
        self.assertIn(2, pages)
        self.assertIn(3, pages)
        self.assertEqual(len(pages), 3)


class TestQueueSorter(unittest.TestCase):
    """Tests para Módulo 9: QueueSorter"""

    def test_sorter_creation(self):
        """Test de creación del ordenador."""
        from app.modules.queue.queue_sorter import QueueSorter
        sorter = QueueSorter()
        self.assertIsNotNone(sorter)

    def test_sort_by_duration(self):
        """Test de ordenamiento por duración."""
        from app.modules.queue.queue_sorter import QueueSorter, SortField, SortOrder
        sorter = QueueSorter()

        items = [
            {"title": "A", "duration": 300},
            {"title": "B", "duration": 120},
            {"title": "C", "duration": 600}
        ]
        sorted_items = sorter.sort(items, SortField.DURATION, SortOrder.ASCENDING)
        self.assertEqual(sorted_items[0]["duration"], 120)
        self.assertEqual(sorted_items[2]["duration"], 600)

    def test_sort_by_title(self):
        """Test de ordenamiento por título."""
        from app.modules.queue.queue_sorter import QueueSorter, SortField, SortOrder
        sorter = QueueSorter()

        items = [{"title": "C"}, {"title": "A"}, {"title": "B"}]
        sorted_items = sorter.sort(items, SortField.TITLE, SortOrder.ASCENDING)
        self.assertEqual(sorted_items[0]["title"], "A")
        self.assertEqual(sorted_items[2]["title"], "C")

    def test_sort_by_channel(self):
        """Test de ordenamiento por canal."""
        from app.modules.queue.queue_sorter import QueueSorter, SortField, SortOrder
        sorter = QueueSorter()

        items = [{"channel": "Z Channel"}, {"channel": "A Channel"}, {"channel": "M Channel"}]
        sorted_items = sorter.sort(items, SortField.CHANNEL, SortOrder.ASCENDING)
        self.assertEqual(sorted_items[0]["channel"], "A Channel")

    def test_sort_order_descending(self):
        """Test de ordenamiento descendente."""
        from app.modules.queue.queue_sorter import QueueSorter, SortField, SortOrder
        sorter = QueueSorter()

        items = [{"title": "A"}, {"title": "B"}, {"title": "C"}]
        sorted_items = sorter.sort(items, SortField.TITLE, SortOrder.DESCENDING)
        self.assertEqual(sorted_items[0]["title"], "C")

    def test_sort_history_tracking(self):
        """Test de seguimiento de historial de ordenamiento."""
        from app.modules.queue.queue_sorter import QueueSorter, SortField, SortOrder
        sorter = QueueSorter()

        items = [{"title": "A"}, {"title": "B"}]
        sorter.sort(items, SortField.TITLE, SortOrder.ASCENDING)

        self.assertEqual(sorter._state.sort_count, 1)
        self.assertIsNotNone(sorter._state.last_sort_time)


class TestQueueTransaction(unittest.TestCase):
    """Tests para Módulo 10: QueueTransaction"""

    def test_transaction_creation(self):
        """Test de creación del gestor de transacciones."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        self.assertIsNotNone(txn)
        self.assertFalse(txn.is_transaction_active())

    def test_set_items(self):
        """Test de establecer items."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": f"url_{i}"} for i in range(5)]
        txn.set_items(items)
        self.assertEqual(len(txn.get_items()), 5)

    def test_begin_transaction(self):
        """Test de iniciar transacción."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": "url_1"}]
        txn.set_items(items)

        txn_id = txn.begin_transaction()
        self.assertIsNotNone(txn_id)
        self.assertTrue(txn.is_transaction_active())

    def test_commit_transaction(self):
        """Test de confirmar transacción."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": "url_1"}]
        txn.set_items(items)

        txn.begin_transaction()
        result = txn.commit_transaction()
        self.assertTrue(result)
        self.assertFalse(txn.is_transaction_active())

    def test_rollback_transaction(self):
        """Test de revertir transacción."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": "url_1"}]
        txn.set_items(items)

        txn.begin_transaction()
        result = txn.rollback_transaction()
        self.assertTrue(result)
        self.assertFalse(txn.is_transaction_active())

    def test_get_transaction_history(self):
        """Test de historial de transacciones."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": "url_1"}]
        txn.set_items(items)

        txn.begin_transaction()
        txn.commit_transaction()

        history = txn.get_transaction_history()
        self.assertEqual(len(history), 1)

    def test_get_state(self):
        """Test de obtener estado."""
        from app.modules.queue.queue_transaction import QueueTransaction
        txn = QueueTransaction()
        items = [{"url": "url_1"}]
        txn.set_items(items)

        state = txn.get_state()
        self.assertIn("active_transaction", state)
        self.assertIn("transaction_count", state)
        self.assertIn("successful_commits", state)


class TestQueueManager(unittest.TestCase):
    """Tests para QueueManager wrapper"""

    def test_manager_creation(self):
        """Test de creación del gestor unificado."""
        from app.modules.queue.queue_manager import create_queue_manager
        manager = create_queue_manager()
        self.assertIsNotNone(manager)
        self.assertIsNotNone(manager.filter)
        self.assertIsNotNone(manager.pagination)
        self.assertIsNotNone(manager.sorter)
        self.assertIsNotNone(manager.transaction)

    def test_set_items(self):
        """Test de establecer items."""
        from app.modules.queue.queue_manager import create_queue_manager
        manager = create_queue_manager()
        items = [{"url": f"url_{i}", "title": f"Title {i}"} for i in range(10)]
        manager.set_items(items)
        self.assertEqual(len(manager.get_items()), 10)

    def test_pagination_integration(self):
        """Test de integración de paginación."""
        from app.modules.queue.queue_manager import create_queue_manager
        manager = create_queue_manager()
        items = [{"url": f"url_{i}"} for i in range(12)]
        manager.set_items(items)

        info = manager.pagination.get_pagination_info()
        self.assertEqual(info["total_items"], 12)
        self.assertGreater(info["total_pages"], 0)


if __name__ == "__main__":
    unittest.main()