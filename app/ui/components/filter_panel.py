"""
KDP Master Suite - FilterPanel Component (FASE 8.2)
====================================================
Panel de filtros colapsable reutilizable.
Proporciona metodos para anadir entradas de texto, comboboxes y alternar visibilidad.

USO:
    from app.ui.components import FilterPanel

    panel = FilterPanel(parent, "Filtros")
    panel.add_entry("Buscar:", search_var)
    panel.add_combobox("Estado:", status_var, ["Todos", "Activo"])
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional, List, Any

try:
    from app.core.design_system import COLORS, FONT, SPACE, DESIGN_SYSTEM_VERSION
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

# ===== FASE 8.2: FILTER PANEL COMPONENT - INICIO =====


class FilterPanel(ttk.LabelFrame):
    """
    Panel de filtros colapsable con campos de entrada y seleccion.

    Args:
        parent: Widget padre
        title: Titulo del panel (se muestra en el borde del LabelFrame)
        collapsed: Si True, el panel inicia colapsado

    USO:
        panel = FilterPanel(parent, "Filtros Avanzados")
        panel.add_entry("Buscar:", search_var, placeholder="Escribe aqui...")
        panel.add_combobox("Tipo:", type_var, ["Todos", "Video", "Audio"])
        panel.toggle()  # colapsar/expandir
    """

    def __init__(self, parent: tk.Widget, title: str = "", collapsed: bool = False, **kwargs):
        super().__init__(parent, text=f" {title} " if title else "", **kwargs)
        self._collapsed = collapsed
        self._content = ttk.Frame(self)
        self._content.pack(fill=tk.BOTH, expand=True, padx=SPACE.SM, pady=SPACE.SM)
        if collapsed:
            self._content.pack_forget()

    def add_entry(self, label: str, textvariable: tk.Variable,
                  placeholder: str = "") -> ttk.Entry:
        """
        Anade un campo de entrada etiquetado al panel.

        Args:
            label: Texto de la etiqueta
            textvariable: Variable tkinter asociada
            placeholder: Texto placeholder inicial

        Returns:
            ttk.Entry creado
        """
        row = ttk.Frame(self._content)
        row.pack(fill=tk.X, pady=SPACE.XS)
        lbl_font = (FONT.FAMILY, FONT.SIZE_SM) if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 10)
        ttk.Label(row, text=label, width=15, font=lbl_font).pack(side=tk.LEFT)
        entry = ttk.Entry(row, textvariable=textvariable)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        if placeholder:
            entry.insert(0, placeholder)
        return entry

    def add_combobox(self, label: str, textvariable: tk.Variable,
                     values: List[str]) -> ttk.Combobox:
        """
        Anade un combobox etiquetado al panel.

        Args:
            label: Texto de la etiqueta
            textvariable: Variable tkinter asociada
            values: Lista de opciones del combobox

        Returns:
            ttk.Combobox creado
        """
        row = ttk.Frame(self._content)
        row.pack(fill=tk.X, pady=SPACE.XS)
        lbl_font = (FONT.FAMILY, FONT.SIZE_SM) if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 10)
        ttk.Label(row, text=label, width=15, font=lbl_font).pack(side=tk.LEFT)
        cb = ttk.Combobox(row, textvariable=textvariable, values=values, state="readonly")
        cb.pack(side=tk.LEFT, fill=tk.X, expand=True)
        if values:
            textvariable.set(values[0])
        return cb

    def toggle(self) -> None:
        """Alterna entre colapsado y expandido."""
        if self._collapsed:
            self._content.pack(fill=tk.BOTH, expand=True, padx=SPACE.SM, pady=SPACE.SM)
        else:
            self._content.pack_forget()
        self._collapsed = not self._collapsed

    @property
    def is_collapsed(self) -> bool:
        """Retorna True si el panel esta colapsado."""
        return self._collapsed

# ===== FASE 8.2: FILTER PANEL COMPONENT - FIN =====
