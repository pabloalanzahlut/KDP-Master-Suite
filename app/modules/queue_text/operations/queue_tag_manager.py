"""
Queue Tag Manager - Módulo 32
=============================
Sistema de etiquetas manuales para ítems en cola.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Callable, Set
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class QueueTagManager:
    """
    Permite añadir tags a ítems en cola antes de procesarlos.
    Útil para pre-clasificación temática.
    """

    PRESET_TAGS = {
        'priority': {'color': '#ef4444', 'icon': '🔴'},
        'review': {'color': '#f59e0b', 'icon': '⚠️'},
        'approved': {'color': '#22c55e', 'icon': '✅'},
        'blocked': {'color': '#dc2626', 'icon': '🚫'},
        'in_progress': {'color': '#3b82f6', 'icon': '🔵'},
        'done': {'color': '#10b981', 'icon': '✅'},
        'low_priority': {'color': '#64748b', 'icon': '⚪'},
        'urgent': {'color': '#dc2626', 'icon': '🔥'},
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._item_tags: Dict[str, Set[str]] = defaultdict(set)
        self._custom_tags: Set[str] = set()
        self._on_tag_change: Optional[Callable] = None

    def add_tag(self, item_id: str, tag: str) -> None:
        """
        Añade una etiqueta al ítem.
        
        Args:
            item_id: ID del ítem
            tag: Nombre de la etiqueta
        """
        normalized_tag = tag.lower().strip()

        if normalized_tag not in self._item_tags[item_id]:
            self._item_tags[item_id].add(normalized_tag)

            if self._on_tag_change:
                self._on_tag_change(item_id, 'add', normalized_tag)

            logger.debug(f"Added tag '{normalized_tag}' to item {item_id}")

    def remove_tag(self, item_id: str, tag: str) -> None:
        """
        Elimina una etiqueta del ítem.
        
        Args:
            item_id: ID del ítem
            tag: Nombre de la etiqueta
        """
        normalized_tag = tag.lower().strip()

        if normalized_tag in self._item_tags[item_id]:
            self._item_tags[item_id].discard(normalized_tag)

            if self._on_tag_change:
                self._on_tag_change(item_id, 'remove', normalized_tag)

            logger.debug(f"Removed tag '{normalized_tag}' from item {item_id}")

    def get_tags(self, item_id: str) -> Set[str]:
        """Retorna las etiquetas del ítem."""
        return self._item_tags.get(item_id, set())

    def has_tag(self, item_id: str, tag: str) -> bool:
        """Verifica si el ítem tiene una etiqueta."""
        return tag.lower().strip() in self._item_tags.get(item_id, set())

    def create_tag_selector(
        self,
        parent: tk.Widget,
        item_id: str,
        on_change: Optional[Callable] = None
    ) -> tk.Frame:
        """
        Crea un selector de etiquetas para el ítem.
        
        Args:
            parent: Widget padre
            item_id: ID del ítem
            on_change: Callback al cambiar
            
        Returns:
            Frame con el selector
        """
        container = tk.Frame(parent, bg='transparent')

        current_tags = self.get_tags(item_id)

        tags_frame = tk.Frame(container, bg='transparent')
        tags_frame.pack(fill=tk.X)

        for tag in sorted(current_tags):
            self._create_tag_badge(tags_frame, tag, item_id)

        add_btn = tk.Button(
            tags_frame,
            text='+ Añadir',
            font=('Segoe UI', 8),
            fg='#3b82f6',
            bg='transparent',
            borderwidth=0,
            command=lambda: self._show_tag_menu(tags_frame, item_id, on_change)
        )
        add_btn.pack(side=tk.LEFT, padx=2)

        return container

    def _create_tag_badge(self, parent: tk.Frame, tag: str, item_id: str) -> None:
        """Crea un badge de etiqueta."""
        config = self.PRESET_TAGS.get(tag, {'color': '#64748b', 'icon': '🏷️'})

        badge = tk.Frame(parent, bg=config['color'], padx=4, pady=2)

        label = tk.Label(
            badge,
            text=f"{config['icon']} {tag}",
            font=('Segoe UI', 8),
            fg='#ffffff',
            bg=config['color']
        )
        label.pack(side=tk.LEFT)

        remove_btn = tk.Button(
            badge,
            text='×',
            font=('Segoe UI', 8),
            fg='#ffffff',
            bg=config['color'],
            borderwidth=0,
            command=lambda: self.remove_tag(item_id, tag)
        )
        remove_btn.pack(side=tk.LEFT, padx=(2, 0))

        badge.pack(side=tk.LEFT, padx=2)

    def _show_tag_menu(
        self,
        parent: tk.Frame,
        item_id: str,
        on_change: Optional[Callable]
    ) -> None:
        """Muestra menú de selección de etiquetas."""
        menu = tk.Menu(self.parent, tearoff=0)

        for tag_name, config in self.PRESET_TAGS.items():
            menu.add_command(
                label=f"{config['icon']} {tag_name}",
                command=lambda t=tag_name: self._add_tag_from_menu(t, item_id, parent, on_change)
            )

        menu.add_separator()

        menu.add_command(
            label="➕ Custom...",
            command=lambda: self._show_custom_tag_dialog(item_id, on_change)
        )

        try:
            menu.tk_popup(parent.winfo_rootx(), parent.winfo_rooty() + 20)
        except Exception:
            pass

    def _add_tag_from_menu(
        self,
        tag: str,
        item_id: str,
        parent: tk.Frame,
        on_change: Optional[Callable]
    ) -> None:
        """Añade tag desde el menú."""
        self.add_tag(item_id, tag)

        if on_change:
            on_change(item_id, self.get_tags(item_id))

    def _show_custom_tag_dialog(self, item_id: str, on_change: Optional[Callable]) -> None:
        """Muestra diálogo para标签 personalizada."""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Nueva Etiqueta")
        dialog.geometry("300x100")

        entry = tk.Entry(dialog, font=('Segoe UI', 10))
        entry.pack(pady=10, padx=10, fill=tk.X)

        tk.Button(
            dialog,
            text="Añadir",
            command=lambda: self._add_custom_tag(entry.get(), item_id, dialog, on_change)
        ).pack(pady=5)

    def _add_custom_tag(
        self,
        tag: str,
        item_id: str,
        dialog: tk.Toplevel,
        on_change: Optional[Callable]
    ) -> None:
        """Añade una etiqueta personalizada."""
        if tag.strip():
            self._custom_tags.add(tag.lower().strip())
            self.add_tag(item_id, tag)

            if on_change:
                on_change(item_id, self.get_tags(item_id))

        dialog.destroy()

    def set_tag_change_callback(self, callback: Callable) -> None:
        """Establece callback para cambios de etiqueta."""
        self._on_tag_change = callback

    def get_all_tags(self) -> Set[str]:
        """Retorna todas las etiquetas usadas."""
        all_tags = set(self.PRESET_TAGS.keys())
        all_tags.update(self._custom_tags)
        return all_tags

    def get_items_by_tag(self, tag: str) -> List[str]:
        """Retorna IDs de ítems que tienen la etiqueta."""
        normalized_tag = tag.lower().strip()
        return [
            item_id for item_id, tags in self._item_tags.items()
            if normalized_tag in tags
        ]