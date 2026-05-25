"""
KDP Master Suite Stat Card Component - UI/UX Phase 4
Standardized metric card implementation for Elite Corporate interface
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Any
from app.core.design_system import design_tokens, get_font, get_color, get_spacing


def create_stat_card(parent: Any, title: str, value_var: tk.Variable, 
                    icon: str, color_key: str, 
                    secondary_text: str = "Métrica en tiempo real") -> ttk.LabelFrame:
    """
    Crear una tarjeta de métrica estándar siguiendo los principios de UI/UX Phase 4.
    
    Args:
        parent: Widget padre donde se colocará la tarjeta
        title: Título de la métrica (ej: "Total Canales")
        value_var: Variable de Tkinter que contiene el valor a mostrar
        icon: Emoji o icono para mostrar junto al título
        color_key: Clave del color en el sistema de design tokens
        secondary_text: Texto secundario descriptivo (por defecto: "Métrica en tiempo real")
        
    Returns:
        ttk.LabelFrame: La tarjeta de métrica creada
    """
    # Obtener colores y fuentes del sistema de diseño
    color = get_color(color_key)
    title_font = get_font("m", "normal")
    value_font = get_font("xxl", "bold")
    secondary_font = get_font("xs", "normal")
    
    # Crear el contenedor principal usando ttk.LabelFrame con estilo Phase 4
    card = ttk.LabelFrame(
        parent, 
        text=f" {icon} {title} ",
        bootstyle="light",
        padding=(get_spacing("l"), get_spacing("l"))  # Padding interno: 16px
    )
    card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, 
              padx=get_spacing("s"), pady=get_spacing("s"))  # Padding externo: 8px
    
    # Valor central con jerarquía tipográfica Elite
    val_label = ttk.Label(
        card, 
        textvariable=value_var, 
        font=value_font,
        foreground=color
    )
    val_label.pack(pady=(get_spacing("s"), get_spacing("xs")))  # (8px, 4px)
    
    # Texto secundario descriptivo
    ttk.Label(
        card, 
        text=secondary_text,
        font=secondary_font,
        foreground=get_color("muted")
    ).pack(pady=(0, get_spacing("s")))  # (0px, 8px)
    
    return card


# Función de conveniencia para crear tarjetas con valores predeterminados
def create_default_stat_card(parent: Any, title: str, value_var: tk.Variable, 
                           icon: str, metric_type: str) -> ttk.LabelFrame:
    """
    Crear una tarjeta de métrica con tipo predefinido.
    
    Args:
        parent: Widget padre
        title: Título de la métrica
        value_var: Variable de Tkinter con el valor
        icon: Emoji/icono
        metric_type: Tipo de métrica para determinar color y texto secundario
                    (canales, activos, pendientes, errores, verificacion, etc.)
                    
    Returns:
        ttk.LabelFrame: La tarjeta de métrica creada
    """
    # Mapeo de tipos de métrica a colores y textos secundarios
    metric_configs = {
        "canales": ("#3b82f6", "Total de canales monitorizados"),
        "activos": ("#10b981", "Canales actualmente activos"),
        "pendientes": ("#f59e0b", "Videos pendientes de procesamiento"),
        "errores": ("#ef4444", "Errores encontrados en metadata"),
        "verificacion": ("#06b6d4", "Última verificación completada"),
        "descargas": ("#8b5cf6", "Descargas completadas hoy"),
        "procesados": ("#14b8a6", "Videos procesados exitosamente"),
        "kb": ("#6366f1", "Entradas en base de conocimiento")
    }
    
    color_key, secondary_text = metric_configs.get(
        metric_type, 
        (get_color("muted"), "Métrica en tiempo real")
    )
    
    return create_stat_card(parent, title, value_var, icon, color_key, secondary_text)