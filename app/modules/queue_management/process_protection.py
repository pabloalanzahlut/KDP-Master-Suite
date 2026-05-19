"""
ProcessProtection - Módulo 22
=============================
Protege contra eliminación de procesos activos en curso.

Autor: KDP_MASTER Team
Fecha: 2026-05-19
"""

import logging
import os
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ProcessState(Enum):
    IDLE = "idle"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    WRITING = "writing"
    MULTIPLEXING = "multiplexing"


@dataclass
class ProcessInfo:
    video_id: str
    state: ProcessState
    start_time: float
    pid: Optional[int] = None
    metadata: Dict[str, Any] = None


class ProcessProtection:
    """
    Gestor de protección de procesos activos.
    Bloquea eliminación si el proceso está en estado crítico.
    """

    LOCKED_STATES = {
        ProcessState.DOWNLOADING,
        ProcessState.WRITING,
        ProcessState.MULTIPLEXING,
    }

    def __init__(self):
        self._processes: Dict[str, ProcessInfo] = {}
        self._lock_timeout = 300

    def register_process(
        self,
        video_id: str,
        state: ProcessState,
        pid: Optional[int] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """
        Registra un proceso activo.

        Args:
            video_id: ID del video
            state: Estado del proceso
            pid: PID del proceso del sistema
            metadata: Metadatos adicionales
        """
        self._processes[video_id] = ProcessInfo(
            video_id=video_id,
            state=state,
            start_time=time.time(),
            pid=pid,
            metadata=metadata or {}
        )
        logger.info(f"Process registered: {video_id} - {state.value}")

    def update_state(self, video_id: str, new_state: ProcessState):
        """
        Actualiza el estado de un proceso.

        Args:
            video_id: ID del video
            new_state: Nuevo estado
        """
        if video_id in self._processes:
            old_state = self._processes[video_id].state
            self._processes[video_id].state = new_state
            logger.info(f"Process state updated: {video_id} - {old_state.value} -> {new_state.value}")

    def can_remove(self, video_id: str) -> tuple[bool, str]:
        """
        Verifica si un video puede ser eliminado.

        Args:
            video_id: ID del video

        Returns:
            (puede_eliminar, razon)
        """
        if video_id not in self._processes:
            return True, "No active process"

        process = self._processes[video_id]

        if process.state in self.LOCKED_STATES:
            elapsed = time.time() - process.start_time
            if elapsed > self._lock_timeout:
                logger.warning(f"Process {video_id} in locked state for {elapsed}s - auto releasing")
                self.release_process(video_id)
                return True, "Process timeout - auto released"

            state_display = process.state.value
            return False, f"Process in locked state: {state_display}"

        return True, "Process in safe state"

    def force_release(self, video_id: str) -> bool:
        """
        Fuerza la liberación de un proceso bloqueado.

        Args:
            video_id: ID del video

        Returns:
            True si se liberó correctamente
        """
        if video_id in self._processes:
            process = self._processes[video_id]
            if process.pid:
                try:
                    os.kill(process.pid, 9)
                    logger.warning(f"Force killed process {process.pid}")
                except Exception as e:
                    logger.error(f"Failed to kill process {process.pid}: {e}")

            self.release_process(video_id)
            return True
        return False

    def release_process(self, video_id: str):
        """Libera un proceso del tracking."""
        if video_id in self._processes:
            del self._processes[video_id]
            logger.info(f"Process released: {video_id}")

    def get_active_processes(self) -> List[Dict[str, Any]]:
        """Retorna lista de procesos activos."""
        return [
            {
                "video_id": pid,
                "state": p.state.value,
                "elapsed_seconds": time.time() - p.start_time,
                "pid": p.pid
            }
            for pid, p in self._processes.items()
        ]

    def get_blocked_videos(self) -> List[str]:
        """Retorna videos con procesos bloqueados."""
        return [
            video_id
            for video_id, p in self._processes.items()
            if p.state in self.LOCKED_STATES
        ]

    def clear(self):
        """Limpia todos los procesos."""
        self._processes.clear()
        logger.info("All processes cleared")


_singleton: Optional[ProcessProtection] = None


def get_process_protection() -> ProcessProtection:
    """Obtiene instancia singleton."""
    global _singleton
    if _singleton is None:
        _singleton = ProcessProtection()
    return _singleton