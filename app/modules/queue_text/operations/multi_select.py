"""
Multi Select Handler - Módulo 35
=================================
Selección múltiple con Ctrl/Shift para lotes de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import List, Set, Callable, Optional
import logging

logger = logging.getLogger(__name__)


class MultiSelectHandler:
    """
    Maneja selección múltiple con Ctrl y Shift.
    """

    def __init__(self, tree):
        self.tree = tree
        self._selected_ids: Set[str] = set()
        self._last_selected_id: Optional[str] = None
        self._on_selection_change: Optional[Callable] = None
        self._bind_events()

    def _bind_events(self) -> None:
        """Vincula eventos de teclado."""
        self.tree.bind('<Control-a>', self._select_all)
        self.tree.bind('<Control-A>', self._select_all)
        self.tree.bind('<Control-d>', self._deselect_all)
        self.tree.bind('<Control-D>', self._deselect_all)

    def _select_all(self, event) -> str:
        """Selecciona todos los ítems."""
        for item_id in self.tree.get_children():
            self.tree.selection_add(item_id)
            self._selected_ids.add(item_id)

        self._notify_change()
        return 'break'

    def _deselect_all(self, event) -> str:
        """Deselecciona todos los ítems."""
        self.tree.selection_remove(*self.tree.get_children())
        self._selected_ids.clear()
        self._notify_change()
        return 'break'

    def handle_click(self, event, item_id: str, ctrl_pressed: bool, shift_pressed: bool) -> None:
        """
        Maneja click según modificadores.
        
        Args:
            event: Evento de tkinter
            item_id: ID del ítem cliqueado
            ctrl_pressed: True si Ctrl está presionado
            shift_pressed: True si Shift está presionado
        """
        if ctrl_pressed:
            self._toggle_selection(item_id)
        elif shift_pressed:
            self._range_selection(item_id)
        else:
            self._single_selection(item_id)

    def _toggle_selection(self, item_id: str) -> None:
        """Alterna selección de ítem."""
        if item_id in self._selected_ids:
            self._selected_ids.discard(item_id)
            self.tree.selection_remove(item_id)
        else:
            self._selected_ids.add(item_id)
            self.tree.selection_add(item_id)

        self._last_selected_id = item_id
        self._notify_change()

    def _single_selection(self, item_id: str) -> None:
        """Selección única."""
        self._selected_ids = {item_id}
        self.tree.selection_set(item_id)
        self._last_selected_id = item_id
        self._notify_change()

    def _range_selection(self, item_id: str) -> None:
        """Selección por rango (Shift)."""
        if not self._last_selected_id:
            self._single_selection(item_id)
            return

        all_items = self.tree.get_children()
        try:
            start_idx = all_items.index(self._last_selected_id)
            end_idx = all_items.index(item_id)

            start, end = sorted([start_idx, end_idx])

            for idx in range(start, end + 1):
                item = all_items[idx]
                self._selected_ids.add(item)
                self.tree.selection_add(item)

        except ValueError:
            pass

        self._notify_change()

    def get_selected_ids(self) -> List[str]:
        """Retorna IDs seleccionados."""
        return list(self._selected_ids)

    def get_selection_count(self) -> int:
        """Retorna número de seleccionados."""
        return len(self._selected_ids)

    def set_selection(self, item_ids: List[str]) -> None:
        """Establece selección manualmente."""
        self._selected_ids = set(item_ids)
        self.tree.selection_set(*item_ids)
        self._notify_change()

    def add_to_selection(self, item_ids: List[str]) -> None:
        """Añade ítems a la selección."""
        self._selected_ids.update(item_ids)
        for item_id in item_ids:
            self.tree.selection_add(item_id)
        self._notify_change()

    def remove_from_selection(self, item_ids: List[str]) -> None:
        """Quita ítems de la selección."""
        self._selected_ids.difference_update(item_ids)
        for item_id in item_ids:
            self.tree.selection_remove(item_id)
        self._notify_change()

    def _notify_change(self) -> None:
        """Notifica cambio de selección."""
        if self._on_selection_change:
            self._on_selection_change(list(self._selected_ids))

    def set_selection_change_callback(self, callback: Callable) -> None:
        """Establece callback para cambio de selección."""
        self._on_selection_change = callback