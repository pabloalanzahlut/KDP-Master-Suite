"""
KDP MASTER SUITE - PLANTILLA OFICIAL DE PESTANAS (FASE 8.3)
=============================================================
Copia este archivo para crear una nueva pestana.

REGLAS OBLIGATORIAS (NO SALTAR):
    1. Importar SOLO desde app.ui.components (NUNCA de sub-modulos)
    2. NUNCA hardcodear colores hex (usar COLORS.*)
    3. NUNCA hardcodear paddings (usar SPACE.*)
    4. Usar componentes de la libreria (MetricCard, StatusBadge, etc.)
    5. Respetar lazy loading (ver _load_tab_on_demand)
    6. Anadir entrada en _tabs_initialized y _tabs_setup_methods de gui_app.py

USO:
    cp app/ui/templates/new_tab_template.py app/ui/tabs/my_new_tab.py
    # Editar setup_new_tab -> setup_my_new_tab
    # Anadir en gui_app.py:
    #   self.tab_my_new = ttk.Frame(self.tab_frame)
    #   self._tabs_setup_methods["tab_my_new"] = "setup_my_new_tab"
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional, Dict, Any

# ===== FASE 8.3: IMPORT UNIFICADO DESDE COMPONENT LIBRARY - INICIO =====
try:
    from app.ui.components import (
        COLORS, SPACE, FONT, RADIUS,                  # Design Tokens
        MetricCard, StatusBadge, FilterPanel,          # Componentes
        EmptyStateView, VirtualTreeview, FocusTrap,    # Utilidades
    )
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    # Fallback minimo para desarrollo sin Design System
    class _Dummy: pass
    COLORS = _Dummy()
    COLORS.ACCENT_PRIMARY = "#3b82f6"
    COLORS.TEXT_PRIMARY = "#f1f5f9"
    COLORS.TEXT_MUTED = "#94a3b8"
    SPACE = _Dummy()
    SPACE.XS = 4; SPACE.SM = 8; SPACE.MD = 16; SPACE.LG = 24; SPACE.XL = 32
    FONT = _Dummy()
    FONT.FAMILY = "Segoe UI"; FONT.SIZE_XS = 9; FONT.SIZE_SM = 10
    FONT.SIZE_MD = 12; FONT.SIZE_XL = 18; FONT.SIZE_2XL = 22
    MetricCard = None; StatusBadge = None; FilterPanel = None
    EmptyStateView = None; VirtualTreeview = None; FocusTrap = None
# ===== FASE 8.3: IMPORT UNIFICADO - FIN =====


# ===== FASE 8.3: SETUP DE PESTANA - INICIO =====
def setup_new_tab_template(self) -> None:
    """
    Configura la pestana NUEVA usando el Design System (FASE 8.3).

    Args:
        self: Instancia de TranscriptionProcessorApp (recibido como self)
    """
    tab = self.tab_new  # <-- CAMBIAR: nombre del atributo de la pestana

    # ═══════════════════════════════════════════════════════════
    # LAZY LOADING: destruir widgets previos si es recarga
    # ═══════════════════════════════════════════════════════════
    for widget in tab.winfo_children():
        widget.destroy()

    # ═══════════════════════════════════════════════════════════
    # HEADER: titulo + descripcion
    # ═══════════════════════════════════════════════════════════
    header = ttk.Frame(tab)
    header.pack(fill=tk.X, pady=(0, SPACE.MD))

    lbl_font = (FONT.FAMILY, FONT.SIZE_2XL, "bold") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 22, "bold")
    ttk.Label(header, text="TITULO DE LA PESTANA", font=lbl_font).pack(side=tk.LEFT)

    desc_font = (FONT.FAMILY, FONT.SIZE_SM) if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 10)
    ttk.Label(header, text="Descripcion de la pestana", font=desc_font,
              foreground=COLORS.TEXT_MUTED).pack(side=tk.LEFT, padx=SPACE.MD)

    # ═══════════════════════════════════════════════════════════
    # KPI CARDS: metricas principales (opcional)
    # ═══════════════════════════════════════════════════════════
    kpi_frame = ttk.Frame(tab)
    kpi_frame.pack(fill=tk.X, pady=(0, SPACE.MD))

    if MetricCard is not None:
        MetricCard(kpi_frame, "Metrica 1", "000", "Trend", "primary").pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=SPACE.XS)
        MetricCard(kpi_frame, "Metrica 2", "000", "Trend", "success").pack(
            side=tk.LEFT, fill=tk.BOTH, expand=True, padx=SPACE.XS)
    else:
        ttk.Label(kpi_frame, text="[MetricCard no disponible - instalar Design System]",
                  font=("Segoe UI", 9, "italic"), foreground="#94a3b8").pack()

    # ═══════════════════════════════════════════════════════════
    # FILTROS: panel colapsable (opcional)
    # ═══════════════════════════════════════════════════════════
    if FilterPanel is not None:
        filters = FilterPanel(tab, "FILTROS")
        filters.pack(fill=tk.X, pady=(0, SPACE.MD))

        # Variables de filtro (definir en __init__ de TranscriptionProcessorApp)
        filters.add_entry("Buscar:", getattr(self, "search_var", tk.StringVar(value="")))
        filters.add_combobox("Estado:", getattr(self, "status_var", tk.StringVar()),
                             ["Todos", "Activo", "Inactivo"])

    # ═══════════════════════════════════════════════════════════
    # CONTENIDO PRINCIPAL: area de datos
    # ═══════════════════════════════════════════════════════════
    content = ttk.Frame(tab, style="Card.TFrame")
    content.pack(fill=tk.BOTH, expand=True)

    # Treeview o lista principal
    columns = ("col1", "col2", "col3")
    tree = ttk.Treeview(content, columns=columns, show="headings", height=15)
    for col in columns:
        tree.heading(col, text=col.replace("col", "Columna "))

    vsb = ttk.Scrollbar(content, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)

    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, SPACE.XS))
    vsb.pack(side=tk.RIGHT, fill=tk.Y)

    # ═══════════════════════════════════════════════════════════
    # FOOTER: paginacion + stats (opcional)
    # ═══════════════════════════════════════════════════════════
    footer = ttk.Frame(tab)
    footer.pack(fill=tk.X, pady=(SPACE.SM, 0))

    ttk.Label(footer, text="Total: 0 elementos",
              font=(FONT.FAMILY, FONT.SIZE_XS) if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9),
              foreground=COLORS.TEXT_MUTED).pack(side=tk.LEFT)

    # ═══════════════════════════════════════════════════════════
    # EMPTY STATE: mostrar cuando no hay datos
    # ═══════════════════════════════════════════════════════════
    # Llamar a _show_empty_state(content) cuando no hay datos
    # Ejemplo:
    # self._empty_state = EmptyStateView(content)
    # self._empty_state.show_no_data(action_callback=lambda: self._load_data())
    # ═══════════════════════════════════════════════════════════

    self.log("[Tab] Pestana inicializada correctamente")
# ===== FASE 8.3: SETUP DE PESTANA - FIN =====
