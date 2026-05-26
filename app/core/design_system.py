"""
KDP Master Suite Design System - UI/UX Phase 4
Centralized design tokens and UI standards for Elite Corporate interface
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import tkinter as tk
import ttkbootstrap as ttk


class DesignTokens:
    """
    Centralized design system following UI/UX Phase 4 standards.
    Provides consistent typography, spacing, colors, and component styling.
    """
    
    # Tipografía
    FONT_FAMILY = "Segoe UI"
    
    FONT_SCALE = {
        "xxl": 24,   # Valores métricas principales
        "xl": 18,    # Títulos secundarios
        "l": 14,     # Texto normal
        "m": 12,     # Etiquetas
        "s": 10,     # Texto pequeño
        "xs": 9      # Notas y ayudas
    }
    
    # Espaciado
    SPACING = {
        "xs": 4,
        "s": 8,
        "m": 12,
        "l": 16,
        "xl": 24
    }
    
    # Radio de bordes
    BORDER_RADIUS = {
        "s": 4,
        "m": 8,
        "l": 12
    }
    
    # Paleta de colores Elite Corporate
    COLORS = {
        "primary": "#3b82f6",      # Azul
        "success": "#10b981",      # Verde
        "warning": "#f59e0b",      # Ámbar
        "error": "#ef4444",        # Rojo
        "info": "#06b6d4",         # Cian
        "dark": "#1e293b",         # Azul oscuro
        "light": "#f8fafc",        # Gris muy claro
        "muted": "#64748b",        # Gris azulado
        "background": "#ffffff",   # Blanco
        "surface": "#f1f5f9",      # Gris superficie
        # Colores extendidos FASE 4
        "teal": "#2dd4bf",         # Teal 400
        "purple": "#a855f7",       # Purple 500
        "slate_950": "#020617",    # Fondo profundo
        "slate_800": "#1e293b",    # Cards/Nav
        "slate_700": "#334155",    # Separadores
        "slate_600": "#475569",    # Texto secundario
        "slate_400": "#94a3b8",    # Texto muted
        "slate_300": "#cbd5e1",    # Texto muted claro
        "emerald_400": "#34d399",  # Verde claro
        "emerald_500": "#10b981",  # Verde
        "emerald_600": "#059669",  # Verde oscuro
        "amber_500": "#f59e0b",    # Ámbar
        "amber_600": "#d97706",    # Ámbar oscuro
        "red_500": "#ef4444",      # Rojo
        "red_600": "#dc2626",      # Rojo oscuro
        "cyan_500": "#06b6d4",     # Cian
        "blue_400": "#60a5fa",     # Azul claro
        "blue_500": "#3b82f6",     # Azul
        "blue_600": "#2563eb",     # Azul oscuro
        "blue_700": "#1d4ed8",     # Azul botón
        "purple_500": "#a855f7",   # Púrpura
        "deep_bg": "#0a0e1a",      # Fondo oscuro profundo
        "white": "#ffffff",
        "black": "#000000",
    }

    # Mapa de colores por tema (claro/oscuro)
    THEME_COLORS = {
        "dark": {
            "bg": "#0f172a",
            "bg_secondary": "#1e293b",
            "bg_tertiary": "#334155",
            "fg": "#f8fafc",
            "fg_secondary": "#cbd5e1",
            "fg_muted": "#94a3b8",
            "accent": "#2dd4bf",
            "accent_hover": "#14b8a6",
            "accent_light": "#60a5fa",
            "card_bg": "#1e293b",
            "border": "#334155",
            "success_bg": "#064e3b",
            "warning_bg": "#451a03",
            "error_bg": "#450a0a",
            "info_bg": "#164e63",
        },
        "light": {
            "bg": "#f8fafc",
            "bg_secondary": "#ffffff",
            "bg_tertiary": "#e2e8f0",
            "fg": "#0f172a",
            "fg_secondary": "#475569",
            "fg_muted": "#64748b",
            "accent": "#3b82f6",
            "accent_hover": "#2563eb",
            "accent_light": "#60a5fa",
            "card_bg": "#ffffff",
            "border": "#e2e8f0",
            "success_bg": "#f0fdf4",
            "warning_bg": "#fffbeb",
            "error_bg": "#fef2f2",
            "info_bg": "#ecfeff",
        }
    }
    
    # Estilos de componentes estándar
    COMPONENT_STYLES = {
        "labelframe": {
            "bootstyle": "light",
            "padding": (SPACING["l"], SPACING["l"])  # (16, 16)
        },
        "entry": {
            "bootstyle": "light",
            "ipady": 4
        },
        "button": {
            "bootstyle": "primary-outline",
            "ipady": 4,
            "ipadx": 8
        }
    }
    
    @classmethod
    def get_font(cls, size_key: str, weight: str = "normal") -> tuple:
        """
        Obtener tupla de fuente estándar.
        
        Args:
            size_key: Clave del tamaño en FONT_SCALE (xxl, xl, l, m, s, xs)
            weight: Peso de fuente ("normal" o "bold")
            
        Returns:
            Tupla (family, size, weight) para usar en tkinter
        """
        size = cls.FONT_SCALE.get(size_key, cls.FONT_SCALE["m"])
        return (cls.FONT_FAMILY, size, weight)
    
    @classmethod
    def get_spacing(cls, key: str) -> int:
        """
        Obtener valor de espaciado estándar.
        
        Args:
            key: Clave del espaciado en SPACING (xs, s, m, l, xl)
            
        Returns:
            Valor entero de píxeles
        """
        return cls.SPACING.get(key, cls.SPACING["m"])
    
    @classmethod
    def get_color(cls, key: str) -> str:
        """
        Obtener color estándar de la paleta.
        
        Args:
            key: Clave del color en COLORS
            
        Returns:
            Valor hexadecimal de color
        """
        return cls.COLORS.get(key, cls.COLORS["muted"])
    
    @classmethod
    def get_theme_color(cls, color_key: str, theme: str = "dark") -> str:
        """
        Obtener color según tema claro/oscuro.

        Args:
            color_key: Clave del color en THEME_COLORS[theme]
            theme: "dark" o "light"

        Returns:
            Valor hexadecimal de color para el tema
        """
        theme_map = cls.THEME_COLORS.get(theme, cls.THEME_COLORS["dark"])
        return theme_map.get(color_key, cls.COLORS.get(color_key, cls.COLORS["muted"]))

    @classmethod
    def get_label_frame_config(cls, text: str = "") -> dict:
        """
        Obtener configuración estándar para ttk.LabelFrame.
        
        Args:
            text: Texto para mostrar en el marco (con formato emoji opcional)
            
        Returns:
            Diccionario de configuración para ttk.LabelFrame
        """
        formatted_text = f" {text} " if text else ""
        return {
            "text": formatted_text,
            "bootstyle": cls.COMPONENT_STYLES["labelframe"]["bootstyle"],
            "padding": cls.COMPONENT_STYLES["labelframe"]["padding"]
        }
    
    @classmethod
    def get_entry_config(cls) -> dict:
        """
        Obtener configuración estándar para ttk.Entry.
        
        Returns:
            Diccionario de configuración para ttk.Entry
        """
        return cls.COMPONENT_STYLES["entry"].copy()
    
    @classmethod
    def get_button_config(cls, variant: str = "primary-outline") -> dict:
        """
        Obtener configuración estándar para ttk.Button.
        
        Args:
            variant: Variante de estilo ("primary-outline", "success", etc.)
            
        Returns:
            Diccionario de configuración para ttk.Button
        """
        config = cls.COMPONENT_STYLES["button"].copy()
        if variant != "primary-outline":
            config["bootstyle"] = variant
        return config


# Instancia singleton para acceso global
design_tokens = DesignTokens()

# Funciones de conveniencia para acceso directo
def get_font(size_key: str, weight: str = "normal") -> tuple:
    """Función de conveniencia para obtener fuente estándar."""
    return design_tokens.get_font(size_key, weight)

def get_spacing(key: str) -> int:
    """Función de conveniencia para obtener espaciado estándar."""
    return design_tokens.get_spacing(key)

def get_color(key: str) -> str:
    """Función de conveniencia para obtener color estándar."""
    return design_tokens.get_color(key)


# ===== FASE 8.2: DESIGN SYSTEM GOVERNANCE - DATACLASS TOKENS - INICIO =====

DESIGN_SYSTEM_VERSION = "1.0.0"
"""
Version del Design System.
Major: breaking changes (renombrar/quitar tokens)
Minor: nuevos componentes/tokens
Patch: fixes de contraste/spacing
"""


@dataclass(frozen=True)
class ColorPalette:
    """Paleta oficial de colores - unica fuente de verdad para valores hex."""
    BG_PRIMARY: str = "#0a0e1a"
    BG_SECONDARY: str = "#1e293b"
    BG_TERTIARY: str = "#334155"
    BG_ELEVATED: str = "#0f172a"
    ACCENT_PRIMARY: str = "#3b82f6"
    ACCENT_HOVER: str = "#2563eb"
    ACCENT_LIGHT: str = "#60a5fa"
    SUCCESS: str = "#10b981"
    SUCCESS_HOVER: str = "#059669"
    WARNING: str = "#f59e0b"
    WARNING_HOVER: str = "#d97706"
    DANGER: str = "#ef4444"
    DANGER_HOVER: str = "#dc2626"
    INFO: str = "#06b6d4"
    PREMIUM: str = "#a855f7"
    TEXT_PRIMARY: str = "#f1f5f9"
    TEXT_SECONDARY: str = "#cbd5e1"
    TEXT_MUTED: str = "#94a3b8"
    TEXT_INVERSE: str = "#ffffff"
    BORDER_LIGHT: str = "#334155"
    BORDER_MEDIUM: str = "#475569"
    BORDER_FOCUS: str = "#3b82f6"


@dataclass(frozen=True)
class Spacing:
    """Sistema de espaciado basado en 4px (multiplico de 4)."""
    XXS: int = 2
    XS: int = 4
    SM: int = 8
    MD: int = 16
    LG: int = 24
    XL: int = 32
    XXL: int = 48


@dataclass(frozen=True)
class BorderRadius:
    """Radios consistentes en toda la app."""
    SM: int = 4
    MD: int = 8
    LG: int = 12
    XL: int = 16
    FULL: int = 999


@dataclass(frozen=True)
class Typography:
    """Jerarquia tipografica oficial."""
    FAMILY: str = "Segoe UI"
    FAMILY_MONO: str = "Consolas"
    SIZE_XS: int = 9
    SIZE_SM: int = 10
    SIZE_MD: int = 12
    SIZE_LG: int = 14
    SIZE_XL: int = 18
    SIZE_2XL: int = 22
    SIZE_3XL: int = 28
    SIZE_4XL: int = 36


# Instancias singleton de las dataclasses
COLORS = ColorPalette()
SPACE = Spacing()
RADIUS = BorderRadius()
FONT = Typography()


def get_design_system_info() -> Dict[str, Any]:
    """Retorna informacion del Design System para auditoria."""
    return {
        "version": DESIGN_SYSTEM_VERSION,
        "tokens": {
            "colors": len(COLORS.__dataclass_fields__),
            "spacing": len(SPACE.__dataclass_fields__),
            "radius": len(RADIUS.__dataclass_fields__),
            "typography": len(FONT.__dataclass_fields__),
        },
    }


def apply_design_system(style: ttk.Style, theme: str = "darkly") -> None:
    """
    Aplica TODOS los tokens al ttk.Style global.
    Llamar UNA SOLA VEZ desde TranscriptionProcessorApp.configure_styles().

    Args:
        style: Instancia de ttk.Style de la aplicacion
        theme: Nombre del tema ttkbootstrap ("darkly", "litera", etc.)
    """
    is_dark = theme in ("darkly", "cyborg", "dark", "teal_dark")
    bg = COLORS.BG_PRIMARY if is_dark else "#f8fafc"
    bg_secondary = COLORS.BG_SECONDARY if is_dark else "#ffffff"
    bg_tertiary = COLORS.BG_TERTIARY if is_dark else "#e2e8f0"
    fg = COLORS.TEXT_PRIMARY if is_dark else "#0f172a"
    fg_secondary = COLORS.TEXT_SECONDARY if is_dark else "#475569"
    fg_muted = COLORS.TEXT_MUTED if is_dark else "#64748b"
    accent = COLORS.ACCENT_PRIMARY

    style.configure(".", background=bg, foreground=fg)
    style.configure("TFrame", background=bg)
    style.configure("Card.TFrame", background=bg_secondary, relief="solid", borderwidth=1)
    style.configure("Elevated.TFrame", background=COLORS.BG_ELEVATED, relief="solid", borderwidth=1)
    style.configure("TLabel", font=(FONT.FAMILY, FONT.SIZE_MD), background=bg)
    style.configure("H1.TLabel", font=(FONT.FAMILY, FONT.SIZE_2XL, "bold"), background=bg)
    style.configure("H2.TLabel", font=(FONT.FAMILY, FONT.SIZE_XL, "bold"), background=bg)
    style.configure("Muted.TLabel", foreground=fg_muted, font=(FONT.FAMILY, FONT.SIZE_SM), background=bg)
    style.configure("TLabelframe", background=bg_secondary, borderwidth=1, relief="solid")
    style.configure("TLabelframe.Label", font=(FONT.FAMILY, FONT.SIZE_LG, "bold"),
                    foreground=accent, background=bg_secondary)
    style.configure("Treeview", background=bg_secondary, fieldbackground=bg_secondary,
                    foreground=fg, rowheight=35, font=(FONT.FAMILY, FONT.SIZE_SM))
    style.configure("Treeview.Heading", font=(FONT.FAMILY, FONT.SIZE_SM, "bold"),
                    background=bg_tertiary, foreground=fg)
    style.map("Treeview", background=[("selected", accent)],
              foreground=[("selected", COLORS.TEXT_INVERSE)])

# ===== FASE 8.2: DESIGN SYSTEM GOVERNANCE - DATACLASS TOKENS - FIN =====