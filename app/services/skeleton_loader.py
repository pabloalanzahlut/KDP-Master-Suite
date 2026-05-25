"""
KDP Master Suite - Skeleton Loader (FASE 8.2)
Crea placeholders animados tipo "skeleton screen" para carga de datos.
Mejora percepción de rendimiento mientras se cargan datos pesados.
"""

import tkinter as tk
from tkinter import ttk
import threading
from typing import Optional, List

try:
    from app.core.design_system import design_tokens, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


class SkeletonRow:
    """Fila esqueleto individual animada."""

    def __init__(self, parent: tk.Widget, height: int = 28, width_pct: float = 1.0):
        self.frame = ttk.Frame(parent, style="primary.TFrame")
        self.frame.pack(fill=tk.X, pady=2, ipady=height // 2)

        bar_width = int(200 * width_pct)
        self.bar = ttk.Label(
            self.frame,
            text=" " * int(bar_width / 6)
        )
        self.bar.pack(fill=tk.X, padx=10, pady=2)

    def destroy(self) -> None:
        try:
            self.frame.destroy()
        except Exception:
            pass


class SkeletonLoaderFactory:
    """
    Fabrica de skeleton loaders para componentes UI pesados.
    Soporta Treeview, Text, y paneles de metricas.
    """

    def __init__(self):
        self._active_loaders: List[List[SkeletonRow]] = []

    def create_treeview_skeleton(self, parent: tk.Widget, rows: int = 8, columns: int = 4,
                                  row_height: int = 28) -> ttk.Frame:
        """Crea un skeleton loader con aspecto de tabla para Treeviews."""
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)

        # Header simulado
        header_frame = ttk.Frame(container)
        header_frame.pack(fill=tk.X, pady=(0, 4), ipady=4)
        ttk.Label(header_frame, text=" " * 80, style="secondary.TLabel").pack(fill=tk.X, padx=10)

        # Filas de datos simuladas con anchos variables
        rows_list: List[SkeletonRow] = []
        for i in range(rows):
            width_variation = 0.6 + (i % 3) * 0.2
            row = SkeletonRow(container, height=row_height, width_pct=width_variation)
            rows_list.append(row)

        self._active_loaders.append(rows_list)
        return container

    def create_text_skeleton(self, parent: tk.Widget, lines: int = 6) -> ttk.Frame:
        """Crea un skeleton loader para paneles de texto/logs."""
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)

        rows_list: List[SkeletonRow] = []
        for i in range(lines):
            width_pct = 0.5 + (i % 3) * 0.15
            row = SkeletonRow(container, height=16, width_pct=width_pct)
            rows_list.append(row)

        self._active_loaders.append(rows_list)
        return container

    def create_metric_skeleton(self, parent: tk.Widget, cards: int = 4) -> ttk.Frame:
        """Crea un skeleton loader para paneles de metricas (cards)."""
        container = ttk.Frame(parent)
        container.pack(fill=tk.BOTH, expand=True)

        # Filas de cards
        cards_row = ttk.Frame(container)
        cards_row.pack(fill=tk.X, pady=4)

        rows_list: List[SkeletonRow] = []
        for i in range(cards):
            card_frame = ttk.LabelFrame(
                cards_row,
                text="   ",
                padding=(16, 16)
            )
            card_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                           padx=8, pady=8)

            # Valor simulado
            ttk.Label(card_frame, text="----", font=("Segoe UI", 18, "bold")).pack()
            # Label simulado
            ttk.Label(card_frame, text="Cargando...").pack()
            rows_list.append(SkeletonRow(card_frame, height=10, width_pct=0.4))

        self._active_loaders.append(rows_list)
        return container

    def destroy_all(self) -> None:
        """Destruye todos los skeleton loaders activos."""
        for rows in self._active_loaders:
            for row in rows:
                try:
                    row.destroy()
                except Exception:
                    pass
        self._active_loaders.clear()

    def replace_with_content(self, skeleton_frame: ttk.Frame, content_callback) -> None:
        """Reemplaza un skeleton loader con contenido real de forma suave."""
        parent = skeleton_frame.master
        try:
            skeleton_frame.destroy()
        except Exception:
            pass
        try:
            content_callback(parent)
        except Exception as e:
            print(f"[SKELETON] Error al reemplazar skeleton con contenido: {e}")
