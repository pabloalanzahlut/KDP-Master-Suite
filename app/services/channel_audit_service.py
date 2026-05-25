"""
ChannelAuditService — Servicio de auditoría de canales extraído de gui_app.py
FASE 2: Refactorización God Class
"""
import tkinter as tk
import tkinter.messagebox as messagebox
import urllib.request
import urllib.error
from typing import Optional
from app.ui.components.toast_notification import ToastNotification


class ChannelAuditService:
    """Servicio para manejar la auditoría y logging de actividades de canales."""

    def __init__(self, app):
        self.app = app

    def log_channel_activity(self, channel_id: str, description: str, event_type: str, session_id: Optional[str] = None):
        """
        [Módulo 41] Registra una actividad específica para un canal en la base de datos.
        channel_id puede ser un ID de YouTube o "GLOBAL" para actividades generales.
        """
        if not self.app.db_manager:
            self.app.log(f"[ACTIVITY_LOG] DB no disponible: {description}", "warning")
            return

        try:
            self.app.db_manager.log_channel_activity(
                channel_id=channel_id,
                event_type=event_type,
                description=description,
                session_id=session_id or self._generate_session_id()
            )
        except Exception as e:
            # Módulo 41: Log de Actividad por Canal
            self.app.log(f"[ACTIVITY_LOG_ERROR] Fallo al loguear actividad para {channel_id}: {e}", "error")

    def show_channel_activity_log(self):
        """[Módulo 41] Muestra un log detallado de actividad por canal."""
        if not self.app.db_manager:
            ToastNotification.show(self.app.root, "Base de datos no disponible.", "error")
            return

        win = tk.Toplevel(self.app.root)
        win.title("Log de Actividad por Canal")
        win.geometry("800x500")

        tree = tk.ttk.Treeview(win, columns=("timestamp", "channel_id", "event_type", "description", "session_id"), show="headings")
        tree.heading("timestamp", text="Timestamp")
        tree.heading("channel_id", text="Channel ID")
        tree.heading("event_type", text="Tipo Evento")
        tree.heading("description", text="Descripción")
        tree.heading("session_id", text="Sesión ID")

        tree.column("timestamp", width=150)
        tree.column("channel_id", width=120)
        tree.column("event_type", width=100)
        tree.column("description", width=300)
        tree.column("session_id", width=100)

        tree.pack(fill=tk.BOTH, expand=True)

        for entry in self.app.db_manager.get_channel_activity_log():
            tree.insert("", tk.END, values=(
                entry.get('timestamp', ''),
                entry.get('channel_id', ''),
                entry.get('event_type', ''),
                entry.get('description', ''),
                entry.get('session_id', '')[:8] + "..." if entry.get('session_id') else ''
            ))

        tk.ttk.Button(win, text="Cerrar", command=win.destroy, bootstyle="secondary").pack(pady=10)

    def show_skipped_videos_report(self):
        """[Módulo 42] Muestra un reporte de videos omitidos y la razón."""
        if not self.app.db_manager:
            ToastNotification.show(self.app.root, "Base de datos no disponible.", "error")
            return

        win = tk.Toplevel(self.app.root)
        win.title("Reporte de Videos Omitidos")
        win.geometry("900x600")

        tree = tk.ttk.Treeview(win, columns=("timestamp", "video_id", "channel_name", "title", "reason", "session_id"), show="headings")
        tree.heading("timestamp", text="Timestamp")
        tree.heading("video_id", text="Video ID")
        tree.heading("channel_name", text="Canal")
        tree.heading("title", text="Título")
        tree.heading("reason", text="Razón")
        tree.heading("session_id", text="Sesión ID")

        tree.column("timestamp", width=150)
        tree.column("video_id", width=100)
        tree.column("channel_name", width=150)
        tree.column("title", width=250)
        tree.column("reason", width=150)
        tree.column("session_id", width=80)

        tree.pack(fill=tk.BOTH, expand=True)

        for entry in self.app.db_manager.get_skipped_videos_log():
            tree.insert("", tk.END, values=(
                entry.get('timestamp', ''),
                entry.get('video_id', ''),
                entry.get('channel_name', ''),
                entry.get('title', ''),
                entry.get('reason', ''),
                entry.get('session_id', '')[:8] + "..." if entry.get('session_id') else ''
            ))

        tk.ttk.Button(win, text="Cerrar", command=win.destroy).pack(pady=10)

    def show_scan_history(self):
        """[Módulo 43] Muestra el historial de escaneos del monitor."""
        if not self.app.db_manager:
            ToastNotification.show(self.app.root, "Base de datos no disponible.", "error")
            return

        win = tk.Toplevel(self.app.root)
        win.title("Historial de Escaneos del Monitor")
        win.geometry("900x600")

        tree = tk.ttk.Treeview(win, columns=("timestamp", "channel_id", "channel_name", "new_videos", "skipped_videos", "errors_count", "duration_s", "session_id"), show="headings")
        tree.heading("timestamp", text="Timestamp")
        tree.heading("channel_id", text="Channel ID")
        tree.heading("channel_name", text="Canal")
        tree.heading("new_videos", text="Nuevos")
        tree.heading("skipped_videos", text="Omitidos")
        tree.heading("errors_count", text="Errores")
        tree.heading("duration_s", text="Duración (s)")
        tree.heading("session_id", text="Sesión ID")

        tree.column("timestamp", width=150)
        tree.column("channel_id", width=100)
        tree.column("channel_name", width=150)
        tree.column("new_videos", width=70, anchor="center")
        tree.column("skipped_videos", width=70, anchor="center")
        tree.column("errors_count", width=70, anchor="center")
        tree.column("duration_s", width=80, anchor="center")
        tree.column("session_id", width=80)

        tree.pack(fill=tk.BOTH, expand=True)

        for entry in self.app.db_manager.get_scan_history():
            tree.insert("", tk.END, values=(
                entry.get('timestamp', ''),
                entry.get('channel_id', ''),
                entry.get('channel_name', ''),
                entry.get('new_videos', 0),
                entry.get('skipped_videos', 0),
                entry.get('errors_count', 0),
                f"{entry.get('duration_seconds', 0):.1f}",
                entry.get('session_id', '')[:8] + "..." if entry.get('session_id') else ''
            ))

        tk.ttk.Button(win, text="Cerrar", command=win.destroy).pack(pady=10)

    def _generate_session_id(self):
        """[Módulo 46] Genera un ID único para la sesión actual de una operación."""
        if not hasattr(self.app, 'current_session_id') or not self.app.current_session_id:
            self.app.current_session_id = self._generate_uuid()
        return self.app.current_session_id

    def _generate_uuid(self):
        """Genera un UUID único."""
        import uuid
        return str(uuid.uuid4())

    def _check_channel_name_change(self, current_channel_data: dict, session_id: str):
        """
        [Módulo 48] Detecta si el nombre de un canal ha cambiado.
        Se llama después de obtener metadata actualizada del canal.
        """
        if not self.app.db_manager:
            return

        db_channel = self.app.db_manager.get_channel_by_id(current_channel_data['id'])
        if db_channel and db_channel.get('channel_name') != current_channel_data.get('channel_name'):
            old_name = db_channel.get('channel_name')
            new_name = current_channel_data.get('channel_name')
            self.app.log(f"[ALERTA] El canal '{old_name}' (ID: {current_channel_data['channel_id']}) ha cambiado su nombre a '{new_name}'.", "warning")
            self.log_channel_activity(current_channel_data['channel_id'], f"Nombre de canal cambiado de '{old_name}' a '{new_name}'.", "CHANNEL_NAME_CHANGE", session_id=session_id)
            # Opcional: Actualizar automáticamente en DB o pedir confirmación al usuario
            # self.db_manager.update_channel(current_channel_data['id'], name=new_name)

    def _detect_fake_channel(self, channel_data: dict, session_id: str):
        """
        [Módulo 49] Heurísticas básicas para detectar canales falsos/clones.
        Esto es una implementación SIN IA. Una versión con IA sería más robusta.
        """
        if not self.app.db_manager:
            return False

        channel_id = channel_data.get('channel_id')
        channel_name = channel_data.get('channel_name', '').lower()
        subscriber_count = channel_data.get('subscriber_count', 0)

        # Heurística 1: Nombre muy similar a un canal popular pero con pocos suscriptores
        # Esto requeriría una lista de canales populares o una base de datos de "canales conocidos"
        # Por ahora, una detección simple de nombres sospechosos.
        suspicious_keywords = ["official", "live", "backup", "clone"]
        if any(kw in channel_name for kw in suspicious_keywords) and subscriber_count < 1000:
            # Módulo 41: Log de Actividad por Canal
            self.app.log(f"[ALERTA] Posible canal falso/clon detectado: '{channel_name}' (ID: {channel_id}). Pocos suscriptores con nombre sospechoso.", "warning")
            self.log_channel_activity(channel_id, f"Posible canal falso/clon detectado: '{channel_name}'.", "FAKE_CHANNEL_DETECTED", session_id=session_id)
            return True

        # Heurística 2: Canal con ID diferente pero URL/nombre muy similar a uno ya monitoreado
        # Esto se puede hacer al añadir un canal, comparando con los existentes.

        return False

    def _validate_ssl_channel(self, url: str, session_id: str):
        """
        [Módulo 50] Verifica la validez del certificado SSL de la URL del canal.
        yt_dlp y urllib.request ya manejan esto por defecto, pero podemos añadir un log explícito.
        """
        try:
            # urllib.request.urlopen por defecto verifica SSL. Si falla, lanza URLError.
            # No necesitamos descargar el contenido, solo intentar la conexión.
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                # Si llegamos aquí, la conexión SSL fue exitosa
                # Módulo 41: Log de Actividad por Canal
                self.log_channel_activity("GLOBAL", f"Validación SSL exitosa para {url}.", "SSL_VALIDATION_SUCCESS", session_id=session_id)
                return True
        except urllib.error.URLError as e:
            self.app.log(f"[ALERTA] Fallo en validación SSL para {url}: {e}", "error")
            # Módulo 41: Log de Actividad por Canal
            self.log_channel_activity("GLOBAL", f"Fallo en validación SSL para {url}: {e}", "SSL_VALIDATION_FAILURE", session_id=session_id)
            return False
        except Exception as e:
            self.app.log(f"[ALERTA] Error inesperado en validación SSL para {url}: {e}", "error")
            self.log_channel_activity("GLOBAL", f"Error inesperado en validación SSL para {url}: {e}", "SSL_VALIDATION_ERROR", session_id=session_id)
            return False