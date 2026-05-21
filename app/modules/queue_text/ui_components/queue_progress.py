"""
Queue Progress Indicator - Módulo 22
=====================================
Barra de progreso de parsing por fila con estados granulares.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class QueueProgressIndicator:
    """
    Indicador visual de progreso por ítem de cola.
    Muestra estados: extrayendo → limpiando → indexando → completado
    """

    STATES = {
        'pending': {'color': '#64748b', 'text': 'Pendiente'},
        'extracting': {'color': '#3b82f6', 'text': 'Extrayendo'},
        'cleaning': {'color': '#f59e0b', 'text': 'Limpiando'},
        'chunking': {'color': '#8b5cf6', 'text': 'Dividiendo'},
        'analyzing': {'color': '#06b6d4', 'text': 'Analizando'},
        'indexing': {'color': '#10b981', 'text': 'Indexando'},
        'completed': {'color': '#22c55e', 'text': 'Completado'},
        'failed': {'color': '#ef4444', 'text': 'Fallido'},
    }

    def __init__(self, parent: tk.Widget, width: int = 200, height: int = 16):
        self.parent = parent
        self.width = width
        self.height = height
        self._current_state = 'pending'
        self._progress = 0.0

    def set_state(self, state: str, progress: float = 0.0) -> None:
        """
        Establece el estado actual del progreso.
        
        Args:
            state: Estado del pipeline
            progress: Progreso (0.0 a 1.0)
        """
        if state not in self.STATES:
            logger.warning(f"Unknown state: {state}")
            return

        self._current_state = state
        self._progress = max(0.0, min(1.0, progress))

    def create_widget(self, row_data: Optional[Dict] = None) -> ttk.Frame:
        """
        Crea el widget de progreso para una fila.
        
        Args:
            row_data: Datos de la fila para recuperar estado/progreso
            
        Returns:
            Frame con el indicador de progreso
        """
        container = ttk.Frame(self.parent)

        progress_bar = ttk.Progressbar(
            container,
            length=self.width,
            maximum=100,
            mode='determinate'
        )
        progress_bar.pack(fill=tk.X, pady=(2, 0))

        state_info = self.STATES.get(self._current_state, self.STATES['pending'])

        label = tk.Label(
            container,
            text=f"{state_info['text']} ({int(self._progress * 100)}%)",
            font=('Segoe UI', 8),
            fg=state_info['color']
        )
        label.pack(pady=(0, 2))

        progress_bar['value'] = self._progress * 100

        return container

    def update_widget(self, widget: ttk.Frame, state: str, progress: float) -> None:
        """
        Actualiza un widget existente con nuevo estado.
        
        Args:
            widget: Widget a actualizar
            state: Nuevo estado
            progress: Nuevo progreso (0.0 a 1.0)
        """
        self.set_state(state, progress)

        progress_bar = widget.winfo_children()[0]
        progress_bar['value'] = self._progress * 100

        label = widget.winfo_children()[1]
        state_info = self.STATES.get(state, self.STATES['pending'])
        label.config(text=f"{state_info['text']} ({int(self._progress * 100)}%)", fg=state_info['color'])

    def get_color_for_state(self, state: str) -> str:
        """Retorna el color asociados al estado."""
        return self.STATES.get(state, {}).get('color', '#64748b')

    def get_text_for_state(self, state: str) -> str:
        """Retorna el texto asociado al estado."""
        return self.STATES.get(state, {}).get('text', 'Desconocido')