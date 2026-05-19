"""
UndoRedoManager - Módulo 21
===========================
Gestión de deshacer/rehacer para operaciones de cola.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from collections import deque

logger = logging.getLogger(__name__)


@dataclass
class QueueAction:
    action_id: str
    action_type: str
    video_id: str
    video_data: Dict[str, Any]
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)


class UndoRedoManager:
    """
    Gestor de operaciones deshacer/rehacer para la cola de descargas.
    Mantiene un stack de hasta 50 operaciones.
    """

    MAX_STACK_SIZE = 50

    def __init__(self, max_stack: int = MAX_STACK_SIZE):
        self.max_stack = max_stack
        self._undo_stack: deque[QueueAction] = deque(maxlen=max_stack)
        self._redo_stack: deque[QueueAction] = deque(maxlen=max_stack)
        self._action_counter = 0

    def record_action(
        self,
        action_type: str,
        video_id: str,
        video_data: Dict[str, Any],
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Registra una acción para permitir deshacerla.

        Args:
            action_type: Tipo de acción (remove, reorder, priority_change)
            video_id: ID del video afectado
            video_data: Datos completos del video para restaurar
            metadata: Metadatos adicionales

        Returns:
            ID de la acción registrada
        """
        self._action_counter += 1
        action_id = f"action_{self._action_counter}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        action = QueueAction(
            action_id=action_id,
            action_type=action_type,
            video_id=video_id,
            video_data=video_data.copy(),
            timestamp=datetime.now(),
            metadata=metadata or {}
        )

        self._undo_stack.append(action)
        self._redo_stack.clear()

        logger.info(f"Action recorded: {action_id} - {action_type} - {video_id}")
        return action_id

    def undo(self) -> Optional[QueueAction]:
        """
        Deshace la última operación.

        Returns:
            QueueAction restaurada o None si no hay acciones
        """
        if not self._undo_stack:
            logger.warning("No actions to undo")
            return None

        action = self._undo_stack.pop()
        self._redo_stack.append(action)

        logger.info(f"Undoing action: {action.action_id}")
        return action

    def redo(self) -> Optional[QueueAction]:
        """
        Rehace la última operación deshecha.

        Returns:
            QueueAction a ejecutar o None
        """
        if not self._redo_stack:
            logger.warning("No actions to redo")
            return None

        action = self._redo_stack.pop()
        self._undo_stack.append(action)

        logger.info(f"Redoing action: {action.action_id}")
        return action

    def can_undo(self) -> bool:
        """Verifica si hay acciones para deshacer."""
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        """Verifica si hay acciones para rehacer."""
        return len(self._redo_stack) > 0

    def get_undo_count(self) -> int:
        """Retorna número de acciones disponibles para deshacer."""
        return len(self._undo_stack)

    def get_redo_count(self) -> int:
        """Retorna número de acciones disponibles para rehacer."""
        return len(self._redo_stack)

    def get_undo_preview(self, count: int = 5) -> List[Dict[str, Any]]:
        """
        Obtiene preview de las acciones que se pueden deshacer.

        Args:
            count: Número de acciones a mostrar

        Returns:
            Lista de acciones para preview
        """
        actions = list(self._undo_stack)[-count:]
        return [
            {
                "action_id": a.action_id,
                "action_type": a.action_type,
                "video_id": a.video_id,
                "timestamp": a.timestamp.isoformat()
            }
            for a in reversed(actions)
        ]

    def clear(self):
        """Limpia todos los stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()
        logger.info("Undo/Redo stacks cleared")

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estadísticas del gestor."""
        return {
            "undo_available": self.can_undo(),
            "redo_available": self.can_redo(),
            "undo_count": self.get_undo_count(),
            "redo_count": self.get_redo_count(),
            "max_stack_size": self.max_stack
        }


_singleton_instance: Optional[UndoRedoManager] = None


def get_undo_redo_manager() -> UndoRedoManager:
    """Obtiene la instancia singleton del gestor."""
    global _singleton_instance
    if _singleton_instance is None:
        _singleton_instance = UndoRedoManager()
    return _singleton_instance