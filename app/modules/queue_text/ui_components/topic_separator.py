"""
Topic Separator Line - Módulo 30
==================================
Separador visual de lotes por tema de transcripción.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Dict, Optional, List, Callable
import logging

logger = logging.getLogger(__name__)


class TopicSeparatorLine:
    """
    Inserta líneas divisorias para separar grupos temáticos de texto.
    Útil para organizar la cola por: canal, tema, prioridad, etc.
    """

    SEPARATOR_STYLES = {
        'default': {
            'color': '#475569',
            'height': 2,
            'pattern': '─' * 40
        },
        'accent': {
            'color': '#3b82f6',
            'height': 3,
            'pattern': '─' * 40
        },
        'dashed': {
            'color': '#64748b',
            'height': 1,
            'pattern': ' - - - - - - - - - - - - - - - - - - - '
        },
        'solid': {
            'color': '#1e293b',
            'height': 4,
            'pattern': '█' * 40
        },
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent

    def create_separator(
        self,
        parent: tk.Widget,
        label: str,
        style: str = 'default',
        collapsible: bool = True
    ) -> tk.Frame:
        """
        Crea un separador de tema.
        
        Args:
            parent: Widget padre
            label: Etiqueta del separador (ej: "Tema: Fiscalidad")
            style: Estilo del separador
            collapsible: Si True, permite colapsar el grupo
            
        Returns:
            Frame con el separador
        """
        config = self.SEPARATOR_STYLES.get(style, self.SEPARATOR_STYLES['default'])

        separator = tk.Frame(parent, bg='transparent')

        top_line = tk.Frame(separator, bg=config['color'], height=config['height'])
        top_line.pack(fill=tk.X, pady=(8, 4))

        content = tk.Frame(separator, bg='transparent')
        content.pack(fill=tk.X)

        if collapsible:
            toggle_btn = tk.Button(
                content,
                text='▼',
                font=('Segoe UI', 8),
                bg='transparent',
                fg=config['color'],
                borderwidth=0,
                cursor='hand2',
                command=lambda: self._toggle_group(content, toggle_btn)
            )
            toggle_btn.pack(side=tk.LEFT, padx=(0, 4))

        label_widget = tk.Label(
            content,
            text=label,
            font=('Segoe UI', 9, 'bold'),
            fg=config['color'],
            bg='transparent'
        )
        label_widget.pack(side=tk.LEFT)

        count_label = tk.Label(
            content,
            text='(0)',
            font=('Segoe UI', 8),
            fg='#94a3b8',
            bg='transparent'
        )
        count_label.pack(side=tk.LEFT, padx=(4, 0))

        bottom_line = tk.Frame(separator, bg=config['color'], height=config['height'])
        bottom_line.pack(fill=tk.X, pady=(4, 8))

        return separator

    def _toggle_group(self, content: tk.Frame, toggle_btn: tk.Button) -> None:
        """Alterna la visibilidad del grupo."""
        children = content.winfo_children()
        if len(children) > 2:
            group_frame = children[2]
            if group_frame.winfo_viewable():
                group_frame.pack_forget()
                toggle_btn.config(text='▶')
            else:
                group_frame.pack(fill=tk.X, padx=20)
                toggle_btn.config(text='▼')

    def create_themed_separator(
        self,
        parent: tk.Widget,
        topic_data: Dict
    ) -> tk.Frame:
        """
        Crea un separador con datos temáticos.
        
        Args:
            parent: Widget padre
            topic_data: Datos del tema
            
        Returns:
            Frame con el separador
        """
        topic_name = topic_data.get('name', 'Tema')
        item_count = topic_data.get('count', 0)
        topic_category = topic_data.get('category', 'default')

        style = 'accent' if topic_category == 'priority' else 'default'

        separator = self.create_separator(
            parent,
            f"📁 {topic_name} ({item_count} items)",
            style=style
        )

        return separator

    def add_visual_divider(
        self,
        parent: tk.Widget,
        position: str = 'before'
    ) -> tk.Label:
        """
        Añade un divisor visual simple.
        
        Args:
            parent: Widget padre
            position: 'before' o 'after' del elemento
            
        Returns:
            Label con el divisor
        """
        divider = tk.Label(
            parent,
            text='─' * 50,
            font=('Segoe UI', 6),
            fg='#475569',
            bg='transparent'
        )

        return divider

    def get_separator_height(self, style: str = 'default') -> int:
        """Retorna la altura del separador."""
        config = self.SEPARATOR_STYLES.get(style, self.SEPARATOR_STYLES['default'])
        return config['height'] * 2 + 40