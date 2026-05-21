"""
KDP_MASTER - Tests para Modulos de Integracion v3.4.8
=======================================================
Tests para:
- Agent History Schema
- Batch Database Engine
- Agent Manager
- Global Progress Manager
- GEM Agent Service
- Global Status Bar

Autor: KDP Master System
Version: 1.0.0
"""

import pytest
import os
import sys
import sqlite3
import tempfile
import threading
import time
from pathlib import Path

# Asegurar que el path del proyecto esta en sys.path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))


# ==================== TESTS: Agent History Schema ====================

class TestAgentHistorySchema:
    """Tests para el schema de historial de agentes."""
    
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
    
    def teardown_method(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_init_agent_history_table(self):
        """Test que la tabla se crea correctamente."""
        from app.database.schema_agent_history import init_agent_history_table
        
        result = init_agent_history_table(self.db_path)
        assert result is True
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='agent_history'")
        table = cursor.fetchone()
        conn.close()
        
        assert table is not None
        assert table[0] == 'agent_history'
    
    def test_insert_agent_history(self):
        """Test que se puede insertar un registro de historial."""
        from app.database.schema_agent_history import init_agent_history_table, insert_agent_history
        
        init_agent_history_table(self.db_path)
        
        result = insert_agent_history(
            db_path=self.db_path,
            agent_name="Test Agent",
            prompt="Test prompt",
            response="Test response",
            model_used="test-model",
            execution_time_ms=150,
            status="success"
        )
        
        assert result is True
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM agent_history")
        count = cursor.fetchone()[0]
        conn.close()
        
        assert count == 1
    
    def test_get_agent_history(self):
        """Test que se puede recuperar el historial."""
        from app.database.schema_agent_history import (
            init_agent_history_table, insert_agent_history, get_agent_history
        )
        
        init_agent_history_table(self.db_path)
        
        insert_agent_history(self.db_path, "Agent 1", "Prompt 1", "Response 1")
        insert_agent_history(self.db_path, "Agent 2", "Prompt 2", "Response 2")
        
        history = get_agent_history(self.db_path, limit=10)
        
        assert len(history) == 2
        assert history[0]['agent_name'] == 'Agent 2'
    
    def test_get_agent_history_filtered(self):
        """Test que se puede filtrar por nombre de agente."""
        from app.database.schema_agent_history import (
            init_agent_history_table, insert_agent_history, get_agent_history
        )
        
        init_agent_history_table(self.db_path)
        
        insert_agent_history(self.db_path, "Agent A", "Prompt A", "Response A")
        insert_agent_history(self.db_path, "Agent B", "Prompt B", "Response B")
        insert_agent_history(self.db_path, "Agent A", "Prompt C", "Response C")
        
        history = get_agent_history(self.db_path, limit=10, agent_name="Agent A")
        
        assert len(history) == 2
        assert all(h['agent_name'] == 'Agent A' for h in history)
    
    def test_get_agent_history_stats(self):
        """Test que se obtienen estadisticas correctas."""
        from app.database.schema_agent_history import (
            init_agent_history_table, insert_agent_history, get_agent_history_stats
        )
        
        init_agent_history_table(self.db_path)
        
        insert_agent_history(self.db_path, "Agent 1", "P1", "R1", status="success", execution_time_ms=100)
        insert_agent_history(self.db_path, "Agent 1", "P2", "R2", status="success", execution_time_ms=200)
        insert_agent_history(self.db_path, "Agent 2", "P3", None, status="error", error_message="Error")
        
        stats = get_agent_history_stats(self.db_path)
        
        assert stats['total_executions'] == 3
        assert stats['successful'] == 2
        assert stats['failed'] == 1
        assert stats['avg_execution_time_ms'] == 150.0
    
    def test_clear_agent_history(self):
        """Test que se puede limpiar el historial."""
        from app.database.schema_agent_history import (
            init_agent_history_table, insert_agent_history, get_agent_history, clear_agent_history
        )
        
        init_agent_history_table(self.db_path)
        
        insert_agent_history(self.db_path, "Agent 1", "P1", "R1")
        insert_agent_history(self.db_path, "Agent 2", "P2", "R2")
        
        deleted = clear_agent_history(self.db_path)
        
        assert deleted == 2
        
        history = get_agent_history(self.db_path)
        assert len(history) == 0


# ==================== TESTS: Batch Database Engine ====================

class TestBatchDatabaseEngine:
    """Tests para el motor de batch de base de datos."""
    
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS test_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                value INTEGER
            )
        """)
        conn.commit()
        conn.close()
    
    def teardown_method(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_execute_bulk_insert(self):
        """Test insercion masiva."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        
        engine = BatchDatabaseEngine(self.db_path)
        
        data = [("Item 1", 10), ("Item 2", 20), ("Item 3", 30)]
        result = engine.execute_bulk_insert(
            "INSERT INTO test_items (name, value) VALUES (?, ?)",
            data
        )
        
        assert result is True
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM test_items")
        count = cursor.fetchone()[0]
        conn.close()
        
        assert count == 3
    
    def test_execute_atomic_batch(self):
        """Test batch atomico."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        
        engine = BatchDatabaseEngine(self.db_path)
        
        operations = [
            ("INSERT INTO test_items (name, value) VALUES (?, ?)", ("A", 1)),
            ("INSERT INTO test_items (name, value) VALUES (?, ?)", ("B", 2)),
            ("UPDATE test_items SET value = ? WHERE name = ?", (100, "A"))
        ]
        
        result = engine.execute_atomic_batch(operations)
        
        assert result is True
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM test_items WHERE name = 'A'")
        value = cursor.fetchone()[0]
        conn.close()
        
        assert value == 100
    
    def test_execute_bulk_update(self):
        """Test actualizacion masiva."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        
        conn = sqlite3.connect(self.db_path)
        conn.execute("INSERT INTO test_items (name, value) VALUES ('X', 0)")
        conn.execute("INSERT INTO test_items (name, value) VALUES ('Y', 0)")
        conn.commit()
        conn.close()
        
        engine = BatchDatabaseEngine(self.db_path)
        
        data = [(50, "X"), (75, "Y")]
        result = engine.execute_bulk_update(
            "UPDATE test_items SET value = ? WHERE name = ?",
            data
        )
        
        assert result is True
    
    def test_execute_with_retry(self):
        """Test ejecucion con reintentos."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        
        engine = BatchDatabaseEngine(self.db_path)
        
        result = engine.execute_with_retry(
            "INSERT INTO test_items (name, value) VALUES (?, ?)",
            ("Retry Test", 99),
            max_retries=3
        )
        
        assert result is not None
    
    def test_get_batch_stats(self):
        """Test estadisticas de batch."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        
        conn = sqlite3.connect(self.db_path)
        conn.execute("INSERT INTO test_items (name, value) VALUES ('S1', 1)")
        conn.execute("INSERT INTO test_items (name, value) VALUES ('S2', 2)")
        conn.commit()
        conn.close()
        
        engine = BatchDatabaseEngine(self.db_path)
        stats = engine.get_batch_stats("test_items")
        
        assert stats['table'] == 'test_items'
        assert stats['total_rows'] == 2


# ==================== TESTS: Global Progress Manager ====================

class TestGlobalProgressManager:
    """Tests para el manager de progreso global."""
    
    def setup_method(self):
        from app.core.progress_manager import GlobalProgressManager
        self.manager = GlobalProgressManager()
        self.manager.reset()
    
    def test_singleton(self):
        """Test que es un singleton."""
        from app.core.progress_manager import GlobalProgressManager
        
        instance1 = GlobalProgressManager()
        instance2 = GlobalProgressManager()
        
        assert instance1 is instance2
    
    def test_update_progress(self):
        """Test actualizacion de progreso."""
        self.manager.update_progress(50.0, "Procesando")
        
        status = self.manager.get_status()
        assert status['percent'] == 50.0
        assert status['label'] == "Procesando"
    
    def test_update_item_progress(self):
        """Test progreso por items."""
        self.manager.update_item_progress(5, 10, "Procesando items")
        
        status = self.manager.get_status()
        assert status['percent'] == 50.0
        assert status['current_item'] == 5
        assert status['total_items'] == 10
    
    def test_set_operation(self):
        """Test establecer operacion."""
        self.manager.set_operation("Test Operation")
        
        status = self.manager.get_status()
        assert status['is_running'] is True
        assert status['operation'] == "Test Operation"
    
    def test_complete_operation(self):
        """Test completar operacion."""
        self.manager.set_operation("Test")
        self.manager.complete_operation("Completado")
        
        status = self.manager.get_status()
        assert status['percent'] == 100.0
        assert status['is_running'] is False
    
    def test_set_error(self):
        """Test establecer error."""
        self.manager.set_error("Test error")
        
        status = self.manager.get_status()
        assert status['is_running'] is False
        assert "Error" in status['label']
    
    def test_reset(self):
        """Test resetear estado."""
        self.manager.update_progress(75.0, "Test")
        self.manager.reset()
        
        status = self.manager.get_status()
        assert status['percent'] == 0.0
        assert status['label'] == "Ready"
    
    def test_observer_pattern(self):
        """Test patron Observer."""
        notifications = []
        
        def callback(percent, message):
            notifications.append((percent, message))
        
        self.manager.subscribe(callback)
        self.manager.update_progress(25.0, "Step 1")
        self.manager.update_progress(50.0, "Step 2")
        
        assert len(notifications) == 2
        assert notifications[0] == (25.0, "Step 1")
        assert notifications[1] == (50.0, "Step 2")
    
    def test_unsubscribe(self):
        """Test desuscripcion."""
        notifications = []
        
        def callback(percent, message):
            notifications.append((percent, message))
        
        self.manager.subscribe(callback)
        self.manager.unsubscribe(callback)
        self.manager.update_progress(10.0, "Test")
        
        assert len(notifications) == 0


# ==================== TESTS: Agent Manager ====================

class TestAgentManager:
    """Tests para el AgentManager."""
    
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        from app.database.schema_agent_history import init_agent_history_table
        init_agent_history_table(self.db_path)
    
    def teardown_method(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_get_available_agents(self):
        """Test que se obtienen agentes disponibles."""
        from app.core.agent_manager import AgentManager
        
        manager = AgentManager(db_path=self.db_path, ai_provider=None)
        agents = manager.get_available_agents()
        
        assert len(agents) > 0
        assert 'id' in agents[0]
        assert 'name' in agents[0]
        assert 'template' in agents[0]
    
    def test_execute_agent_prompt_no_provider(self):
        """Test ejecucion sin proveedor de IA."""
        from app.core.agent_manager import AgentManager
        
        manager = AgentManager(db_path=self.db_path, ai_provider=None)
        result = manager.execute_agent_prompt("Test Agent", "Test prompt")
        
        assert result['status'] == 'error'
        assert 'proveedor' in result['message'].lower() or 'no' in result['message'].lower()
    
    def test_get_history_empty(self):
        """Test historial vacio."""
        from app.core.agent_manager import AgentManager
        
        manager = AgentManager(db_path=self.db_path, ai_provider=None)
        history = manager.get_history()
        
        assert len(history) == 0
    
    def test_get_history_stats_empty(self):
        """Test estadisticas vacias."""
        from app.core.agent_manager import AgentManager
        
        manager = AgentManager(db_path=self.db_path, ai_provider=None)
        stats = manager.get_history_stats()
        
        assert isinstance(stats, dict)


# ==================== TESTS: GEM Agent Service ====================

class TestGEMAgentService:
    """Tests para el servicio GEM Agent."""
    
    def test_get_available_agents(self):
        """Test que se obtienen agentes disponibles."""
        from app.services.gem_agent_service import GEMAgentService
        
        service = GEMAgentService()
        agents = service.get_available_agents()
        
        assert len(agents) > 0
    
    def test_get_agent_template(self):
        """Test que se obtiene plantilla correcta."""
        from app.services.gem_agent_service import GEMAgentService
        
        service = GEMAgentService()
        template = service._get_agent_template("summarizer")
        
        assert "Resume" in template
    
    def test_register_template(self):
        """Test registro de nueva plantilla."""
        from app.services.gem_agent_service import GEMAgentService
        
        service = GEMAgentService()
        service.register_template("test_agent", "Test template: {input}")
        
        template = service._get_agent_template("test_agent")
        assert template == "Test template: {input}"
    
    def test_execute_agent_prompt_no_ai(self):
        """Test ejecucion sin proveedor de IA."""
        from app.services.gem_agent_service import GEMAgentService
        
        service = GEMAgentService()
        result = service.execute_agent_prompt("summarizer", "Test input")
        
        assert result['status'] == 'success'
        assert 'content' in result


# ==================== TESTS: Global Status Bar ====================

class TestGlobalStatusBar:
    """Tests para la barra de estado global (sin UI)."""
    
    def test_import(self):
        """Test que el modulo se importa correctamente."""
        from app.ui.components.global_progress_bar import GlobalStatusBar
        assert GlobalStatusBar is not None


# ==================== TESTS: Integration ====================

class TestIntegration:
    """Tests de integracion entre modulos."""
    
    def setup_method(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        from app.database.schema_agent_history import init_agent_history_table
        init_agent_history_table(self.db_path)
    
    def teardown_method(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
    
    def test_agent_manager_with_history(self):
        """Test AgentManager con historial integrado."""
        from app.core.agent_manager import AgentManager
        
        manager = AgentManager(db_path=self.db_path, ai_provider=None)
        
        agents = manager.get_available_agents()
        assert len(agents) > 0
        
        history = manager.get_history()
        assert isinstance(history, list)
    
    def test_batch_engine_with_agent_history(self):
        """Test BatchEngine con tabla agent_history."""
        from app.database.batch_db_engine import BatchDatabaseEngine
        from app.database.schema_agent_history import get_agent_history
        
        engine = BatchDatabaseEngine(self.db_path)
        
        data = [
            ("Batch Agent", "Batch Prompt 1", "Response 1"),
            ("Batch Agent", "Batch Prompt 2", "Response 2")
        ]
        
        result = engine.execute_bulk_insert(
            "INSERT INTO agent_history (agent_name, prompt, response) VALUES (?, ?, ?)",
            data
        )
        
        assert result is True
        
        history = get_agent_history(self.db_path)
        assert len(history) == 2
    
    def test_progress_manager_integration(self):
        """Test integracion de ProgressManager."""
        from app.core.progress_manager import GlobalProgressManager
        
        manager = GlobalProgressManager.get_instance()
        manager.reset()
        
        manager.set_operation("Integration Test")
        manager.update_item_progress(3, 10)
        manager.complete_operation("Integration Complete")
        
        status = manager.get_status()
        assert status['percent'] == 100.0
        assert status['is_running'] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
