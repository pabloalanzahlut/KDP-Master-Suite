"""
KDP Master Suite - Toast Queue Manager (FASE 8.2)
Cola de notificaciones toast no bloqueantes con procesamiento secuencial.
Evita overlaps y garantiza que todas las notificaciones se muestren.
"""

import tkinter as tk
import threading
from typing import Optional, Dict, Any
from collections import deque
from app.ui.components.notifications import ToastNotification


class ToastQueueManager:
    """
    Gestor de cola de notificaciones toast.
    Procesa una notificación a la vez para evitar overlaps visuales.
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._queue: deque = deque()
        self._busy = False
        self._pending_cleanup: Dict[int, bool] = {}
        self._lock = threading.Lock()

    def show(self, title: str, message: str, type: str = "info", duration: int = 3000) -> None:
        """
        Encola una notificación toast para mostrarse secuencialmente.

        Args:
            title: Título de la notificación
            message: Mensaje a mostrar
            type: Tipo ('success', 'error', 'warning', 'info')
            duration: Duración en ms (0 = persistente hasta click)
        """
        with self._lock:
            self._queue.append({
                "title": title,
                "message": message,
                "type": type,
                "duration": duration
            })
        self._process_next()

    def _process_next(self) -> None:
        """Procesa la siguiente notificación en la cola si no está ocupado."""
        if self._busy:
            return
        with self._lock:
            if not self._queue:
                return
            item = self._queue.popleft()
        self._busy = True
        self._show_toast(item)

    def _show_toast(self, item: Dict[str, Any]) -> None:
        """Muestra el toast y programa el siguiente en la cola."""
        try:
            toast = ToastNotification.show(
                parent=self.parent,
                message=item["message"],
                type=item["type"],
                duration=item["duration"]
            )
            # Cuando el toast se cierra (auto o click), procesar siguiente
            def on_toast_closed():
                self._busy = False
                self._process_next()
            toast.bind("<Destroy>", lambda e: on_toast_closed())
        except Exception as e:
            self._busy = False
            self._process_next()

    @property
    def queue_length(self) -> int:
        """Cantidad de notificaciones pendientes en la cola."""
        with self._lock:
            return len(self._queue)

    @property
    def is_busy(self) -> bool:
        return self._busy

    def clear_queue(self) -> None:
        """Limpia todas las notificaciones pendientes."""
        with self._lock:
            self._queue.clear()

    def show_important(self, message: str, type: str = "warning", duration: int = 5000) -> None:
        """Muestra una notificación importante con prioridad (inserta al frente de la cola)."""
        with self._lock:
            self._queue.appendleft({
                "title": "⚠ Importante",
                "message": message,
                "type": type,
                "duration": duration
            })
        self._process_next()

    def show_batch_progress(self, current: int, total: int, operation: str = "Procesando") -> None:
        """Muestra progreso de operaciones batch como toast."""
        if total <= 0:
            return
        pct = int((current / total) * 100)
        message = f"{operation}: {current}/{total} ({pct}%)"
        self.show("Progreso", message, "info", 2000)
