"""
KDP Master Suite - Focus Ring Manager (FASE 8.2 / FASE 8.5)
Sistema de accesibilidad y navegación por teclado para Tkinter.
Implementa focus rings visibles WCAG 2.1 AA y navegación completa sin mouse.
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Dict, List, Tuple, Optional, Callable, Set

try:
    from app.core.design_system import design_tokens
except ImportError:
    design_tokens = None

try:
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

FOCUS_COLOR = "#378ADD"
FOCUS_WIDTH = 2
TAB_GROUP_SEQUENCE = 100


class FocusableWidget:
    """Wrapper para un widget enfocable con metadatos."""

    def __init__(self, widget: tk.Widget, group: int = 0, label: str = "",
                 shortcut: Optional[str] = None, tooltip: str = ""):
        self.widget = widget
        self.group = group
        self.label = label
        self.shortcut = shortcut
        self.tooltip = tooltip
        self.has_focus = False


class FocusRingManager:
    """
    Gestor de anillos de foco y navegación por teclado.
    Aplica focus rings visibles y mantiene orden de tabulación inteligente.

    Uso:
        focus_mgr = FocusRingManager(root)
        focus_mgr.register(widget, group=1, label="Buscar", shortcut="Ctrl+F")
        focus_mgr.enable_global_shortcuts()
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self._registry: Dict[int, FocusableWidget] = {}
        self._next_id = 0
        self._groups: Dict[int, List[int]] = {}
        self._shortcuts: Dict[str, int] = {}
        self._current_focus: Optional[int] = None
        self._global_shortcuts_enabled = False
        self._on_focus_change: Optional[Callable[[int, Optional[int]], None]] = None

        # Aplicar focus ring por defecto a botones y entries
        self._apply_default_focus_style()

    def _apply_default_focus_style(self) -> None:
        """Aplica estilo de foco a los elementos básicos de ttk."""
        style = ttk.Style()
        focus_color = FOCUS_COLOR

        style.map("TButton",
                  focuscolor=[("focus", focus_color)],
                  focusalign=[("focus", "center")])

        style.map("TEntry",
                  fieldbackground=[("focus", "#ffffff")],
                  bordercolor=[("focus", focus_color)])

        style.map("TCombobox",
                  bordercolor=[("focus", focus_color)])

        style.map("TSpinbox",
                  bordercolor=[("focus", focus_color)])

        style.configure("Focus.TButton",
                        borderwidth=FOCUS_WIDTH,
                        focuscolor=focus_color)

    def register(self, widget: tk.Widget, group: int = 0, label: str = "",
                 shortcut: Optional[str] = None, tooltip: str = "") -> int:
        """
        Registra un widget en el sistema de foco navegable.

        Args:
            widget: Widget Tkinter a registrar
            group: Grupo de navegación (0=principal, 1=sidebar, 2=paneles)
            label: Etiqueta descriptiva para accesibilidad
            shortcut: Atajo de teclado opcional (ej: "Ctrl+F")
            tooltip: Tooltip de ayuda

        Returns:
            ID único del widget registrado
        """
        fid = self._next_id
        self._next_id += 1

        fw = FocusableWidget(widget, group, label, shortcut, tooltip)
        self._registry[fid] = fw

        if group not in self._groups:
            self._groups[group] = []
        self._groups[group].append(fid)

        if shortcut:
            self._shortcuts[shortcut.lower()] = fid

        # Bindear eventos de foco
        widget.bind("<FocusIn>", lambda e, _id=fid: self._on_widget_focus(_id), add="+")
        widget.bind("<FocusOut>", lambda e, _id=fid: self._on_widget_blur(_id), add="+")

        return fid

    def _on_widget_focus(self, fid: int) -> None:
        """Maneja el evento de foco recibido."""
        if fid in self._registry:
            fw = self._registry[fid]
            fw.has_focus = True
            prev_focus = self._current_focus
            self._current_focus = fid

            # Aplicar borde de foco visual
            try:
                if isinstance(fw.widget, ttk.Button):
                    fw.widget.configure(bootstyle=fw.widget.cget("bootstyle").replace("-outline", "") + "-outline" if "outline" not in fw.widget.cget("bootstyle") else fw.widget.cget("bootstyle"))
            except Exception:
                pass

            if self._on_focus_change:
                try:
                    self._on_focus_change(fid, prev_focus)
                except Exception:
                    pass

    def _on_widget_blur(self, fid: int) -> None:
        """Maneja la pérdida de foco."""
        if fid in self._registry:
            self._registry[fid].has_focus = False

    def set_on_focus_change(self, callback: Callable[[int, Optional[int]], None]) -> None:
        """Establece callback cuando el foco cambia de widget."""
        self._on_focus_change = callback

    def enable_global_shortcuts(self) -> None:
        """Habilita atajos de teclado globales registrados."""
        if self._global_shortcuts_enabled:
            return

        for shortcut_key, fid in self._shortcuts.items():
            try:
                self.root.bind(f"<{shortcut_key}>", lambda e, _id=fid: self.focus_widget(_id))
            except Exception as e:
                print(f"[FOCUS] No se pudo bindear atajo '{shortcut_key}': {e}")

        self._global_shortcuts_enabled = True

    def setup_keyboard_navigation(self, bindings: Dict[str, Callable]) -> None:
        """
        Configura la navegación completa por teclado.

        Args:
            bindings: Diccionario {secuencia_tecla: callback}
                      Ej: {"Control-n": lambda: self.next_tab(), "Control-p": lambda: self.prev_tab()}
        """
        for key_sequence, callback in bindings.items():
            try:
                self.root.bind(f"<{key_sequence}>", lambda e, cb=callback: cb())
            except Exception as e:
                print(f"[FOCUS] Error al configurar navegación '{key_sequence}': {e}")

    def setup_tab_order(self, order: List[int]) -> None:
        """
        Define el orden de tabulación específico.

        Args:
            order: Lista de IDs de widgets en orden de tabulación deseado
        """
        for i, fid in enumerate(order[:-1]):
            if fid in self._registry:
                next_fid = order[i + 1]
                if next_fid in self._registry:
                    try:
                        self._registry[fid].widget.bind(
                            "<Tab>",
                            lambda e, nid=next_fid: self._handle_tab(e, nid),
                            add="+"
                        )
                    except Exception:
                        pass

    def _handle_tab(self, event: tk.Event, next_fid: int) -> str:
        """Maneja la tecla Tab para navegación controlada."""
        self.focus_widget(next_fid)
        return "break"

    def focus_widget(self, fid: int) -> bool:
        """
        Fuerza el foco a un widget registrado.

        Args:
            fid: ID del widget a enfocar

        Returns:
            True si se pudo enfocar, False en caso contrario
        """
        if fid not in self._registry:
            return False
        try:
            fw = self._registry[fid]
            fw.widget.focus_set()
            if isinstance(fw.widget, ttk.Entry) or isinstance(fw.widget, tk.Text):
                fw.widget.focus_force()
            return True
        except Exception as e:
            print(f"[FOCUS] Error al enfocar widget {fid}: {e}")
            return False

    def focus_next_in_group(self, group: int = 0) -> bool:
        """
        Mueve el foco al siguiente widget en el grupo especificado.

        Args:
            group: Grupo de navegación

        Returns:
            True si se encontró y enfocó el siguiente widget
        """
        if group not in self._groups:
            return False

        ids = self._groups[group]
        if not ids:
            return False

        current = self._current_focus
        if current in ids:
            current_idx = ids.index(current)
            next_idx = (current_idx + 1) % len(ids)
            return self.focus_widget(ids[next_idx])
        else:
            return self.focus_widget(ids[0])

    def focus_previous_in_group(self, group: int = 0) -> bool:
        """
        Mueve el foco al widget anterior en el grupo.

        Args:
            group: Grupo de navegación

        Returns:
            True si se encontró y enfocó el widget anterior
        """
        if group not in self._groups:
            return False

        ids = self._groups[group]
        if not ids:
            return False

        current = self._current_focus
        if current in ids:
            current_idx = ids.index(current)
            prev_idx = (current_idx - 1 + len(ids)) % len(ids)
            return self.focus_widget(ids[prev_idx])
        else:
            return self.focus_widget(ids[-1])

    def unregister(self, fid: int) -> None:
        """Elimina un widget del sistema de foco."""
        if fid in self._registry:
            fw = self._registry.pop(fid)
            for group, ids in self._groups.items():
                if fid in ids:
                    ids.remove(fid)
            if fw.shortcut and fw.shortcut.lower() in self._shortcuts:
                del self._shortcuts[fw.shortcut.lower()]
            if self._current_focus == fid:
                self._current_focus = None

    @property
    def current_focus(self) -> Optional[int]:
        return self._current_focus

    @property
    def current_focus_widget(self) -> Optional[FocusableWidget]:
        if self._current_focus and self._current_focus in self._registry:
            return self._registry[self._current_focus]
        return None

    def get_focusable_in_group(self, group: int = 0) -> List[int]:
        """Retorna los IDs de widgets enfocables en un grupo."""
        return self._groups.get(group, []).copy()

    def cleanup(self) -> None:
        """Limpia todos los registros de foco."""
        self._registry.clear()
        self._groups.clear()
        self._shortcuts.clear()
        self._current_focus = None
