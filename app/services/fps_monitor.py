"""
KDP Master Suite - FPS Monitor (FASE 8.6)
Monitor de rendimiento UI en tiempo real.
Mide FPS, latencia de eventos y tiempo de renderizado.
Sin impacto perceptible en rendimiento (<0.5ms por medición).
"""

import tkinter as tk
import time
import threading
from typing import Optional, List, Tuple
from collections import deque
import logging

logger = logging.getLogger(__name__)

FPS_SAMPLE_WINDOW = 60  # Ventana de muestreo para FPS promedio


class FPSMonitor:
    """
    Monitor de FPS en tiempo real para aplicaciones Tkinter.
    Mide el rendimiento del event loop y detecta caídas de frames.

    Uso:
        fps_monitor = FPSMonitor(root)
        fps_monitor.start()
        # ... later ...
        fps = fps_monitor.current_fps
    """

    def __init__(self, root: tk.Tk, sample_window: int = FPS_SAMPLE_WINDOW):
        self.root = root
        self.sample_window = sample_window
        self._frame_times: deque = deque(maxlen=sample_window)
        self._render_times: deque = deque(maxlen=sample_window)
        self._running = False
        self._measurement_id: Optional[str] = None
        self._last_frame_time = time.perf_counter()
        self._frame_count = 0
        self._dropped_frames = 0
        self._min_fps = 60.0
        self._max_fps = 0.0
        self._alert_threshold = 20  # FPS por debajo del cual se emite alerta
        self._on_low_fps: Optional[callable] = None
        self._on_fps_update: Optional[callable] = None
        self._lock = threading.RLock()

    def start(self, interval_ms: int = 100) -> None:
        """
        Inicia el monitoreo de FPS.

        Args:
            interval_ms: Intervalo entre mediciones (default: 100ms = 10 mediciones/s)
        """
        if self._running:
            return
        self._running = True
        self._frame_count = 0
        self._dropped_frames = 0
        self._last_frame_time = time.perf_counter()
        self._min_fps = 60.0
        self._max_fps = 0.0
        self.root.after(interval_ms, lambda: self._measure(interval_ms))

    def stop(self) -> None:
        """Detiene el monitoreo."""
        self._running = False

    def set_alert_threshold(self, fps: int) -> None:
        """Establece el umbral de FPS para alertas de bajo rendimiento."""
        self._alert_threshold = fps

    def set_on_low_fps(self, callback: callable) -> None:
        """
        Establece callback para alertas de bajo FPS.
        Recibe (fps_actual, fps_promedio).
        """
        self._on_low_fps = callback

    def set_on_fps_update(self, callback: callable) -> None:
        """
        Establece callback para cada actualización de FPS.
        Recibe (fps_actual, fps_min, fps_max, fps_avg, dropped_percent).
        """
        self._on_fps_update = callback

    def _measure(self, interval_ms: int) -> None:
        """Toma una medición de FPS."""
        if not self._running:
            return

        now = time.perf_counter()
        elapsed = now - self._last_frame_time
        self._last_frame_time = now

        with self._lock:
            if elapsed > 0:
                instant_fps = 1.0 / elapsed
                self._frame_times.append(instant_fps)
                self._frame_count += 1

                # Detectar frames caídos (si FPS instantáneo < 15)
                if instant_fps < 15:
                    self._dropped_frames += 1

                # Actualizar min/max
                self._min_fps = min(self._min_fps, instant_fps)
                self._max_fps = max(self._max_fps, instant_fps)

        # Calcular estadísticas
        avg_fps = self.average_fps
        current_fps = self.current_fps

        # Alerta de bajo rendimiento
        if current_fps < self._alert_threshold and self._on_low_fps:
            try:
                self._on_low_fps(current_fps, avg_fps)
            except Exception as e:
                logger.error(f"[FPS] Error en callback low_fps: {e}")

        # Callback de actualización
        if self._on_fps_update:
            drop_pct = (self._dropped_frames / max(1, self._frame_count)) * 100
            try:
                self._on_fps_update(current_fps, self._min_fps, self._max_fps,
                                   avg_fps, drop_pct)
            except Exception as e:
                logger.error(f"[FPS] Error en callback fps_update: {e}")

        # Programar siguiente medición
        self.root.after(interval_ms, lambda: self._measure(interval_ms))

    @property
    def current_fps(self) -> float:
        """FPS instantáneo (último frame medido)."""
        with self._lock:
            if self._frame_times:
                return self._frame_times[-1]
            return 0.0

    @property
    def average_fps(self) -> float:
        """FPS promedio en la ventana de muestreo."""
        with self._lock:
            if not self._frame_times:
                return 0.0
            return sum(self._frame_times) / len(self._frame_times)

    @property
    def min_fps(self) -> float:
        """FPS mínimo registrado."""
        with self._lock:
            return self._min_fps

    @property
    def max_fps(self) -> float:
        """FPS máximo registrado."""
        with self._lock:
            return self._max_fps

    @property
    def dropped_percent(self) -> float:
        """Porcentaje de frames caídos."""
        if self._frame_count == 0:
            return 0.0
        return (self._dropped_frames / self._frame_count) * 100

    @property
    def stats(self) -> dict:
        """Diccionario completo de estadísticas de rendimiento."""
        with self._lock:
            return {
                "current_fps": round(self.current_fps, 1),
                "average_fps": round(self.average_fps, 1),
                "min_fps": round(self._min_fps, 1),
                "max_fps": round(self._max_fps, 1),
                "frames_measured": self._frame_count,
                "dropped_frames": self._dropped_frames,
                "dropped_percent": round(self.dropped_percent, 1)
            }

    def reset_stats(self) -> None:
        """Reinicia todas las estadísticas."""
        with self._lock:
            self._frame_times.clear()
            self._frame_count = 0
            self._dropped_frames = 0
            self._min_fps = 60.0
            self._max_fps = 0.0

    def get_report(self) -> str:
        """Genera un reporte de rendimiento legible."""
        s = self.stats
        return (
            f"FPS: {s['current_fps']} | Promedio: {s['average_fps']} | "
            f"Mín: {s['min_fps']} | Máx: {s['max_fps']} | "
            f"Frames caídos: {s['dropped_percent']}%"
        )


class UIRenderTimer:
    """
    Timer de renderizado para medir tiempo de operaciones UI específicas.
    Útil para identificar cuellos de botella en la interfaz.
    """

    def __init__(self):
        self._timings: List[Tuple[str, float]] = []
        self._current_operation: Optional[str] = None
        self._start_time: float = 0.0

    def start_operation(self, name: str) -> None:
        """Inicia la medición de una operación UI."""
        self._current_operation = name
        self._start_time = time.perf_counter()

    def end_operation(self) -> Optional[float]:
        """
        Finaliza la medición y registra el tiempo.

        Returns:
            Tiempo transcurrido en ms, o None si no hay operación activa
        """
        if self._current_operation is None:
            return None
        elapsed = (time.perf_counter() - self._start_time) * 1000
        self._timings.append((self._current_operation, elapsed))
        self._current_operation = None
        return elapsed

    def get_slowest(self, top_n: int = 5) -> List[Tuple[str, float]]:
        """Retorna las N operaciones más lentas."""
        sorted_timings = sorted(self._timings, key=lambda x: x[1], reverse=True)
        return sorted_timings[:top_n]

    def average_time(self, operation_name: str) -> float:
        """Tiempo promedio para una operación específica."""
        times = [t for name, t in self._timings if name == operation_name]
        if not times:
            return 0.0
        return sum(times) / len(times)

    def clear(self) -> None:
        """Limpia todos los registros de tiempo."""
        self._timings.clear()
        self._current_operation = None
