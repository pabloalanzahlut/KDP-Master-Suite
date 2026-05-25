"""
KDP Master Suite - Empty State View (FASE 8.4)
Componente de estados vacios modernos con iconos, mensajes y CTAs.
Reemplaza messagebox bloqueantes con inline UI states.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, Callable, Dict, Any

try:
    from app.core.design_system import design_tokens
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


class EmptyStateView:
    """
    Vista de estado vacio moderna.
    Muestra icono + titulo + descripcion + boton de accion opcional.
    """

    # Configuraciones predefinidas por tipo de estado vacio
    PRESETS: Dict[str, Dict[str, Any]] = {
        "no_results": {
            "icon": "\U0001f50d",
            "title": "Sin resultados",
            "message": "No se encontraron elementos que coincidan con tu busqueda.",
            "action_text": "Limpiar filtros",
            "color": "info"
        },
        "no_data": {
            "icon": "\U0001f4ed",
            "title": "Sin datos",
            "message": "Aun no hay datos disponibles. Comienza agregando contenido.",
            "action_text": "Agregar contenido",
            "color": "secondary"
        },
        "no_connection": {
            "icon": "\U0001f50c",
            "title": "Sin conexion",
            "message": "No se puede conectar al servidor. Verifica tu conexion a internet.",
            "action_text": "Reintentar",
            "color": "warning"
        },
        "error": {
            "icon": "\u26a0\ufe0f",
            "title": "Error",
            "message": "Ocurrio un error al cargar los datos.",
            "action_text": "Reintentar",
            "color": "danger"
        },
        "loading": {
            "icon": "\u23f3",
            "title": "Cargando...",
            "message": "Por favor espera mientras se cargan los datos.",
            "action_text": None,
            "color": "primary"
        },
        "no_selection": {
            "icon": "\U0001f446",
            "title": "Selecciona un elemento",
            "message": "Selecciona un elemento de la lista para ver sus detalles.",
            "action_text": None,
            "color": "info"
        },
        "success": {
            "icon": "\u2705",
            "title": "Completado",
            "message": "Operacion completada exitosamente.",
            "action_text": "Cerrar",
            "color": "success"
        },
        "maintenance": {
            "icon": "\U0001f527",
            "title": "En mantenimiento",
            "message": "Esta seccion esta en mantenimiento. Vuelve mas tarde.",
            "action_text": "Recargar",
            "color": "warning"
        }
    }

    def __init__(self, parent: tk.Widget):
        self.parent = parent
        self._frame: Optional[ttk.Frame] = None
        self._icon_label: Optional[ttk.Label] = None
        self._title_label: Optional[ttk.Label] = None
        self._message_label: Optional[ttk.Label] = None
        self._action_btn: Optional[ttk.Button] = None

    def show(self, icon: str = "\U0001f50d", title: str = "Sin resultados",
             message: str = "No se encontraron elementos.",
             action_text: Optional[str] = None,
             action_callback: Optional[Callable] = None,
             preset: Optional[str] = None,
             extra_widgets: Optional[Callable[[ttk.Frame], None]] = None) -> ttk.Frame:
        """Muestra el estado vacio con los parametros dados."""
        # Si hay preset, cargar configuracion
        if preset and preset in self.PRESETS:
            config = self.PRESETS[preset]
            icon = config.get("icon", icon)
            title = config.get("title", title)
            message = config.get("message", message)
            action_text = config.get("action_text", action_text)

        # Limpiar estado anterior
        self.destroy()

        # Crear frame centrado
        self._frame = ttk.Frame(self.parent)

        # Configurar colores y fuentes
        if DESIGN_SYSTEM_AVAILABLE:
            icon_font = design_tokens.get_font("xxl", "bold")
            title_font = design_tokens.get_font("l", "bold")
            msg_font = design_tokens.get_font("m", "normal")
            btn_padding = design_tokens.get_spacing("l")
        else:
            icon_font = ("Segoe UI", 32, "bold")
            title_font = ("Segoe UI", 14, "bold")
            msg_font = ("Segoe UI", 11, "normal")
            btn_padding = 16

        # Espaciador superior
        ttk.Label(self._frame, text="").pack(pady=(40, 0))

        # Icono grande
        self._icon_label = ttk.Label(
            self._frame,
            text=icon,
            font=icon_font
        )
        self._icon_label.pack(pady=(0, 8))

        # Titulo
        self._title_label = ttk.Label(
            self._frame,
            text=title,
            font=title_font
        )
        self._title_label.pack(pady=(0, 4))

        # Mensaje descriptivo
        self._message_label = ttk.Label(
            self._frame,
            text=message,
            font=msg_font,
            wraplength=400
        )
        self._message_label.pack(pady=(0, 16))

        # Widgets adicionales
        if extra_widgets:
            try:
                extra_widgets(self._frame)
            except Exception as e:
                print(f"[EMPTY_STATE] Error en extra_widgets: {e}")

        # Boton de accion (opcional)
        if action_text:
            self._action_btn = ttk.Button(
                self._frame,
                text=action_text,
                command=action_callback if action_callback else self.destroy,
                padding=(btn_padding, 4)
            )
            self._action_btn.pack(pady=(0, 40))

        # Espaciador inferior
        ttk.Label(self._frame, text="").pack(pady=(0, 40))

        # Centrar el frame en el padre
        self._frame.place(relx=0.5, rely=0.4, anchor=tk.CENTER)

        return self._frame

    def show_preset(self, preset_name: str,
                    action_callback: Optional[Callable] = None,
                    extra_widgets: Optional[Callable[[ttk.Frame], None]] = None) -> ttk.Frame:
        """Muestra un estado vacio predefinido."""
        config = self.PRESETS.get(preset_name, self.PRESETS["no_data"])
        return self.show(
            icon=config["icon"],
            title=config["title"],
            message=config["message"],
            action_text=config.get("action_text"),
            action_callback=action_callback,
            extra_widgets=extra_widgets
        )

    def show_no_results(self, message: Optional[str] = None,
                        action_callback: Optional[Callable] = None) -> ttk.Frame:
        return self.show_preset("no_results", action_callback)

    def show_no_data(self, message: Optional[str] = None,
                     action_callback: Optional[Callable] = None) -> ttk.Frame:
        return self.show_preset("no_data", action_callback)

    def show_error(self, message: Optional[str] = None,
                   action_callback: Optional[Callable] = None) -> ttk.Frame:
        return self.show_preset("error", action_callback)

    def show_loading(self, message: Optional[str] = None) -> ttk.Frame:
        return self.show_preset("loading")

    def show_success(self, message: Optional[str] = None,
                     action_callback: Optional[Callable] = None) -> ttk.Frame:
        return self.show_preset("success", action_callback)

    def update_message(self, message: str) -> None:
        """Actualiza el mensaje mostrado."""
        if self._message_label:
            self._message_label.configure(text=message)

    def update_icon(self, icon: str) -> None:
        """Actualiza el icono mostrado."""
        if self._icon_label:
            self._icon_label.configure(text=icon)

    def destroy(self) -> None:
        """Destruye el estado vacio actual."""
        if self._frame:
            try:
                self._frame.destroy()
            except Exception:
                pass
            self._frame = None
        self._icon_label = None
        self._title_label = None
        self._message_label = None
        self._action_btn = None

    @property
    def is_visible(self) -> bool:
        return self._frame is not None and self._frame.winfo_exists()
