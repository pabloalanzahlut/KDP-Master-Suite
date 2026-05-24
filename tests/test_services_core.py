"""
Tests para Servicios Core (FASE 1-3 + SYNC F1/F2)
===================================================
data_engine, semantic_engine, sync_engine, error_handler,
audit_engine, metrics_engine, business_logic, data_persistence,
workflow_orchestrator, ai_workflow, ai_governance, enterprise_governance
"""

import os
import sys
import json
import unittest
import tempfile
from unittest.mock import MagicMock, patch, PropertyMock
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestDataEngine(unittest.TestCase):
    """Tests para data_engine.py - 20 modulos SIN IA"""

    def test_import(self):
        from app.services.data_engine import DataEngine
        engine = DataEngine()
        self.assertIsNotNone(engine)

    def test_process_text(self):
        from app.services.data_engine import DataEngine
        engine = DataEngine()
        result = engine.process_text("test content")
        self.assertIsNotNone(result)

    def test_process_file(self):
        from app.services.data_engine import DataEngine
        engine = DataEngine()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("test file content")
            fpath = f.name
        try:
            result = engine.process_file(fpath)
            self.assertIsNotNone(result)
        finally:
            os.unlink(fpath)

    def test_get_stats(self):
        from app.services.data_engine import DataEngine
        engine = DataEngine()
        stats = engine.get_stats()
        self.assertIsInstance(stats, dict)

    def test_reset_stats(self):
        from app.services.data_engine import DataEngine
        engine = DataEngine()
        engine.reset_stats()
        stats = engine.get_stats()
        self.assertIsNotNone(stats)


class TestSemanticEngine(unittest.TestCase):
    """Tests para semantic_engine.py - 20 modulos CON IA"""

    def test_import(self):
        from app.services.semantic_engine import SemanticEngine
        engine = SemanticEngine()
        self.assertIsNotNone(engine)

    def test_analyze(self):
        from app.services.semantic_engine import SemanticEngine
        engine = SemanticEngine()
        result = engine.analyze("test content")
        self.assertIsNotNone(result)

    def test_is_available(self):
        from app.services.semantic_engine import SemanticEngine
        engine = SemanticEngine()
        result = engine.is_available()
        self.assertIsInstance(result, bool)

    def test_get_stats(self):
        from app.services.semantic_engine import SemanticEngine
        engine = SemanticEngine()
        stats = engine.get_stats()
        self.assertIsInstance(stats, dict)


class TestDataPersistence(unittest.TestCase):
    """Tests para data_persistence.py - 20 modulos SIN IA"""

    def test_import(self):
        from app.services.data_persistence import DataPersistence
        dp = DataPersistence()
        self.assertIsNotNone(dp)

    def test_save_with_integrity(self):
        from app.services.data_persistence import DataPersistence
        dp = DataPersistence()
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            path = f.name
        try:
            dp.save_with_integrity(path, '{"key": "value"}')
            self.assertTrue(os.path.exists(path))
            with open(path, 'r') as f:
                content = f.read()
            self.assertIn('key', content)
        finally:
            if os.path.exists(path):
                os.unlink(path)

    def test_verify_and_log(self):
        from app.services.data_persistence import DataPersistence
        dp = DataPersistence()
        result = dp.verify_and_log("test_data")
        self.assertIsNotNone(result)

    def test_get_stats(self):
        from app.services.data_persistence import DataPersistence
        dp = DataPersistence()
        stats = dp.get_stats()
        self.assertIsInstance(stats, dict)


class TestWorkflowOrchestrator(unittest.TestCase):
    """Tests para workflow_orchestrator.py - 20 modulos SIN IA"""

    def test_import(self):
        from app.services.workflow_orchestrator import WorkflowOrchestrator
        wo = WorkflowOrchestrator()
        self.assertIsNotNone(wo)

    def test_execute_workflow(self):
        from app.services.workflow_orchestrator import WorkflowOrchestrator
        wo = WorkflowOrchestrator()
        result = wo.execute_workflow([{"step": "test"}], {"key": "value"})
        self.assertIsNotNone(result)

    def test_run_health_check(self):
        from app.services.workflow_orchestrator import WorkflowOrchestrator
        wo = WorkflowOrchestrator()
        result = wo.run_health_check()
        self.assertIsNotNone(result)

    def test_get_stats(self):
        from app.services.workflow_orchestrator import WorkflowOrchestrator
        wo = WorkflowOrchestrator()
        stats = wo.get_stats()
        self.assertIsInstance(stats, dict)


class TestAIWorkflow(unittest.TestCase):
    """Tests para ai_workflow.py - 20 modulos CON IA"""

    def test_import(self):
        from app.services.ai_workflow import AIWorkflow
        aw = AIWorkflow()
        self.assertIsNotNone(aw)

    def test_process(self):
        from app.services.ai_workflow import AIWorkflow
        aw = AIWorkflow()
        result = aw.process("test input")
        self.assertIsNotNone(result)

    def test_get_stats(self):
        from app.services.ai_workflow import AIWorkflow
        aw = AIWorkflow()
        stats = aw.get_stats()
        self.assertIsInstance(stats, dict)


class TestEnterpriseGovernance(unittest.TestCase):
    """Tests para enterprise_governance.py - 12 modulos SIN IA"""

    def test_import(self):
        from app.services.enterprise_governance import EnterpriseGovernance
        eg = EnterpriseGovernance()
        self.assertIsNotNone(eg)

    def test_governance_check(self):
        from app.services.enterprise_governance import EnterpriseGovernance
        eg = EnterpriseGovernance()
        result = eg.governance_check("test_data")
        self.assertIsNotNone(result)

    def test_get_stats(self):
        from app.services.enterprise_governance import EnterpriseGovernance
        eg = EnterpriseGovernance()
        stats = eg.get_stats()
        self.assertIsInstance(stats, dict)


class TestAIGovernance(unittest.TestCase):
    """Tests para ai_governance.py - 20 modulos CON IA"""

    def test_import(self):
        from app.services.ai_governance import AIGovernance
        ag = AIGovernance()
        self.assertIsNotNone(ag)

    def test_analyze(self):
        from app.services.ai_governance import AIGovernance
        ag = AIGovernance()
        result = ag.analyze("test content")
        self.assertIsNotNone(result)

    def test_get_stats(self):
        from app.services.ai_governance import AIGovernance
        ag = AIGovernance()
        stats = ag.get_stats()
        self.assertIsInstance(stats, dict)


class TestBusinessLogic(unittest.TestCase):
    """Tests para business_logic.py - Orquestador transversal"""

    def test_import(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        self.assertIsNotNone(bl)

    def test_process_file(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("test content")
            fpath = f.name
        try:
            result = bl.process_file(fpath)
            self.assertIsNotNone(result)
        finally:
            os.unlink(fpath)

    def test_process_transcript(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        result = bl.process_transcript("test transcript")
        self.assertIsNotNone(result)

    def test_evaluate(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        bl.add_default_rules()
        result = bl.evaluate("test data")
        self.assertIsNotNone(result)

    def test_add_rule(self):
        from app.services.business_logic import BusinessLogic, BusinessRule
        bl = BusinessLogic()
        rule = BusinessRule(name="test", condition=lambda x: True, action=lambda x: x)
        bl.add_rule(rule)
        stats = bl.get_stats()
        self.assertIsInstance(stats, dict)

    def test_get_stats(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        stats = bl.get_stats()
        self.assertIsInstance(stats, dict)

    def test_register_services(self):
        from app.services.business_logic import BusinessLogic
        bl = BusinessLogic()
        bl.register_services({"test": MagicMock()})
        stats = bl.get_stats()
        self.assertIsInstance(stats, dict)


class TestSyncEngine(unittest.TestCase):
    """Tests para sync_engine.py - 15 modulos SIN IA (FASE SYNC F1)"""

    def test_import(self):
        from app.services.sync_engine import SyncEngine
        se = SyncEngine()
        self.assertIsNotNone(se)

    def test_full_sync(self):
        from app.services.sync_engine import SyncEngine
        se = SyncEngine()
        result = se.full_sync("source", "dest", "batch_001")
        self.assertIsNotNone(result)


class TestErrorHandlerEngine(unittest.TestCase):
    """Tests para error_handler_engine.py - 15 modulos SIN IA (FASE SYNC F1)"""

    def test_import(self):
        from app.services.error_handler_engine import ErrorHandlerEngine
        eh = ErrorHandlerEngine()
        self.assertIsNotNone(eh)

    def test_handle(self):
        from app.services.error_handler_engine import ErrorHandlerEngine
        eh = ErrorHandlerEngine()
        result = eh.handle(ValueError("test error"))
        self.assertIsNotNone(result)

    def test_handle_with_dict(self):
        from app.services.error_handler_engine import ErrorHandlerEngine
        eh = ErrorHandlerEngine()
        result = eh.handle({"error": "test", "code": 500})
        self.assertIsNotNone(result)


class TestAuditEngine(unittest.TestCase):
    """Tests para audit_engine.py - 15 modulos SIN IA (FASE SYNC F2)"""

    def test_import(self):
        from app.services.audit_engine import AuditEngine
        ae = AuditEngine()
        self.assertIsNotNone(ae)


class TestMetricsEngine(unittest.TestCase):
    """Tests para metrics_engine.py - 15 modulos SIN IA (FASE SYNC F2)"""

    def test_import(self):
        from app.services.metrics_engine import MetricsEngine
        me = MetricsEngine()
        self.assertIsNotNone(me)


class TestOllamaStartupEngine(unittest.TestCase):
    """Tests para ollama_startup_engine.py - FASE 7 F1-F4"""

    def test_import(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        self.assertIsNotNone(engine)

    def test_is_running(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.is_running()
        self.assertIsInstance(result, bool)

    def test_is_ollama_installed(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.is_ollama_installed()
        self.assertIsInstance(result, tuple)

    def test_list_available_models(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.list_available_models()
        self.assertIsInstance(result, list)

    def test_get_health_dashboard(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.get_health_dashboard()
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)

    def test_auto_repair(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.auto_repair()
        self.assertIsInstance(result, dict)

    def test_monitor_resources(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.monitor_resources()
        self.assertIsInstance(result, dict)

    def test_get_usage_statistics(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.get_usage_statistics()
        self.assertIsInstance(result, dict)

    def test_detect_gpu(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.detect_gpu()
        self.assertIsInstance(result, dict)

    def test_check_container_health(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.check_container_health()
        self.assertIsInstance(result, dict)

    def test_export_diagnostics(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.export_diagnostics()
        self.assertIsInstance(result, str)

    def test_get_fallback_strategy(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.get_fallback_strategy(["llama3.2:1b"])
        self.assertIsInstance(result, list)

    def test_get_concurrent_request_limit(self):
        from app.core.ollama_startup_engine import OllamaStartupEngine
        engine = OllamaStartupEngine()
        result = engine.get_concurrent_request_limit()
        self.assertIsInstance(result, int)


class TestFileIndexer(unittest.TestCase):
    """Tests para file_indexer.py - FileIndexer + FileIndexWalker"""

    def test_import(self):
        from app.services.file_indexer import FileIndexer, FileIndexWalker
        self.assertIsNotNone(FileIndexer)
        self.assertIsNotNone(FileIndexWalker)

    def test_classify_file(self):
        from app.services.file_indexer import FileIndexer
        indexer = FileIndexer()
        self.assertEqual(indexer.classify_file("test.vtt"), "transcription")
        self.assertEqual(indexer.classify_file("test.mp4"), "video")
        self.assertEqual(indexer.classify_file("test.pdf"), "document")
        self.assertEqual(indexer.classify_file("test.unknown"), "other")

    def test_walker_count_files(self):
        from app.services.file_indexer import FileIndexWalker
        walker = FileIndexWalker()
        count = walker.count_files()
        self.assertIsInstance(count, int)


class TestEnvManager(unittest.TestCase):
    """Tests para env_manager.py - Sistema centralizado de .env"""

    def test_import(self):
        from app.core.env_manager import EnvManager
        em = EnvManager(".")
        self.assertIsNotNone(em)

    def test_get_default(self):
        from app.core.env_manager import EnvManager
        em = EnvManager(".")
        result = em.get("NONEXISTENT_VAR", "default_val")
        self.assertEqual(result, "default_val")

    def test_get_int_default(self):
        from app.core.env_manager import EnvManager
        em = EnvManager(".")
        result = em.get_int("NONEXISTENT_INT", 42)
        self.assertEqual(result, 42)

    def test_get_bool_default(self):
        from app.core.env_manager import EnvManager
        em = EnvManager(".")
        self.assertFalse(em.get_bool("NONEXISTENT_BOOL"))
        self.assertTrue(em.get_bool("NONEXISTENT_TRUE", True))


if __name__ == "__main__":
    unittest.main()
