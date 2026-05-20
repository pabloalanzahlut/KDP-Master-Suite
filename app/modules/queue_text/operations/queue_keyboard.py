"""
Queue Keyboard - Módulo 40
=========================
Atajos de teclado y navegación para cola de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Callable, Optional, Dict
import logging

logger = logging.getLogger(__name__)


class QueueKeyboardHandler:
    """
    Maneja atajos de teclado para la cola de texto.
    Ctrl+C copiar, Ctrl+V pegar, etc.
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._handlers: Dict[str, Callable] = {}

    def bind_copy_handler(self, tree, callback: Callable[[str], None]) -> None:
        """Vincula Ctrl+C para copiar URL."""
        def on_copy(event):
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                url = item['values'][0] if item['values'] else ''
                if url:
                    self.parent.clipboard_clear()
                    self.parent.clipboard_append(url)
                    callback(url)
            return 'break'

        tree.bind('<Control-c>', on_copy)
        tree.bind('<Control-C>', on_copy)

    def bind_delete_handler(self, tree, callback: Callable) -> None:
        """Vincula Delete para eliminar."""
        def on_delete(event):
            selection = tree.selection()
            if selection:
                callback(selection)
            return 'break'

        tree.bind('<Delete>', on_delete)

    def bind_select_all(self, tree) -> None:
        """Vincula Ctrl+A para seleccionar todo."""
        def on_select_all(event):
            tree.selection_set(*tree.get_children())
            return 'break'

        tree.bind('<Control-a>', on_select_all)
        tree.bind('<Control-A>', on_select_all)

    def bind_navigation(self, tree) -> None:
        """Vincula teclas de navegación."""
        tree.bind('<Up>', lambda e: 'break')
        tree.bind('<Down>', lambda e: 'break')
        tree.bind('<Prior>', lambda e: tree.yview_scroll(-1, 'page'))
        tree.bind('<Next>', lambda e: tree.yview_scroll(1, 'page'))
        tree.bind('<Home>', lambda e: tree.yview_moveto(0))
        tree.bind('<End>', lambda e: tree.yview_moveto(1))

    def register_custom_shortcut(self, key: str, handler: Callable) -> None:
        """Registra atajo personalizado."""
        self._handlers[key] = handler

    def execute_shortcut(self, key: str) -> None:
        """Ejecuta atajo registrado."""
        if key in self._handlers:
            self._handlers[key]()