"""
KDP Master Suite Design System - UI/UX Phase 4
Centralized design tokens and UI standards for Elite Corporate interface
"""

from typing import Dict, Any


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
        "surface": "#f1f5f9"       # Gris superficie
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