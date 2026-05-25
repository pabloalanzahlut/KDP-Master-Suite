"""
KDP Master Suite - UI Effects System (FASE 8.3)
Micro-interacciones suaves para Tkinter: transiciones, hover, press effects.
Implementa interpolación de valores usando root.after() (sin animaciones GPU).
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional, Callable, Dict, Any, Tuple
import math
import time


class SmoothTransition:
    """
    Transición suave de propiedades de widget usando interpolación.
    Simula animaciones CSS en Tkinter con root.after().
    """

    def __init__(self, widget: tk.Widget, steps: int = 15, interval_ms: int = 20):
        self.widget = widget
        self.steps = steps
        self.interval_ms = interval_ms
        self._running = False
        self._on_complete: Optional[Callable] = None

    def set_on_complete(self, callback: Callable) -> 'SmoothTransition':
        self._on_complete = callback
        return self

    def interpolate_padding(self, start_pad: int, end_pad: int) -> None:
        """
        Interpola el padding de un widget entre dos valores.

        Args:
            start_pad: Padding inicial (píxeles)
            end_pad: Padding final (píxeles)
        """
        if self._running:
            return
        self._running = True

        def animate(step: int):
            if step > self.steps:
                try:
                    self.widget.configure(padding=(end_pad, end_pad))
                except Exception:
                    pass
                self._running = False
                if self._on_complete:
                    self._on_complete()
                return
            alpha = step / self.steps
            current_pad = int(start_pad + (end_pad - start_pad) * alpha)
            try:
                self.widget.configure(padding=(current_pad, current_pad))
            except Exception:
                pass
            self.widget.after(self.interval_ms, lambda: animate(step + 1))

        animate(0)

    def interpolate_opacity(self, frame: tk.Frame, start_alpha: float, end_alpha: float) -> None:
        """
        Interpola opacidad simulada usando colores de fondo.

        Args:
            frame: Frame cuyo color de fondo interpolar
            start_alpha: 0.0 a 1.0
            end_alpha: 0.0 a 1.0
        """
        if self._running:
            return
        self._running = True

        # Obtener color base del frame
        bg_color = "#1e293b"
        try:
            bg_color = ttk.Style().lookup("TFrame", "background")
        except Exception:
            pass

        def hex_to_rgb(h: str) -> Tuple[int, int, int]:
            h = h.lstrip('#')
            return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

        def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
            return '#%02x%02x%02x' % rgb

        base_rgb = hex_to_rgb(bg_color)

        def animate(step: int):
            if step > self.steps:
                self._running = False
                if self._on_complete:
                    self._on_complete()
                return
            alpha = step / self.steps
            current_alpha = start_alpha + (end_alpha - start_alpha) * alpha
            # Simular opacidad mezclando con blanco
            mix = lambda c: int(c + (255 - c) * (1 - current_alpha))
            rgb = tuple(mix(c) for c in base_rgb)
            try:
                frame.configure(bg=rgb_to_hex(rgb))
            except Exception:
                pass
            self.widget.after(self.interval_ms, lambda: animate(step + 1))

        animate(0)

    def interpolate_height(self, start_h: int, end_h: int) -> None:
        """
        Interpola la altura de un widget (usando ipady/height).

        Args:
            start_h: Altura inicial (píxeles)
            end_h: Altura final (píxeles)
        """
        if self._running:
            return
        self._running = True

        def animate(step: int):
            if step > self.steps:
                try:
                    self.widget.configure(height=end_h)
                except Exception:
                    pass
                self._running = False
                if self._on_complete:
                    self._on_complete()
                return
            alpha = step / self.steps
            current_h = int(start_h + (end_h - start_h) * alpha)
            try:
                self.widget.configure(height=current_h)
            except Exception:
                pass
            self.widget.after(self.interval_ms, lambda: animate(step + 1))

        animate(0)

    def cancel(self) -> None:
        """Cancela la transición en curso."""
        self._running = False


class HoverEffect:
    """Efecto hover para botones y widgets clickeables."""

    # Colores hover predefinidos por tipo de botón
    HOVER_COLORS = {
        "primary": "#2563eb",
        "success": "#059669",
        "warning": "#d97706",
        "danger": "#dc2626",
        "info": "#0891b2",
        "secondary": "#475569",
        "light": "#e2e8f0",
        "dark": "#0f172a"
    }

    def __init__(self):
        self._active_effects: Dict[int, Dict[str, Any]] = {}
        self._counter = 0

    def apply_hover(self, widget: tk.Widget, bootstyle: str = "primary-outline",
                    scale_factor: float = 1.05) -> int:
        """
        Aplica efecto hover a un botón o label clickeable.

        Args:
            widget: Widget a aplicar hover
            bootstyle: Estilo base del botón
            scale_factor: Factor de escala visual (padding)

        Returns:
            ID del efecto (para cancelación)
        """
        eid = self._counter
        self._counter += 1

        original_padding = None
        try:
            original_padding = widget.cget("padding")
        except Exception:
            pass

        self._active_effects[eid] = {
            "widget": widget,
            "original_padding": original_padding,
            "bootstyle": bootstyle,
            "scale_factor": scale_factor
        }

        # Bind hover enter
        widget.bind("<Enter>", lambda e, _eid=eid: self._on_hover_enter(_eid), add="+")
        widget.bind("<Leave>", lambda e, _eid=eid: self._on_hover_leave(_eid), add="+")

        return eid

    def _on_hover_enter(self, eid: int) -> None:
        """Maneja entrada del mouse al widget."""
        if eid not in self._active_effects:
            return
        effect = self._active_effects[eid]
        widget = effect["widget"]

        try:
            # Efecto visual: cambiar bootstyle a versión sólida
            bs = effect["bootstyle"]
            if "outline" in bs:
                solid_style = bs.replace("-outline", "")
                try:
                    widget.configure(bootstyle=solid_style)
                except Exception:
                    pass
        except Exception:
            pass

    def _on_hover_leave(self, eid: int) -> None:
        """Maneja salida del mouse del widget."""
        if eid not in self._active_effects:
            return
        effect = self._active_effects[eid]
        widget = effect["widget"]

        try:
            # Restaurar estilo original
            try:
                widget.configure(bootstyle=effect["bootstyle"])
            except Exception:
                pass
        except Exception:
            pass

    def remove_hover(self, eid: int) -> None:
        """Elimina el efecto hover de un widget."""
        if eid in self._active_effects:
            effect = self._active_effects.pop(eid)
            try:
                effect["widget"].unbind("<Enter>")
                effect["widget"].unbind("<Leave>")
            except Exception:
                pass

    def cleanup(self) -> None:
        """Limpia todos los efectos hover activos."""
        for eid in list(self._active_effects.keys()):
            self.remove_hover(eid)


class PressEffect:
    """Efecto visual de presión para botones."""

    def __init__(self):
        self._pressed_states: Dict[int, bool] = {}

    def apply_press(self, widget: tk.Widget, press_padding: int = 2) -> int:
        """
        Aplica efecto de presión al hacer clic en un botón.

        Args:
            widget: Botón a aplicar efecto
            press_padding: Padding adicional al presionar (simula hundimiento)

        Returns:
            ID del efecto
        """
        eid = id(widget)
        self._pressed_states[eid] = False

        widget.bind("<ButtonPress-1>", lambda e: self._on_press(widget, press_padding), add="+")
        widget.bind("<ButtonRelease-1>", lambda e: self._on_release(widget), add="+")

        return eid

    def _on_press(self, widget: tk.Widget, press_padding: int) -> None:
        """Aplica efecto visual de presión."""
        try:
            current_padding = widget.cget("padding")
            if isinstance(current_padding, tuple) and len(current_padding) >= 2:
                new_padding = (current_padding[0] + press_padding,
                               current_padding[1] + press_padding)
                widget.configure(padding=new_padding)
        except Exception:
            pass

    def _on_release(self, widget: tk.Widget) -> None:
        """Restaura el estado normal al soltar."""
        try:
            current_padding = widget.cget("padding")
            if isinstance(current_padding, tuple) and len(current_padding) >= 2:
                new_padding = (max(0, current_padding[0] - 2),
                               max(0, current_padding[1] - 2))
                widget.configure(padding=new_padding)
        except Exception:
            pass

    def cleanup(self) -> None:
        """Limpia todos los estados de presión."""
        self._pressed_states.clear()


class UIEffectsManager:
    """
    Gestor central de efectos UI.
    Combina transiciones suaves, hover effects y press effects.
    """

    def __init__(self):
        self.hover = HoverEffect()
        self.press = PressEffect()

    def create_smooth_transition(self, widget: tk.Widget, steps: int = 15,
                                  interval_ms: int = 20) -> SmoothTransition:
        """
        Crea una transición suave para un widget.

        Args:
            widget: Widget a animar
            steps: Número de pasos de interpolación
            interval_ms: Intervalo entre pasos (ms)

        Returns:
            Objeto SmoothTransition configurado
        """
        return SmoothTransition(widget, steps, interval_ms)

    def fade_in_widget(self, widget: tk.Widget, duration_ms: int = 300) -> None:
        """
        Efecto fade-in para un widget.
        Aparece gradualmente interpolando padding.

        Args:
            widget: Widget a mostrar
            duration_ms: Duración total de la animación (ms)
        """
        steps = max(5, duration_ms // 20)
        transition = SmoothTransition(widget, steps=steps, interval_ms=20)
        transition.interpolate_padding(0, 12)

    def slide_down_widget(self, widget: tk.Widget, duration_ms: int = 250) -> None:
        """
        Efecto slide-down para un widget.

        Args:
            widget: Widget a mostrar
            duration_ms: Duración total (ms)
        """
        steps = max(5, duration_ms // 20)
        transition = SmoothTransition(widget, steps=steps, interval_ms=20)
        transition.interpolate_height(0, 50)

    def cleanup(self) -> None:
        """Limpia todos los efectos activos."""
        self.hover.cleanup()
        self.press.cleanup()


# Instancia global para acceso conveniente
ui_effects = UIEffectsManager()
