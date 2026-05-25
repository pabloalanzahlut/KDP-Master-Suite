"""
KDP Master Suite - UI Deferred Manager (FASE 8.2)
Sistema de ejecución diferida para operaciones UI no bloqueantes.
Sigue el patrón FIX-UI-FREEZE v3.6.1: todo bloqueo se difiere post-mainloop().
"""

import tkinter as tk
import threading
import logging
from typing import Callable, List, Tuple, Optional, Any
from enum import Enum, auto

logger = logging.getLogger(__name__)


class DeferredPriority(Enum):
    """Prioridad para pasos diferidos."""
    CRITICAL = auto()
    HIGH = auto()
    NORMAL = auto()
    LOW = auto()


class DeferredStep:
    """Paso individual en la cola de arranque diferido."""

    def __init__(self, name: str, callback: Callable, priority: DeferredPriority = DeferredPriority.NORMAL,
                 delay_ms: int = 0, threaded: bool = False, fallback: Optional[Callable] = None,
                 condition: Optional[Callable[[], bool]] = None):
        self.name = name
        self.callback = callback
        self.priority = priority
        self.delay_ms = delay_ms
        self.threaded = threaded
        self.fallback = fallback
        self.condition = condition
        self.completed = False
        self.error: Optional[str] = None


class UIDeferredManager:
    """
    Gestor de ejecución diferida para operaciones UI.
    Encadena pasos con root.after() para mantener el event loop responsivo.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self._steps: List[DeferredStep] = []
        self._current_index = 0
        self._running = False
        self._aborted = False
        self._thread_pool: List[threading.Thread] = []
        self._on_complete: Optional[Callable] = None
        self._on_error: Optional[Callable[[str, Exception], None]] = None

    def add_step(self, name: str, callback: Callable, priority: DeferredPriority = DeferredPriority.NORMAL,
                 delay_ms: int = 0, threaded: bool = False, fallback: Optional[Callable] = None,
                 condition: Optional[Callable[[], bool]] = None) -> 'UIDeferredManager':
        """Agrega un paso a la cola de ejecución diferida."""
        step = DeferredStep(name, callback, priority, delay_ms, threaded, fallback, condition)
        self._steps.append(step)
        return self

    def set_on_complete(self, callback: Callable) -> 'UIDeferredManager':
        """Establece callback cuando todos los pasos se completen."""
        self._on_complete = callback
        return self

    def set_on_error(self, callback: Callable[[str, Exception], None]) -> 'UIDeferredManager':
        """Establece callback cuando un paso falla."""
        self._on_error = callback
        return self

    def run(self, start_delay_ms: int = 50) -> None:
        """Inicia la ejecución encadenada de todos los pasos."""
        if self._running:
            return
        self._running = True
        self._current_index = 0
        self._aborted = False
        self.root.after(start_delay_ms, self._execute_next)

    def abort(self) -> None:
        """Cancela la ejecución de pasos restantes."""
        self._aborted = True
        self._running = False

    def _execute_next(self) -> None:
        """Ejecuta el siguiente paso en la cola."""
        if self._aborted:
            return

        # Saltar pasos ya completados
        while self._current_index < len(self._steps) and self._steps[self._current_index].completed:
            self._current_index += 1

        if self._current_index >= len(self._steps):
            self._running = False
            if self._on_complete:
                try:
                    self._on_complete()
                except Exception as e:
                    logger.error(f"Error en callback on_complete: {e}")
            return

        step = self._steps[self._current_index]

        # Verificar condición
        if step.condition is not None:
            try:
                if not step.condition():
                    logger.info(f"[DEFERRED] Saltando paso '{step.name}' (condición no cumplida)")
                    step.completed = True
                    self._current_index += 1
                    self.root.after(10, self._execute_next)
                    return
            except Exception as e:
                logger.warning(f"[DEFERRED] Error en condición del paso '{step.name}': {e}")
                step.completed = True
                self._current_index += 1
                self.root.after(10, self._execute_next)
                return

        if step.threaded:
            self._execute_threaded(step)
        else:
            self._execute_direct(step)

    def _execute_direct(self, step: DeferredStep) -> None:
        """Ejecuta paso directamente en el hilo principal con after()."""
        if step.delay_ms > 0:
            self.root.after(step.delay_ms, lambda: self._run_step(step))
        else:
            self._run_step(step)

    def _execute_threaded(self, step: DeferredStep) -> None:
        """Ejecuta paso en un hilo separado, vuelve al main con after()."""
        def threaded_work():
            try:
                result = step.callback()
                self.root.after(0, lambda: self._step_completed(step, None, result))
            except Exception as e:
                self.root.after(0, lambda: self._step_completed(step, e, None))

        thread = threading.Thread(target=threaded_work, daemon=True, name=f"deferred-{step.name}")
        self._thread_pool.append(thread)
        thread.start()

    def _run_step(self, step: DeferredStep) -> None:
        """Ejecuta un paso y maneja su resultado."""
        try:
            result = step.callback()
            self._step_completed(step, None, result)
        except Exception as e:
            self._step_completed(step, e, None)

    def _step_completed(self, step: DeferredStep, error: Optional[Exception], result: Any) -> None:
        """Maneja la finalización de un paso (éxito o error)."""
        if error:
            step.error = str(error)
            logger.error(f"[DEFERRED] Paso '{step.name}' falló: {error}")
            if step.fallback:
                try:
                    step.fallback()
                except Exception as fb_error:
                    logger.error(f"[DEFERRED] Fallback del paso '{step.name}' falló: {fb_error}")
            if self._on_error:
                try:
                    self._on_error(step.name, error)
                except Exception as cb_error:
                    logger.error(f"[DEFERRED] Error en on_error callback: {cb_error}")
        else:
            logger.info(f"[DEFERRED] Paso '{step.name}' completado exitosamente")

        step.completed = True
        self._current_index += 1
        self.root.after(10, self._execute_next)

    @property
    def progress(self) -> Tuple[int, int]:
        """Retorna (completados, total) pasos."""
        completed = sum(1 for s in self._steps if s.completed)
        return (completed, len(self._steps))

    @property
    def is_running(self) -> bool:
        return self._running

    def cleanup_threads(self) -> None:
        """Limpia hilos completados."""
        self._thread_pool = [t for t in self._thread_pool if t.is_alive()]

    def reset(self) -> None:
        """Reinicia el gestor para un nuevo ciclo."""
        self.abort()
        self._steps.clear()
        self._current_index = 0
        self._thread_pool.clear()
        self._on_complete = None
        self._on_error = None
