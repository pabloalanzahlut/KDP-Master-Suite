"""
KDP Master Suite - Component Library v1.0 (FASE 8.2)
=====================================================
UNICO punto de entrada para componentes reutilizables del Design System.
NUNCA importar directamente de sub-modulos. Usar siempre:

    from app.ui.components import MetricCard, StatusBadge, EmptyStateView

Regla de oro:
    Si necesitas un componente UI, debe estar aqui. Si no esta, CREALO aqui.
    Si ves "from app.ui.components.X import Y" en otro archivo, es un BUG.
"""

__all__ = [
    # Design System
    "DesignTokens", "design_tokens", "apply_design_system",
    "get_design_system_info", "DESIGN_SYSTEM_VERSION",
    "COLORS", "SPACE", "FONT", "RADIUS",
    # Stat Cards
    "MetricCard", "create_default_stat_card",
    # Componentes Reutilizables
    "StatusBadge",
    "FilterPanel",
    "EmptyStateView",
    "VirtualTreeview",
    "FocusTrap",
    "ToolTip",
    "NotificationManager",
    "ProgressPanel",
    "MetadataPanel",
    "LogViewer",
    "GlobalProgressBar",
    "AIStatsPanel",
    "CheckboxExtensions",
]

# ===== DESIGN SYSTEM CORE =====
try:
    from app.core.design_system import (
        DesignTokens, design_tokens,
        apply_design_system, get_design_system_info,
        DESIGN_SYSTEM_VERSION,
        COLORS, SPACE, FONT, RADIUS,
    )
    _DESIGN_SYSTEM_OK = True
except ImportError:
    _DESIGN_SYSTEM_OK = False

# ===== STAT CARDS =====
try:
    from app.core.stat_card import create_stat_card as MetricCard, create_default_stat_card
except ImportError:
    MetricCard = None
    create_default_stat_card = None

# ===== COMPONENTES NUEVOS FASE 8.2 =====
try:
    from app.ui.components.status_badge import StatusBadge
except ImportError:
    StatusBadge = None

try:
    from app.ui.components.filter_panel import FilterPanel
except ImportError:
    FilterPanel = None

# ===== COMPONENTES EXISTENTES =====
try:
    from app.ui.components.empty_state import EmptyStateView
except ImportError:
    EmptyStateView = None

try:
    from app.ui.components.virtual_treeview import VirtualTreeview
except ImportError:
    VirtualTreeview = None

try:
    from app.ui.components.focus_trap import FocusTrap
except ImportError:
    FocusTrap = None

try:
    from app.ui.components.tooltips import ToolTip
except ImportError:
    ToolTip = None

try:
    from app.ui.components.notifications import NotificationManager
except ImportError:
    NotificationManager = None

try:
    from app.ui.components.progress_panel import ProgressPanel
except ImportError:
    ProgressPanel = None

try:
    from app.ui.components.metadata_panel import MetadataPanel
except ImportError:
    MetadataPanel = None

try:
    from app.ui.components.logging import LogViewer
except ImportError:
    LogViewer = None

try:
    from app.ui.components.global_progress_bar import GlobalProgressBar
except ImportError:
    GlobalProgressBar = None

try:
    from app.ui.components.ai_stats_panel import AIStatsPanel
except ImportError:
    AIStatsPanel = None

try:
    from app.ui.components.checkbox_extensions import CheckboxExtensions
except ImportError:
    CheckboxExtensions = None
