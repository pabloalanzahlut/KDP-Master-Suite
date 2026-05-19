"""
Queue Management Modules - SIN IA
=================================
Módulos 21-30 de la suite KDP_MASTER v3.4.8-dev

Módulos:
- UndoRedoManager: Stack de deshacer/rehacer
- ProcessProtection: Bloquea eliminación si proceso activo
- RemovalAuditLogger: Registra eliminaciones en auditoría
- ResidualCleanup: Limpia archivos .part temporales
- PatternBulkRemover: Eliminación masiva por criterios
- KBDependencyValidator: Advierte si elemento tiene KB activa
- MultiClientSync: Sincronización multi-cliente
- RecycleBinManager: Papelera con expiración 24h
- DynamicPriorityController: Recalcula prioridades
- SystemResourceReleaser: Libera memoria y procesos

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

from .undo_redo_manager import UndoRedoManager
from .process_protection import ProcessProtection, ProcessState
from .removal_audit_logger import RemovalAuditLogger
from .residual_cleanup import ResidualCleanup
from .pattern_bulk_remover import PatternBulkRemover, MatchType
from .kb_dependency_validator import KBDependencyValidator
from .multi_client_sync import MultiClientSync
from .recycle_bin_manager import RecycleBinManager
from .dynamic_priority_controller import DynamicPriorityController
from .system_resource_releaser import SystemResourceReleaser

__all__ = [
    "UndoRedoManager",
    "ProcessProtection",
    "ProcessState",
    "RemovalAuditLogger",
    "ResidualCleanup",
    "PatternBulkRemover",
    "MatchType",
    "KBDependencyValidator",
    "MultiClientSync",
    "RecycleBinManager",
    "DynamicPriorityController",
    "SystemResourceReleaser",
]

__version__ = "1.0.0"