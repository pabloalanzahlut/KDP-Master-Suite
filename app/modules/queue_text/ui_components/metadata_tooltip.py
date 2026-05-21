"""
Text Metadata Tooltip - Módulo 23
==================================
Vista previa inline de metadatos de texto en hover.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class TextMetadataTooltip:
    """
    Tooltip interactivo que muestra metadatos del texto al hacer hover.
    Muestra: idioma, palabras, densidad, estado de limpieza.
    """

    def __init__(self, parent: tk.Widget, delay_ms: int = 500):
        self.parent = parent
        self.delay_ms = delay_ms
        self._tooltip_window: Optional[tk.Toplevel] = None
        self._current_data: Optional[Dict[str, Any]] = None
        self._show_timer: Optional[Any] = None
        self._on_hide_callback: Optional[Callable] = None

    def show(self, widget: tk.Widget, data: Dict[str, Any]) -> None:
        """
        Muestra el tooltip con los datos del ítem.
        
        Args:
            widget: Widget que dispara el tooltip
            data: Metadatos del ítem de cola
        """
        self._current_data = data
        self._schedule_show(widget)

    def hide(self) -> None:
        """Oculta el tooltip."""
        if self._show_timer:
            try:
                self.parent.after_cancel(self._show_timer)
            except Exception:
                pass

        if self._tooltip_window:
            try:
                self._tooltip_window.destroy()
            except Exception:
                pass
            self._tooltip_window = None
        self._current_data = None

    def _schedule_show(self, widget: tk.Widget) -> None:
        """Programa la muestra del tooltip después del delay."""
        self.hide()

        self._show_timer = self.parent.after(
            self.delay_ms,
            lambda: self._display_tooltip(widget)
        )

    def _display_tooltip(self, widget: tk.Widget) -> None:
        """Muestra la ventana del tooltip."""
        if not self._current_data:
            return

        x = widget.winfo_rootx()
        y = widget.winfo_rooty() + widget.winfo_height() + 5

        self._tooltip_window = tk.Toplevel(self.parent)
        self._tooltip_window.wm_overrideredirect(True)
        self._tooltip_window.wm_geometry(f"+{x}+{y}")

        self._tooltip_window.configure(bg='#1e293b')

        self._build_content()

        self._tooltip_window.bind('<Leave>', lambda e: self.hide())

    def _build_content(self) -> None:
        """Construye el contenido del tooltip."""
        if not self._current_data:
            return

        data = self._current_data

        container = tk.Frame(self._tooltip_window, bg='#1e293b', padx=10, pady=8)
        container.pack()

        title = tk.Label(
            container,
            text="📝 METADATOS DE TEXTO",
            font=('Segoe UI', 10, 'bold'),
            fg='#f8fafc',
            bg='#1e293b'
        )
        title.pack(pady=(0, 8))

        fields = [
            ('🌐 Idioma', data.get('language', 'N/A')),
            ('📊 Palabras', f"{data.get('word_count', 0):,}"),
            ('📈 Densidad', f"{data.get('density_score', 0):.1f}/10"),
            ('🧹 Limpieza', data.get('cleaning_status', 'N/A')),
            ('📦 Chunks', data.get('chunk_count', 0)),
            ('⏱️ Tiempo', f"{data.get('processing_time', 0):.1f}s"),
            ('🏷️ Tags', ', '.join(data.get('tags', [])) or 'Ninguno'),
        ]

        for label, value in fields:
            row = tk.Frame(container, bg='#1e293b')
            row.pack(fill=tk.X, pady=2)

            tk.Label(
                row,
                text=label,
                font=('Segoe UI', 9),
                fg='#94a3b8',
                bg='#1e293b'
            ).pack(side=tk.LEFT)

            tk.Label(
                row,
                text=str(value),
                font=('Segoe UI', 9, 'bold'),
                fg='#f8fafc',
                bg='#1e293b'
            ).pack(side=tk.RIGHT)

    def set_hide_callback(self, callback: Callable) -> None:
        """Establece callback para cuando se oculta el tooltip."""
        self._on_hide_callback = callback

    def update_data(self, data: Dict[str, Any]) -> None:
        """Actualiza los datos sin cerrar el tooltip."""
        self._current_data = data
        if self._tooltip_window and self._tooltip_window.winfo_exists():
            for widget in self._tooltip_window.winfo_children():
                widget.destroy()
            self._build_content()