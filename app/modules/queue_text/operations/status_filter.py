"""
Real Time Status Filter - Módulo 34
====================================
Filtro de estado en tiempo real para pipeline de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import logging
import tkinter as tk
from tkinter import ttk

logger = logging.getLogger(__name__)
from typing import Dict, List, Callable, Optional, Set

logger = logging.getLogger(__name__)


class RealTimeStatusFilter:
    """
    Pestañas rápidas: Todos, Pendientes, Extrayendo, Limpiando,
    Indexados, Fallidos.
    """

    STATUS_TABS = {
        'all': {'label': 'Todos', 'icon': '📋'},
        'pending': {'label': 'Pendientes', 'icon': '⏳'},
        'extracting': {'label': 'Extrayendo', 'icon': '📥'},
        'cleaning': {'label': 'Limpiando', 'icon': '🧹'},
        'indexing': {'label': 'Indexados', 'icon': '📦'},
        'completed': {'label': 'Completados', 'icon': '✅'},
        'failed': {'label': 'Fallidos', 'icon': '❌'},
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._current_filter = 'all'
        self._on_filter_change: Optional[Callable] = None

    def create_filter_tabs(self, parent_frame: tk.Frame) -> ttk.Notebook:
        """
        Crea las pestañas de filtro.
        
        Args:
            parent_frame: Frame padre
            
        Returns:
            Notebook con las pestañas
        """
        notebook = ttk.Notebook(parent_frame)
        notebook.pack(fill=tk.X, pady=(0, 10))

        for status_key, config in self.STATUS_TABS.items():
            tab = tk.Frame(notebook, bg='transparent')
            notebook.add(tab, text=f"{config['icon']} {config['label']}")

            notebook.tab(notebook.tabs()[-1]).bind(
                '<Button-1>',
                lambda e, s=status_key: self._on_tab_click(s)
            )

        return notebook

    def _on_tab_click(self, status: str) -> None:
        """Maneja click en pestaña."""
        self._current_filter = status

        if self._on_filter_change:
            self._on_filter_change(status)

    def set_filter_change_callback(self, callback: Callable) -> None:
        """Establece callback para cambio de filtro."""
        self._on_filter_change = callback

    def filter_items(self, items: List[Dict]) -> List[Dict]:
        """
        Filtra los ítems según el filtro actual.
        
        Args:
            items: Lista de ítems
            
        Returns:
            Ítems filtrados
        """
        if self._current_filter == 'all':
            return items

        filtered = []
        for item in items:
            status = item.get('status', '').lower()
            if status == self._current_filter:
                filtered.append(item)

        return filtered

    def get_current_filter(self) -> str:
        """Retorna el filtro actual."""
        return self._current_filter