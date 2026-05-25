"""
KDP Master Suite - Animation Frame (FASE 8.3 / FASE 8.6)
Sistema de animación basado en requestAnimationFrame para Tkinter.
Proporciona un loop de animación optimizado con 60fps objetivo (16.6ms por frame).
"""

import tkinter as tk
import time
from typing import Callable, Dict, List, Optional, Any
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)

TARGET_FPS = 60
FRAME_INTERVAL_MS = int(1000 / TARGET_FPS)  # ~16ms


@dataclass
class AnimationTask:
    """Tarea de animación individual."""
    callback: Callable
    duration_ms: int = 0  # 0 = indefinido
    start_time: float = 0.0
    completed: bool = False
    paused: bool = False
    name: str = ""
    last_frame_time: float = 0.0


class AnimationFrame:
    """
    Loop de animación principal.
    Ejecuta callbacks en cada frame mientras dure la animación.
    Equivalente a requestAnimationFrame() del navegador.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self._tasks: Dict[int, AnimationTask] = {}
        self._next_id = 0
        self._running = False
        self._frame_count = 0
        self._last_frame_time = time.perf_counter()
        self._fps_data: List[float] = []
        self._on_frame: Optional[Callable[[int, float], None]] = None

    def request_frame(self, callback: Callable, duration_ms: int = 0,
                      name: str = "") -> int:
        """
        Solicita un frame de animación.

        Args:
            callback: Función a ejecutar en cada frame.
                      Recibe (progress: float, elapsed_ms: float) -> bool.
                      Retornar True para continuar, False para detener.
            duration_ms: Duración total de la animación (0 = indefinido)
            name: Nombre descriptivo de la animación

        Returns:
            ID de la tarea de animación
        """
        task_id = self._next_id
        self._next_id += 1

        self._tasks[task_id] = AnimationTask(
            callback=callback,
            duration_ms=duration_ms,
            start_time=time.perf_counter(),
            last_frame_time=time.perf_counter(),
            name=name
        )

        if not self._running:
            self._start_loop()

        return task_id

    def cancel_frame(self, task_id: int) -> bool:
        """Cancela una tarea de animación por su ID."""
        if task_id in self._tasks:
            self._tasks[task_id].completed = True
            return True
        return False

    def pause_frame(self, task_id: int) -> bool:
        """Pausa una animación."""
        if task_id in self._tasks:
            self._tasks[task_id].paused = True
            return True
        return False

    def resume_frame(self, task_id: int) -> bool:
        """Reanuda una animación pausada."""
        if task_id in self._tasks:
            self._tasks[task_id].paused = False
            self._tasks[task_id].last_frame_time = time.perf_counter()
            return True
        return False

    def set_on_frame(self, callback: Callable[[int, float], None]) -> None:
        """
        Establece callback global ejecutado en cada frame.
        Recibe (frame_count, fps_actual).
        """
        self._on_frame = callback

    def _start_loop(self) -> None:
        """Inicia el loop de animación principal."""
        if self._running:
            return
        self._running = True
        self._frame_count = 0
        self.root.after(FRAME_INTERVAL_MS, self._tick)

    def _tick(self) -> None:
        """Tick del loop de animación."""
        if not self._running:
            return

        current_time = time.perf_counter()
        elapsed_since_last = current_time - self._last_frame_time
        self._frame_count += 1
        self._last_frame_time = current_time

        # Calcular FPS en tiempo real
        fps = 1.0 / elapsed_since_last if elapsed_since_last > 0 else TARGET_FPS
        self._fps_data.append(fps)
        if len(self._fps_data) > 60:
            self._fps_data.pop(0)

        # Procesar tareas activas
        active_tasks = False
        now = current_time

        for task_id, task in list(self._tasks.items()):
            if task.completed or task.paused:
                if not task.completed:
                    active_tasks = True  # paused still keeps loop alive
                continue

            elapsed_ms = (now - task.start_time) * 1000

            # Calcular progreso
            if task.duration_ms > 0:
                progress = min(1.0, elapsed_ms / task.duration_ms)
            else:
                progress = 0.0

            # Ejecutar callback del frame
            try:
                continue_animation = task.callback(progress, elapsed_ms)
            except Exception as e:
                logger.error(f"[ANIM] Error en tarea '{task.name}' (id={task_id}): {e}")
                task.completed = True
                continue

            if not continue_animation or (task.duration_ms > 0 and elapsed_ms >= task.duration_ms):
                task.completed = True
            else:
                active_tasks = True

        # Callback global de frame
        if self._on_frame:
            try:
                self._on_frame(self._frame_count, fps)
            except Exception:
                pass

        # Limpiar tareas completadas
        self._tasks = {tid: t for tid, t in self._tasks.items() if not t.completed}

        # Continuar o detener el loop
        if active_tasks or self._tasks:
            self.root.after(FRAME_INTERVAL_MS, self._tick)
        else:
            self._running = False

    @property
    def current_fps(self) -> float:
        """FPS actual calculado del último segundo."""
        if not self._fps_data:
            return 0.0
        return sum(self._fps_data[-30:]) / min(30, len(self._fps_data))

    @property
    def active_task_count(self) -> int:
        return len(self._tasks)

    def stop_all(self) -> None:
        """Detiene todas las animaciones activas."""
        for task in self._tasks.values():
            task.completed = True
        self._tasks.clear()
        self._running = False

    def cleanup(self) -> None:
        """Limpia todos los recursos de animación."""
        self.stop_all()
        self._fps_data.clear()
        self._on_frame = None


# Funciones helper para animaciones comunes
def animate_property(widget: tk.Widget, prop: str, start_val: Any, end_val: Any,
                     duration_ms: int = 300, steps: int = 15) -> int:
    """
    Helper para animar propiedades de widgets.

    Args:
        widget: Widget a animar
        prop: Nombre de la propiedad (ej: "padding", "height")
        start_val: Valor inicial
        end_val: Valor final
        duration_ms: Duración en ms
        steps: Número de pasos

    Returns:
        task_id de la animación
    """
    parent = widget.master.master if hasattr(widget, 'master') and hasattr(widget.master, 'master') else widget
    anim = getattr(widget, '_anim_frame', None)
    if not anim:
        return -1

    step_ms = duration_ms // steps if steps > 0 else 20

    def callback(progress: float, elapsed_ms: float) -> bool:
        if progress >= 1.0:
            try:
                if isinstance(end_val, int):
                    widget.configure(**{prop: end_val})
                else:
                    widget.configure(**{prop: end_val})
            except Exception:
                pass
            return False

        # Interpolar
        if isinstance(start_val, (int, float)):
            current = start_val + (end_val - start_val) * progress
            try:
                widget.configure(**{prop: int(current)})
            except Exception:
                pass
        return True

    return anim.request_frame(callback, duration_ms, f"anim_{prop}")


def fade_in_widget(anim_frame: AnimationFrame, widget: tk.Widget,
                   duration_ms: int = 300) -> int:
    """
    Efecto fade-in para un widget.

    Args:
        anim_frame: Instancia de AnimationFrame
        widget: Widget a animar
        duration_ms: Duración en ms

    Returns:
        task_id
    """
    def callback(progress: float, elapsed_ms: float) -> bool:
        if progress >= 1.0:
            widget.configure(padding=(12, 12))
            return False
        padding = int(12 * progress)
        try:
            widget.configure(padding=(padding, padding))
        except Exception:
            pass
        return True

    return anim_frame.request_frame(callback, duration_ms, "fade_in")


def pulse_effect(anim_frame: AnimationFrame, widget: tk.Widget,
                 duration_ms: int = 600, pulse_count: int = 3) -> int:
    """
    Efecto pulso de atención para un widget.

    Args:
        anim_frame: Instancia de AnimationFrame
        widget: Widget a animar
        duration_ms: Duración de cada pulso
        pulse_count: Número de pulsos

    Returns:
        task_id
    """
    pulses_done = [0]

    def callback(progress: float, elapsed_ms: float) -> bool:
        if pulses_done[0] >= pulse_count:
            return False
        # Onda sinusoidal para efecto pulso
        wave = 0.5 + 0.5 * math.sin(progress * 2 * math.pi * pulse_count)
        padding = int(4 + wave * 8)
        try:
            widget.configure(padding=(padding, padding))
        except Exception:
            pass
        if progress >= 1.0:
            pulses_done[0] += 1
        return pulses_done[0] < pulse_count

    return anim_frame.request_frame(callback, duration_ms * pulse_count, "pulse")
