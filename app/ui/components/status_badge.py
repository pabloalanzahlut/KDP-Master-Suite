"""
KDP Master Suite - StatusBadge Component (FASE 8.2)
====================================================
Componente pill de estado semantico reutilizable.
Usa bootstyle de ttkbootstrap cuando es posible, con fallback a COLORS.* tokens.

USO:
    from app.ui.components import StatusBadge

    StatusBadge(parent, "Activo", "success")
    StatusBadge(parent, "Premium", "premium", icon="crown")
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional

try:
    from app.core.design_system import COLORS, FONT, SPACE, DESIGN_SYSTEM_VERSION
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

# ===== FASE 8.2: STATUS BADGE COMPONENT - INICIO =====


class StatusBadge(ttk.Frame):
    """
    Badge de estado semantico (pill) con colores consistentes.

    Args:
        parent: Widget padre
        text: Texto del badge
        variant: Variante de color (success, warning, danger, info, muted, premium)
        icon: Icono opcional (emoji string)

    USO:
        StatusBadge(parent, "Activo", "success")
        StatusBadge(parent, "Error", "danger", icon="X")
        StatusBadge(parent, "IA Ready", "premium", icon="brain")
    """

    STYLES = {
        "success": ("#064e3b", "#10b981"),
        "warning": ("#78350f", "#fbbf24"),
        "danger": ("#7f1d1d", "#f87171"),
        "info": ("#0c4a6e", "#22d3ee"),
        "muted": ("#334155", "#94a3b8"),
        "premium": ("#581c87", "#c084fc"),
    }

    def __init__(self, parent: tk.Widget, text: str, variant: str = "muted",
                 icon: str = "", master=None, **kwargs):
        super().__init__(parent, **kwargs)

        bg, fg = self.STYLES.get(variant, self.STYLES["muted"])
        label_text = f"{icon} {text}" if icon else text

        label_font = (FONT.FAMILY, FONT.SIZE_XS, "bold") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9, "bold")
        label_pad_x = SPACE.SM if DESIGN_SYSTEM_AVAILABLE else 8
        label_pad_y = SPACE.XXS if DESIGN_SYSTEM_AVAILABLE else 2

        ttk.Label(
            self,
            text=label_text,
            font=label_font,
            foreground=fg,
            background=bg,
            padding=(label_pad_x, label_pad_y),
        ).pack()

    @classmethod
    def get_variant_colors(cls, variant: str) -> tuple:
        """Retorna (background, foreground) para una variante."""
        return cls.STYLES.get(variant, cls.STYLES["muted"])

# ===== FASE 8.2: STATUS BADGE COMPONENT - FIN =====
