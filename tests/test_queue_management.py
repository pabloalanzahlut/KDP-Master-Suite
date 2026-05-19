"""
Test Suite para Queue Management Modules - Módulos 21-30
==========================================================
Tests para validar módulos SIN IA de gestión de cola.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestUndoRedoManager(unittest.TestCase):
    """Tests para Módulo 21: UndoRedoManager"""

    def test_manager_creation(self):
        """Test de creación del gestor."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager()
        self.assertIsNotNone(manager)
        self.assertEqual(manager.max_stack, 50)

    def test_record_action(self):
        """Test de registro de acción."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager(max_stack=10)
        action_id = manager.record_action(
            action_type="remove",
            video_id="video_123",
            video_data={"title": "Test Video"}
        )
        self.assertIsNotNone(action_id)
        self.assertTrue(manager.can_undo())

    def test_undo(self):
        """Test de deshacer."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager()
        manager.record_action("remove", "video_1", {"title": "Video 1"})
        action = manager.undo()
        self.assertIsNotNone(action)
        self.assertTrue(manager.can_redo())

    def test_redo(self):
        """Test de rehacer."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager()
        manager.record_action("remove", "video_1", {"title": "Video 1"})
        manager.undo()
        action = manager.redo()
        self.assertIsNotNone(action)

    def test_stack_limit(self):
        """Test de límite del stack."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager(max_stack=3)
        for i in range(5):
            manager.record_action("remove", f"video_{i}", {"title": f"Video {i}"})
        self.assertEqual(manager.get_undo_count(), 3)

    def test_get_stats(self):
        """Test de estadísticas."""
        from app.modules.queue_management import UndoRedoManager
        manager = UndoRedoManager()
        stats = manager.get_stats()
        self.assertIn("undo_count", stats)
        self.assertIn("redo_count", stats)


class TestProcessProtection(unittest.TestCase):
    """Tests para Módulo 22: ProcessProtection"""

    def test_protection_creation(self):
        """Test de creación."""
        from app.modules.queue_management import ProcessProtection
        protection = ProcessProtection()
        self.assertIsNotNone(protection)

    def test_register_process(self):
        """Test de registro de proceso."""
        from app.modules.queue_management import ProcessProtection, ProcessState
        protection = ProcessProtection()
        protection.register_process("video_123", ProcessState.DOWNLOADING)
        self.assertFalse(protection.can_remove("video_123")[0])

    def test_can_remove_idle(self):
        """Test de允许移除 proceso idle."""
        from app.modules.queue_management import ProcessProtection, ProcessState
        protection = ProcessProtection()
        protection.register_process("video_123", ProcessState.IDLE)
        can_remove, reason = protection.can_remove("video_123")
        self.assertTrue(can_remove)

    def test_release_process(self):
        """Test de liberación de proceso."""
        from app.modules.queue_management import ProcessProtection, ProcessState
        protection = ProcessProtection()
        protection.register_process("video_123", ProcessState.DOWNLOADING)
        protection.release_process("video_123")
        self.assertTrue(protection.can_remove("video_123")[0])

    def test_get_blocked_videos(self):
        """Test de obtener videos bloqueados."""
        from app.modules.queue_management import ProcessProtection, ProcessState
        protection = ProcessProtection()
        protection.register_process("video_1", ProcessState.DOWNLOADING)
        protection.register_process("video_2", ProcessState.MULTIPLEXING)
        protection.register_process("video_3", ProcessState.IDLE)
        blocked = protection.get_blocked_videos()
        self.assertEqual(len(blocked), 2)


class TestRemovalAuditLogger(unittest.TestCase):
    """Tests para Módulo 23: RemovalAuditLogger"""

    def test_logger_creation(self):
        """Test de creación."""
        from app.modules.queue_management import RemovalAuditLogger
        logger = RemovalAuditLogger()
        self.assertIsNotNone(logger)

    def test_log_removal(self):
        """Test de registro de eliminación."""
        from app.modules.queue_management import RemovalAuditLogger
        logger = RemovalAuditLogger()
        audit_id = logger.log_removal(
            video_id="video_123",
            video_title="Test Video",
            user_id="user_1",
            reason="duplicate",
            category="tech",
            video_state="completed"
        )
        self.assertIsNotNone(audit_id)
        self.assertTrue(audit_id.startswith("REM-"))

    def test_get_audit_entry(self):
        """Test de obtener entrada."""
        from app.modules.queue_management import RemovalAuditLogger
        logger = RemovalAuditLogger()
        audit_id = logger.log_removal(
            video_id="video_456",
            video_title="Another Video",
            user_id="user_1",
            reason="user_request",
            category="legal",
            video_state="pending"
        )
        entry = logger.get_audit_entry(audit_id)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["video_id"], "video_456")

    def test_get_statistics(self):
        """Test de estadísticas."""
        import tempfile
        import os
        from app.modules.queue_management import RemovalAuditLogger
        
        # Create a temporary directory for audit logs
        with tempfile.TemporaryDirectory() as temp_dir:
            audit_dir = os.path.join(temp_dir, "audit")
            logger = RemovalAuditLogger(audit_dir)
            logger.log_removal("v1", "Title 1", "u1", "reason1", "cat1", "pending")
            logger.log_removal("v2", "Title 2", "u1", "reason2", "cat2", "pending")
            stats = logger.get_statistics()
            self.assertEqual(stats["total_removals"], 2)


class TestPatternBulkRemover(unittest.TestCase):
    """Tests para Módulo 25: PatternBulkRemover"""

    def test_remover_creation(self):
        """Test de creación."""
        from app.modules.queue_management import PatternBulkRemover
        remover = PatternBulkRemover()
        self.assertIsNotNone(remover)

    def test_match_exact(self):
        """Test de coincidencia exacta."""
        from app.modules.queue_management import PatternBulkRemover, MatchType
        remover = PatternBulkRemover()
        item = {"url": "https://youtube.com/watch?v=abc123"}
        pattern = remover.build_pattern("url", MatchType.CONTAINS, "abc123")
        self.assertTrue(remover.match_item(item, pattern))

    def test_filter_by_status(self):
        """Test de filtrado por estado."""
        from app.modules.queue_management import PatternBulkRemover
        remover = PatternBulkRemover()
        items = [
            {"id": "1", "status": "failed"},
            {"id": "2", "status": "completed"},
            {"id": "3", "status": "failed"}
        ]
        to_remove, to_keep = remover.remove_by_status(items, "failed")
        self.assertEqual(len(to_remove), 2)
        self.assertEqual(len(to_keep), 1)

    def test_regex_pattern(self):
        """Test de patrón regex."""
        from app.modules.queue_management import PatternBulkRemover
        remover = PatternBulkRemover()
        items = [
            {"url": "https://youtube.com/watch?v=abc123"},
            {"url": "https://youtube.com/watch?v=xyz789"}
        ]
        to_remove, to_keep = remover.remove_by_url_pattern(items, r"abc\d+", regex=True)
        self.assertEqual(len(to_remove), 1)


class TestRecycleBinManager(unittest.TestCase):
    """Tests para Módulo 28: RecycleBinManager"""

    def test_bin_creation(self):
        """Test de creación."""
        from app.modules.queue_management import RecycleBinManager
        bin_manager = RecycleBinManager(expiration_hours=24)
        self.assertIsNotNone(bin_manager)
        self.assertEqual(bin_manager.expiration_hours, 24)

    def test_add_item(self):
        """Test de añadir item."""
        from app.modules.queue_management import RecycleBinManager
        bin_manager = RecycleBinManager(expiration_hours=24)
        item_id = bin_manager.add("video_123", {"title": "Test Video"})
        self.assertIsNotNone(item_id)

    def test_restore_item(self):
        """Test de restaurar item."""
        from app.modules.queue_management import RecycleBinManager
        bin_manager = RecycleBinManager(expiration_hours=24)
        item_id = bin_manager.add("video_123", {"title": "Test Video"})
        restored = bin_manager.restore(item_id)
        self.assertIsNotNone(restored)
        self.assertEqual(restored["title"], "Test Video")

    def test_get_stats(self):
        """Test de estadísticas."""
        import tempfile
        import os
        from app.modules.queue_management import RecycleBinManager
        
        # Create a temporary directory for storage
        with tempfile.TemporaryDirectory() as temp_dir:
            storage_dir = os.path.join(temp_dir, "recycle_bin")
            bin_manager = RecycleBinManager(storage_dir, expiration_hours=24)
            bin_manager.add("v1", {"title": "Video 1"})
            bin_manager.add("v2", {"title": "Video 2"})
            stats = bin_manager.get_stats()
            self.assertEqual(stats["total_items"], 2)


class TestDynamicPriorityController(unittest.TestCase):
    """Tests para Módulo 29: DynamicPriorityController"""

    def test_controller_creation(self):
        """Test de creación."""
        from app.modules.queue_management import DynamicPriorityController
        controller = DynamicPriorityController()
        self.assertIsNotNone(controller)

    def test_recalculate_priorities(self):
        """Test de recalcular prioridades."""
        from app.modules.queue_management import DynamicPriorityController
        controller = DynamicPriorityController()
        items = [
            {"id": "1", "priority": 5, "estimated_time": 100},
            {"id": "2", "priority": 3, "estimated_time": 50},
            {"id": "3", "priority": 7, "estimated_time": 200}
        ]
        result = controller.recalculate_priorities(items, ["2"])
        self.assertEqual(len(result), 2)

    def test_suggest_reorder(self):
        """Test de sugerencia de reordenamiento."""
        from app.modules.queue_management import DynamicPriorityController
        controller = DynamicPriorityController()
        items = [
            {"id": "1", "priority": 3, "estimated_time": 100},
            {"id": "2", "priority": 8, "estimated_time": 50}
        ]
        reordered = controller.suggest_reorder(items)
        self.assertEqual(reordered[0]["id"], "2")


class TestSystemResourceReleaser(unittest.TestCase):
    """Tests para Módulo 30: SystemResourceReleaser"""

    def test_releaser_creation(self):
        """Test de creación."""
        from app.modules.queue_management import SystemResourceReleaser
        releaser = SystemResourceReleaser()
        self.assertIsNotNone(releaser)

    def test_release_resources(self):
        """Test de liberación de recursos."""
        from app.modules.queue_management import SystemResourceReleaser
        releaser = SystemResourceReleaser()
        result = releaser.release_video_resources("video_123")
        self.assertTrue(result["success"])
        self.assertIn("memory_freed_kb", result)

    def test_release_memory(self):
        """Test de liberación de memoria."""
        from app.modules.queue_management import SystemResourceReleaser
        releaser = SystemResourceReleaser()
        result = releaser.release_memory(target_mb=10)
        self.assertTrue(result["success"])

    def test_get_stats(self):
        """Test de estadísticas."""
        from app.modules.queue_management import SystemResourceReleaser
        releaser = SystemResourceReleaser()
        stats = releaser.get_stats()
        self.assertIn("videos_released", stats)


if __name__ == "__main__":
    unittest.main()