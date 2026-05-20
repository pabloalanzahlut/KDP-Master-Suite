"""
Queue Actions - Módulo 36
=========================
Acciones masivas para la cola (Mover al Final, etc.).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Callable, Optional
import logging

logger = logging.getLogger(__name__)


class MoveToEndAction:
    """Acción masiva para mover ítems seleccionados al final de la cola."""

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._on_action_complete: Optional[Callable] = None

    def execute(self, tree, selected_ids: List[str], all_items: List[str]) -> List[str]:
        """Mueve ítems seleccionados al final."""
        remaining = [item for item in all_items if item not in selected_ids]
        new_order = remaining + selected_ids

        logger.info(f"Moved {len(selected_ids)} items to end")

        if self._on_action_complete:
            self._on_action_complete('move_to_end', selected_ids)

        return new_order

    def create_action_button(self, parent: tk.Frame, tree, on_click: Callable) -> ttk.Button:
        """Crea botón de acción."""
        btn = ttk.Button(
            parent,
            text="⬇️ Mover al Final",
            command=lambda: self._handle_click(tree, on_click)
        )
        return btn

    def _handle_click(self, tree, on_click: Callable) -> None:
        """Maneja click en botón."""
        selected = tree.selection()
        if not selected:
            return

        all_items = tree.get_children()
        new_order = self.execute(tree, list(selected), list(all_items))

        for i, item_id in enumerate(new_order):
            tree.move(item_id, '', i)

        on_click()

    def set_action_complete_callback(self, callback: Callable) -> None:
        """Establece callback para acción completa."""
        self._on_action_complete = callback


class BatchActions:
    """Clase para acciones masivas adicionales."""

    @staticmethod
    def move_to_top(tree, selected_ids: List[str], all_items: List[str]) -> List[str]:
        """Mueve ítems al inicio."""
        remaining = [item for item in all_items if item not in selected_ids]
        return selected_ids + remaining

    @staticmethod
    def delete_items(tree, selected_ids: List[str]) -> None:
        """Elimina ítems seleccionados."""
        for item_id in selected_ids:
            tree.delete(item_id)

    @staticmethod
    def duplicate_items(tree, selected_ids: List[str]) -> Dict[str, str]:
        """Duplica ítems seleccionados."""
        new_ids = {}
        for item_id in selected_ids:
            values = tree.item(item_id, 'values')
            new_id = tree.insert('', 0, values=values)
            new_ids[item_id] = new_id
        return new_ids