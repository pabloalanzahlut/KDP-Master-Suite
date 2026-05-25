"""
KDP_MASTER - Global Status Bar Component
==========================================
Componente de UI para mostrar el progreso global del sistema.
Ubicado tipicamente en la parte inferior de la ventana principal.

Integrado con GlobalProgressManager para actualizaciones automaticas.

Autor: KDP Master System
Version: 1.0.0
"""

import tkinter as tk
from tkinter import ttk
try:
    from app.core.design_system import design_tokens, get_font, get_color, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


class GlobalStatusBar(ttk.Frame):
    """
    Componente de UI para mostrar el progreso global del sistema.
    Ubicado tipicamente en la parte inferior de la ventana principal.
    """
    
    def __init__(self, parent):
        """
        Inicializa la barra de estado global.
        
        Args:
            parent: Widget padre
        """
        super().__init__(parent)
        self._progress_manager = None
        self._create_widgets()

    def _create_widgets(self):
        """Crea los widgets de la barra de estado."""
        self.status_label = ttk.Label(self, text="Sistema Listo", font=get_font("s"))
        self.status_label.pack(side=tk.LEFT, padx=get_spacing("m"))

        self.progress = ttk.Progressbar(self, orient=tk.HORIZONTAL, length=200, mode='determinate')
        self.progress.pack(side=tk.RIGHT, padx=get_spacing("m"), pady=get_spacing("xs"))
        
        self.percentage_label = ttk.Label(self, text="0%", font=get_font("m", "bold"))
        self.percentage_label.pack(side=tk.RIGHT, padx=get_spacing("s"))

    def set_progress_manager(self, manager):
        """
        Vincula el GlobalProgressManager para actualizaciones automaticas.
        
        Args:
            manager: Instancia de GlobalProgressManager
        """
        self._progress_manager = manager
        manager.subscribe(self._on_progress_update)

    def _on_progress_update(self, percent: float, message: str):
        """
        Callback para actualizaciones de progreso.
        
        Args:
            percent: Porcentaje de progreso (0-100)
            message: Mensaje de estado
        """
        self.progress['value'] = percent
        self.percentage_label.config(text=f"{int(percent)}%")
        
        if message:
            self.status_label.config(text=message)

    def update_progress(self, current: float, total: float, message: str = None):
        """
        Actualiza la barra de progreso global.
        
        Args:
            current: Valor actual
            total: Valor total
            message: Mensaje opcional
        """
        if total <= 0:
            return
        
        percent = (current / total) * 100
        self.progress['value'] = percent
        self.percentage_label.config(text=f"{int(percent)}%")
        
        if message:
            self.status_label.config(text=message)

    def set_percent(self, percent: float, message: str = None):
        """
        Establece el porcentaje directamente.
        
        Args:
            percent: Porcentaje (0-100)
            message: Mensaje opcional
        """
        self.progress['value'] = max(0, min(100, percent))
        self.percentage_label.config(text=f"{int(percent)}%")
        
        if message:
            self.status_label.config(text=message)

    def set_error(self, message: str):
        """
        Muestra un estado de error visual en la barra global.
        
        Args:
            message: Mensaje de error
        """
        self.status_label.config(text=f"Error: {message}", foreground=get_color("error"))

    def set_success(self, message: str):
        """
        Muestra un estado de exito visual.
        
        Args:
            message: Mensaje de exito
        """
        self.status_label.config(text=message, foreground=get_color("success"))

    def reset(self):
        """Reinicia la barra a su estado inicial."""
        self.progress['value'] = 0
        self.percentage_label.config(text="0%")
        self.status_label.config(text="Listo", foreground="black")

    def set_message(self, message: str):
        """
        Establece solo el mensaje sin cambiar el progreso.
        
        Args:
            message: Mensaje a mostrar
        """
        self.status_label.config(text=message)
