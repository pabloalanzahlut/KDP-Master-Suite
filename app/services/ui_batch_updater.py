"""
KDP Master Suite - UI Batch Updater (FASE 8.6)
Sistema de actualizaciones batch para reducir repaints y mejorar rendimiento UI.
Agrupa cambios y los aplica en lotes para evitar recalculos de layout innecesarios.
"""

import tkinter as tk
from typing import Dict, List, Tuple, Callable, Any, Optional
from collections import deque
import time
import logging

logger = logging.getLogger(__name__)

BATCH_INTERVAL_MS = 50  # 20 updates/segundo máximo
MAX_BATCH_SIZE = 100


class BatchUpdate:
    """Actualización individual en la cola batch."""

    def __init__(self, widget: tk.Widget, prop: str, value: Any, priority: int = 0,
                 callback: Optional[Callable] = None):
        self.widget = widget
        self.prop = prop
        self.value = value
        self.priority = priority
        self.callback = callback
        self.timestamp = time.perf_counter()


class UIBatchUpdater:
    """
    Actualizador batch de UI.
    Acumula cambios y los aplica en lotes para reducir repaints.
    Mejora rendimiento en operaciones de alta frecuencia (logs, progreso, actualizaciones en tiempo real).
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self._queue: deque = deque()
        self._pending: Dict[int, List[BatchUpdate]] = {}
        self._running = False
        self._batch_size = 0
        self._last_flush = time.perf_counter()
        self._min_interval_ms = BATCH_INTERVAL_MS
        self._on_before_flush: Optional[Callable] = None
        self._on_after_flush: Optional[Callable] = None

    def set_min_interval(self, interval_ms: int) -> None:
        """Establece el intervalo mínimo entre flushes."""
        self._min_interval_ms = max(16, interval_ms)

    def set_on_before_flush(self, callback: Callable) -> None:
        """Callback ejecutado antes de aplicar un lote."""
        self._on_before_flush = callback

    def set_on_after_flush(self, callback: Callable) -> None:
        """Callback ejecutado después de aplicar un lote."""
        self._on_after_flush = callback

    def schedule_update(self, widget: tk.Widget, prop: str, value: Any,
                        priority: int = 0, callback: Optional[Callable] = None) -> None:
        """
        Programa una actualización de widget para ser aplicada en batch.

        Args:
            widget: Widget a actualizar
            prop: Propiedad a modificar (ej: "text", "foreground", "background")
            value: Nuevo valor
            priority: Prioridad (mayor = más urgente)
            callback: Callback opcional al aplicar
        """
        update = BatchUpdate(widget, prop, value, priority, callback)
        widget_id = id(widget)

        if widget_id not in self._pending:
            self._pending[widget_id] = []
        self._pending[widget_id].append(update)
        self._batch_size += 1

        if not self._running:
            self._start_batch_timer()

    def schedule_text(self, widget: tk.Widget, text: str, priority: int = 0) -> None:
        """Atajo para actualizar texto de un widget en batch."""
        self.schedule_update(widget, "text", text, priority)

    def schedule_config(self, widget: tk.Widget, **kwargs) -> None:
        """Atajo para actualizar múltiples configuraciones de widget en batch."""
        for prop, value in kwargs.items():
            priority = 1 if prop in ("text",) else 0
            self.schedule_update(widget, prop, value, priority)

    def schedule_variable(self, variable: tk.Variable, value: Any, priority: int = 0) -> None:
        """Programa actualización de una variable tkinter en batch."""
        update = BatchUpdate(None, "variable", value, priority,
                            callback=lambda: variable.set(value))
        vid = id(variable)
        if vid not in self._pending:
            self._pending[vid] = []
        self._pending[vid].append(update)
        self._batch_size += 1

        if not self._running:
            self._start_batch_timer()

    def _start_batch_timer(self) -> None:
        """Inicia el timer para el próximo flush batch."""
        if self._running:
            return
        self._running = True
        self.root.after(self._min_interval_ms, self._flush)

    def _flush(self) -> None:
        """Aplica todas las actualizaciones pendientes en batch."""
        if not self._pending:
            self._running = False
            return

        # Callback pre-flush
        if self._on_before_flush:
            try:
                self._on_before_flush()
            except Exception as e:
                logger.error(f"[BATCH] Error en pre-flush callback: {e}")

        # Aplicar actualizaciones en lote
        flush_start = time.perf_counter()
        updated_count = 0

        for widget_id, updates in self._pending.items():
            if not updates:
                continue

            # Agrupar por prioridad
            updates.sort(key=lambda u: u.priority, reverse=True)

            for update in updates[:MAX_BATCH_SIZE]:
                try:
                    if update.callback:
                        update.callback()
                    elif update.widget and update.widget.winfo_exists():
                        update.widget.configure(**{update.prop: update.value})
                        updated_count += 1
                except (tk.TclError, Exception) as e:
                    # Widget puede haber sido destruido
                    pass

        # Callback post-flush
        if self._on_after_flush:
            try:
                self._on_after_flush()
            except Exception as e:
                logger.error(f"[BATCH] Error en post-flush callback: {e}")

        flush_ms = (time.perf_counter() - flush_start) * 1000
        self._pending.clear()
        self._batch_size = 0
        self._last_flush = time.perf_counter()

        # Continuar si hay más actualizaciones
        self._running = False
        remaining = self._batch_size  # Capturar tamaño actual
        if remaining > 0 or self._queue:
            self._start_batch_timer()

    def flush_immediate(self) -> None:
        """Fuerza la aplicación inmediata de todas las actualizaciones pendientes."""
        if self._pending:
            self._flush()

    def cancel_updates_for(self, widget: tk.Widget) -> None:
        """Cancela actualizaciones pendientes para un widget específico."""
        widget_id = id(widget)
        if widget_id in self._pending:
            self._batch_size -= len(self._pending[widget_id])
            del self._pending[widget_id]

    @property
    def pending_count(self) -> int:
        return self._batch_size

    @property
    def time_since_last_flush(self) -> float:
        """Tiempo en ms desde el último flush."""
        return (time.perf_counter() - self._last_flush) * 1000

    def cleanup(self) -> None:
        """Limpia todas las actualizaciones pendientes."""
        self._pending.clear()
        self._queue.clear()
        self._batch_size = 0
        self._running = False
