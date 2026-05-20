"""
Queue Text Renderer - Módulo 21
================================
Renderizado virtual con lazy loading para colas >1000 transcripciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Optional, Callable, Any
import logging

logger = logging.getLogger(__name__)


class QueueTextRenderer:
    """
    Renderizado virtual con lazy loading para optimizar el rendimiento
    con colas grandes de transcripciones.
    """

    def __init__(self, parent: tk.Widget, item_height: int = 40, visible_items: int = 20):
        self.parent = parent
        self.item_height = item_height
        self.visible_items = visible_items
        self._items: List[Dict[str, Any]] = []
        self._rendered_range = (0, 0)
        self._on_item_click: Optional[Callable] = None
        self._on_item_hover: Optional[Callable] = None

    def set_items(self, items: List[Dict[str, Any]]) -> None:
        """Establece los elementos a renderizar."""
        self._items = items or []
        logger.debug(f"QueueTextRenderer: {len(self._items)} items loaded")

    def get_visible_count(self) -> int:
        """Retorna el número de ítems visibles en el viewport."""
        return min(len(self._items), self.visible_items)

    def render(self, start_index: int = 0) -> List[Dict[str, Any]]:
        """
        Renderiza solo los ítems visibles en el viewport.
        
        Args:
            start_index: Índice inicial del viewport
            
        Returns:
            Lista de ítems a renderizar
        """
        if not self._items:
            return []

        end_index = min(start_index + self.visible_items, len(self._items))
        self._rendered_range = (start_index, end_index)

        visible_items = self._items[start_index:end_index]
        logger.debug(f"Rendering items {start_index} to {end_index}")

        return visible_items

    def get_item_at_index(self, index: int) -> Optional[Dict[str, Any]]:
        """Obtiene el ítem en el índice especificado."""
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def set_click_handler(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Establece el manejador de clicks."""
        self._on_item_click = handler

    def set_hover_handler(self, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Establece el manejador de hover."""
        self._on_item_hover = handler

    def scroll_to_index(self, index: int) -> int:
        """
        Calcula el índice de inicio para scroll hasta el índice especificado.
        
        Args:
            index: Índice destino
            
        Returns:
            Índice de inicio para el viewport
        """
        if index < 0 or index >= len(self._items):
            return 0

        max_start = len(self._items) - self.visible_items
        return max(0, min(index - self.visible_items // 2, max_start))

    def get_total_height(self) -> int:
        """Retorna la altura total del contenido."""
        return len(self._items) * self.item_height

    def get_scroll_position(self, scroll_pos: float) -> int:
        """
        Convierte posición de scroll (0-1) a índice de inicio.
        
        Args:
            scroll_pos: Posición de scroll (0.0 a 1.0)
            
        Returns:
            Índice de inicio
        """
        if not self._items:
            return 0

        max_scroll = max(1, len(self._items) - self.visible_items)
        return int(scroll_pos * max_scroll)