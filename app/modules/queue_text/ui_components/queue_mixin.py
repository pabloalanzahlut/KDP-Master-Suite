"""
Queue Mixin - Módulo 28
======================
Auto-scroll inteligente y atajos de teclado para cola de texto.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-20
"""

import tkinter as tk
from typing import Optional, Callable, Dict, Any
import logging

logger = logging.getLogger(__name__)


class AutoScrollToActive:
    """
    Gestiona el auto-scroll para seguir el ítem activo durante el pipeline:
    extrayendo → limpiando → chunking → analizando → indexando
    """

    def __init__(self, canvas: tk.Canvas, scrollable_frame: tk.Frame):
        self.canvas = canvas
        self.frame = scrollable_frame
        self._auto_scroll_enabled = True
        self._active_item_id: Optional[str] = None

    def enable(self) -> None:
        """Habilita el auto-scroll."""
        self._auto_scroll_enabled = True

    def disable(self) -> None:
        """Deshabilita el auto-scroll."""
        self._auto_scroll_enabled = False

    def set_active_item(self, item_id: str) -> None:
        """
        Establece el ítem activo para seguir.
        
        Args:
            item_id: ID del ítem activo
        """
        self._active_item_id = item_id
        if self._auto_scroll_enabled:
            self._scroll_to_active()

    def _scroll_to_active(self) -> None:
        """Desplaza el canvas al ítem activo."""
        if not self._active_item_id:
            return

        try:
            bbox = self.canvas.bbox(self._active_item_id)
            if bbox:
                self.canvas.yview_moveto(
                    (bbox[1] - 50) / max(1, self.canvas.winfo_height())
                )
        except Exception as e:
            logger.debug(f"Auto-scroll: {e}")

    def scroll_to_item(self, item_id: str) -> None:
        """Desplaza manualmente a un ítem específico."""
        try:
            bbox = self.canvas.bbox(item_id)
            if bbox:
                self.canvas.yview_moveto(
                    (bbox[1] - self.canvas.winfo_height() // 2) / max(1, self._canvas_height())
                )
        except Exception as e:
            logger.warning(f"Scroll to item failed: {e}")

    def _canvas_height(self) -> float:
        """Calcula la altura total del canvas."""
        try:
            return self.canvas.winfo_height() or 1
        except Exception:
            return 1

    def is_enabled(self) -> bool:
        """Verifica si el auto-scroll está habilitado."""
        return self._auto_scroll_enabled


class CopyURLShortcut:
    """
    Atajo de teclado para copiar URL al portapapeles (Ctrl+C).
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._on_copy_callback: Optional[Callable[[str], None]] = None
        self._last_copied_url: Optional[str] = None

    def bind_to_treeview(self, tree) -> None:
        """
        Vincula el atajo Ctrl+C al treeview.
        
        Args:
            tree: Treeview de tkinter
        """
        tree.bind('<Control-c>', self._handle_copy)
        tree.bind('<Control-C>', self._handle_copy)

    def set_copy_callback(self, callback: Callable[[str], None]) -> None:
        """Establece callback para cuando se copia una URL."""
        self._on_copy_callback = callback

    def _handle_copy(self, event) -> str:
        """
        Maneja el evento de copia.
        
        Returns:
            URL copiada
        """
        try:
            if hasattr(self.parent, 'get_selected_url'):
                url = self.parent.get_selected_url()
            else:
                selection = self.parent.tree.selection()
                if selection:
                    url = self.parent.tree.item(selection[0]).get('values', [None])[0]
                else:
                    return ''

            if url:
                self.parent.clipboard_clear()
                self.parent.clipboard_append(url)
                self._last_copied_url = url

                if self._on_copy_callback:
                    self._on_copy_callback(url)

                logger.info(f"URL copied to clipboard: {url}")
                return url

        except Exception as e:
            logger.warning(f"Copy URL failed: {e}")

        return ''

    def get_last_copied(self) -> Optional[str]:
        """Retorna la última URL copiada."""
        return self._last_copied_url


class QueueKeyboardNavigation:
    """
    Navegación por teclado en la cola de texto.
    Arrow keys, Page Up/Down, Home/End.
    """

    def __init__(self, parent: tk.Widget):
        self.parent = parent

    def bind_navigation(self, tree) -> None:
        """
        Vincula teclas de navegación al treeview.
        
        Args:
            tree: Treeview de tkinter
        """
        tree.bind('<Up>', lambda e: self._handle_up(e, tree))
        tree.bind('<Down>', lambda e: self._handle_down(e, tree))
        tree.bind('<Prior>', lambda e: self._handle_page_up(e, tree))
        tree.bind('<Next>', lambda e: self._handle_page_down(e, tree))
        tree.bind('<Home>', lambda e: self._handle_home(e, tree))
        tree.bind('<End>', lambda e: self._handle_end(e, tree))

    def _handle_up(self, event, tree) -> str:
        """Maneja flecha arriba."""
        tree.focus_set()
        return 'break'

    def _handle_down(self, event, tree) -> str:
        """Maneja flecha abajo."""
        tree.focus_set()
        return 'break'

    def _handle_page_up(self, event, tree) -> str:
        """Maneja Page Up."""
        tree.yview_scroll(-1, 'page')
        return 'break'

    def _handle_page_down(self, event, tree) -> str:
        """Maneja Page Down."""
        tree.yview_scroll(1, 'page')
        return 'break'

    def _handle_home(self, event, tree) -> str:
        """Maneja Home."""
        tree.yview_moveto(0)
        return 'break'

    def _handle_end(self, event, tree) -> str:
        """Maneja End."""
        tree.yview_moveto(1)
        return 'break'