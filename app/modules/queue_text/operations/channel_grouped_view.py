"""
Channel Grouped View - Módulo 31
=================================
Vistas agrupadas por canal para transcripciones.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Callable
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class ChannelGroupedView:
    """
    Interfaz que colapsa elementos por canal.
    Permite acciones masivas sobre grupos de texto.
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._channels: Dict[str, List[Dict]] = {}
        self._collapsed_channels: set = set()
        self._on_channel_select: Optional[Callable] = None
        self._on_channel_action: Optional[Callable] = None

    def set_items(self, items: List[Dict]) -> None:
        """
        Establece los ítems y agrupa por canal.
        
        Args:
            items: Lista de ítems de cola
        """
        self._channels = defaultdict(list)

        for item in items:
            channel = self._extract_channel(item)
            self._channels[channel].append(item)

        logger.debug(f"Grouped into {len(self._channels)} channels")

    def _extract_channel(self, item: Dict) -> str:
        """Extrae el canal del ítem."""
        url = item.get('url', '')
        channel = item.get('channel', '')

        if channel:
            return channel

        if 'youtube.com' in url or 'youtu.be' in url:
            return 'YouTube'

        return 'Unknown'

    def render(self, parent_frame: tk.Frame) -> None:
        """
        Renderiza la vista agrupada.
        
        Args:
            parent_frame: Frame donde renderizar
        """
        for widget in parent_frame.winfo_children():
            widget.destroy()

        for channel, items in sorted(self._channels.items()):
            self._create_channel_group(parent_frame, channel, items)

    def _create_channel_group(
        self,
        parent: tk.Frame,
        channel: str,
        items: List[Dict]
    ) -> None:
        """Crea un grupo de canal."""
        group_frame = ttk.LabelFrame(parent, text=f"📺 {channel} ({len(items)})")

        if channel in self._collapsed_channels:
            group_frame.pack(fill=tk.X, pady=2, padx=5)
            self._add_collapsed_header(group_frame, channel, items)
        else:
            group_frame.pack(fill=tk.X, pady=5, padx=5)
            self._add_expanded_content(group_frame, channel, items)

    def _add_collapsed_header(
        self,
        parent: tk.Frame,
        channel: str,
        items: List[Dict]
    ) -> None:
        """Añade header colapsado."""
        header = tk.Frame(parent, bg='#1e293b')
        header.pack(fill=tk.X, padx=5, pady=5)

        expand_btn = tk.Button(
            header,
            text='▶',
            font=('Segoe UI', 8),
            bg='transparent',
            fg='#94a3b8',
            borderwidth=0,
            command=lambda: self._toggle_channel(channel)
        )
        expand_btn.pack(side=tk.LEFT)

        tk.Label(
            header,
            text=f"{channel} - {len(items)} items",
            font=('Segoe UI', 9),
            fg='#f8fafc',
            bg='#1e293b'
        ).pack(side=tk.LEFT, padx=5)

    def _add_expanded_content(
        self,
        parent: tk.Frame,
        channel: str,
        items: List[Dict]
    ) -> None:
        """Añade contenido expandido."""
        header = tk.Frame(parent, bg='#1e293b')
        header.pack(fill=tk.X, padx=5, pady=5)

        collapse_btn = tk.Button(
            header,
            text='▼',
            font=('Segoe UI', 8),
            bg='transparent',
            fg='#3b82f6',
            borderwidth=0,
            command=lambda: self._toggle_channel(channel)
        )
        collapse_btn.pack(side=tk.LEFT)

        action_frame = tk.Frame(header, bg='#1e293b')
        action_frame.pack(side=tk.RIGHT)

        for action, label in [('select', '✅'), ('retry', '🔄'), ('delete', '🗑️')]:
            btn = tk.Button(
                action_frame,
                text=label,
                font=('Segoe UI', 10),
                bg='transparent',
                fg='#94a3b8',
                borderwidth=0,
                command=lambda a=action, c=channel: self._handle_action(a, c)
            )
            btn.pack(side=tk.LEFT, padx=2)

    def _toggle_channel(self, channel: str) -> None:
        """Alterna estado colapsado del canal."""
        if channel in self._collapsed_channels:
            self._collapsed_channels.discard(channel)
        else:
            self._collapsed_channels.add(channel)

    def _handle_action(self, action: str, channel: str) -> None:
        """Maneja acciones masivas."""
        if action == 'select' and self._on_channel_select:
            self._on_channel_select(channel, self._channels[channel])
        elif action == 'retry' and self._on_channel_action:
            self._on_channel_action('retry', channel, self._channels[channel])
        elif action == 'delete' and self._on_channel_action:
            self._on_channel_action('delete', channel, self._channels[channel])

    def set_channel_select_callback(self, callback: Callable) -> None:
        """Establece callback para selección de canal."""
        self._on_channel_select = callback

    def set_channel_action_callback(self, callback: Callable) -> None:
        """Establece callback para acciones de canal."""
        self._on_channel_action = callback

    def get_channel_count(self) -> int:
        """Retorna el número de canales."""
        return len(self._channels)

    def get_items_count(self, channel: str) -> int:
        """Retorna el número de ítems en un canal."""
        return len(self._channels.get(channel, []))