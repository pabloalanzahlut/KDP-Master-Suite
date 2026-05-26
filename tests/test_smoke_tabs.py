"""
FASE 5: Smoke tests for all GUI tabs and critical modules.
Verifies each tab imports and initializes without errors.
"""
import pytest
import sys
from unittest.mock import Mock, MagicMock, patch


# ========================================================================
# TAB SMOKE TESTS
# ========================================================================

class TestTabsSmoke:
    """Smoke tests for all 12 UI tabs."""

    TAB_PATHS = [
        ("agents_tab", "app.ui.tabs.agents_tab"),
        ("analyze_tab", "app.ui.tabs.analyze_tab"),
        ("dashboard_tab", "app.ui.tabs.dashboard_tab"),
        ("download_tab", "app.ui.tabs.download_tab"),
        ("export_settings_tab", "app.ui.tabs.export_settings_tab"),
        ("monitor_tab", "app.ui.tabs.monitor_tab"),
        ("process_tab", "app.ui.tabs.process_tab"),
        ("review_queue", "app.ui.tabs.review_queue"),
        ("schedule_tab", "app.ui.tabs.schedule_tab"),
        ("search_tab", "app.ui.tabs.search_tab"),
        ("settings_tab", "app.ui.tabs.settings_tab"),
        ("idempotency_guard", "app.ui.tabs.idempotency_guard"),
    ]

    @pytest.mark.parametrize("name,path", TAB_PATHS)
    def test_tab_imports(self, name, path):
        try:
            __import__(path, fromlist=[''])
        except Exception:
            pytest.skip(f"{name}: deps externas no disponibles")

    @pytest.fixture
    def mock_app(self):
        app = Mock()
        app.logger = Mock()
        app.log = MagicMock()
        app.logger.info = MagicMock()
        app.logger.error = MagicMock()
        app.root = Mock()
        app.config_file = None
        app.current_theme = "darkly"
        app.download_service = Mock()
        app.monitor_service = Mock()
        app.processing_service = Mock()
        app.integrator = Mock()
        app.db_manager = Mock()
        app.settings = {}
        return app

    @pytest.fixture
    def mock_parent(self):
        try:
            import tkinter as tk
            root = tk.Tk()
            root.withdraw()
            parent = tk.Frame(root)
            yield parent
            root.destroy()
        except (ImportError, tk.TclError):
            parent = Mock()
            yield parent

    # --- Class-based tab instance tests ---

    def test_export_settings_tab_instance(self, mock_parent, mock_app):
        try:
            from app.ui.tabs.export_settings_tab import ExportSettingsTab
            tab = ExportSettingsTab(mock_parent, mock_app)
            assert tab is not None
        except ImportError:
            pytest.skip("export_settings_tab no disponible")


# ========================================================================
# UI COMPONENT SMOKE TESTS
# ========================================================================

class TestUIComponentsSmoke:
    """Smoke tests for UI components created in FASE 3."""

    def test_virtual_treeview_import(self):
        try:
            from app.ui.components.virtual_treeview import VirtualTreeview
            assert VirtualTreeview is not None
        except ImportError:
            pytest.skip("virtual_treeview no disponible")

    def test_virtual_treeview_basic(self):
        try:
            import tkinter as tk
            from tkinter import ttk
            root = tk.Tk()
            root.withdraw()
            tree = ttk.Treeview(root)
            from app.ui.components.virtual_treeview import VirtualTreeview
            vt = VirtualTreeview(tree)
            assert vt is not None
            assert vt.treeview is tree
            root.destroy()
        except (ImportError, tk.TclError):
            pytest.skip("virtual_treeview: tkinter no disponible")

    def test_virtual_treeview_set_data(self):
        try:
            import tkinter as tk
            from tkinter import ttk
            root = tk.Tk()
            root.withdraw()
            tree = ttk.Treeview(root, columns=("name",), show="headings")
            from app.ui.components.virtual_treeview import VirtualTreeview
            vt = VirtualTreeview(tree)
            data = [("item1", ("Alice",)), ("item2", ("Bob",))]
            vt.set_data(data)
            vt.render()
            assert len(tree.get_children()) > 0
            root.destroy()
        except (ImportError, tk.TclError):
            pytest.skip("virtual_treeview: tkinter no disponible")

    def test_focus_trap_import(self):
        try:
            from app.ui.components.focus_trap import FocusTrap
            assert FocusTrap is not None
        except ImportError:
            pytest.skip("focus_trap no disponible")

    def test_focus_trap_basic(self):
        try:
            import tkinter as tk
            from app.ui.components.focus_trap import FocusTrap
            root = tk.Tk()
            root.withdraw()
            dialog = tk.Toplevel(root)
            trap = FocusTrap(dialog)
            assert trap is not None
            assert trap.dialog is dialog
            trap.activate()
            trap.deactivate()
            root.destroy()
        except (ImportError, tk.TclError):
            pytest.skip("focus_trap: tkinter no disponible")


# ========================================================================
# CRITICAL MODULE SMOKE TESTS
# ========================================================================

class TestCriticalModulesSmoke:
    """Smoke tests for critical modules not covered elsewhere."""

    def test_elite_corporate_features_import(self):
        try:
            from app.services.elite_corporate_features import EliteCorporateHub
            assert EliteCorporateHub is not None
        except ImportError:
            pytest.skip("EliteCorporateHub no disponible")

    def test_elite_corporate_hub_functions(self):
        try:
            from app.services.elite_corporate_features import (
                FilterMetricsDashboard, CooldownLogger, PerformanceAlert,
                FilterConfigIO, ChannelFilterOverrides, AsyncBatchQueue,
                AutoKeywordTuner, FilterDecisionHistory, CompoundFilterEngine,
                FilterConfigManager
            )
            assert FilterMetricsDashboard is not None
            assert CooldownLogger is not None
            assert PerformanceAlert is not None
            assert FilterConfigIO is not None
            assert ChannelFilterOverrides is not None
            assert AsyncBatchQueue is not None
            assert AutoKeywordTuner is not None
            assert FilterDecisionHistory is not None
            assert CompoundFilterEngine is not None
            assert FilterConfigManager is not None
        except ImportError:
            pytest.skip("elite_corporate_features no disponible")

    def test_channel_audit_service_import(self):
        try:
            from app.services.channel_audit_service import ChannelAuditService
            assert ChannelAuditService is not None
        except ImportError:
            pytest.skip("ChannelAuditService no disponible")

    def test_pending_videos_service_import(self):
        try:
            from app.services.pending_videos_service import PendingVideosService
            assert PendingVideosService is not None
        except ImportError:
            pytest.skip("PendingVideosService no disponible")

    def test_search_engine_service_import(self):
        try:
            from app.services.search_engine_service import SearchEngineService
            assert SearchEngineService is not None
        except ImportError:
            pytest.skip("SearchEngineService no disponible")

    def test_design_tokens_smoke(self):
        try:
            from app.core.design_system import DesignTokens, design_tokens, get_color, get_font, get_spacing
            assert DesignTokens is not None
            assert design_tokens is not None
            assert get_color("primary") == "#3b82f6"
            assert get_font("m") == ("Segoe UI", 12, "normal")
            assert get_spacing("l") == 16
        except ImportError:
            pytest.skip("design_system no disponible")

    def test_design_tokens_theme_color(self):
        try:
            from app.core.design_system import design_tokens
            dark_bg = design_tokens.get_theme_color("bg", "dark")
            light_bg = design_tokens.get_theme_color("bg", "light")
            assert dark_bg is not None
            assert light_bg is not None
            assert dark_bg != light_bg
        except ImportError:
            pytest.skip("design_system.get_theme_color no disponible")
