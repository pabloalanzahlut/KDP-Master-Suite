"""
GUI Tab for Remote Dashboard
=============================
Pestaña para controlar el Dashboard Web Remoto
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys
import time
from pathlib import Path

from app.ui.components.notifications import ToastNotification
from app.core.app_state import AppState


def setup_dashboard_tab(self):
    """Configura la pestaña de Dashboard Web."""
    frame = ttk.Frame(self.tab_dashboard, padding=20)
    frame.pack(fill=tk.BOTH, expand=True)
    
    ttk.Label(frame, text="📊 Dashboard Web Remoto", font=("Segoe UI", 18, "bold")).pack(pady=(0, 10))
    ttk.Label(frame, text="Monitorea el sistema desde cualquier dispositivo en localhost.", font=("Segoe UI", 11), foreground="gray").pack(pady=(0, 30))
    
    # ========== PANEL EMBEBIDO (INFO) ==========
    embedded_frame = ttk.LabelFrame(frame, text=" 🌐 Modo Embebido ", padding=15)
    embedded_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
    
    # Instrucciones de acceso embebido
    ttk.Label(embedded_frame, text="Para acceder desde otros dispositivos en tu red:", 
              font=("Segoe UI", 10)).pack(anchor=tk.W, pady=(0, 5))
    ttk.Label(embedded_frame, text="1. Asegúrate de que el servidor esté activo", 
              font=("Segoe UI", 9), foreground="#64748b").pack(anchor=tk.W, padx=20)
    ttk.Label(embedded_frame, text="2. Reemplaza 'localhost' por tu IP local (ej: 192.168.1.x:8000)", 
              font=("Segoe UI", 9), foreground="#64748b").pack(anchor=tk.W, padx=20)
    
    # Preview de métricas (simulado embebido)
    preview_frame = ttk.Frame(embedded_frame)
    preview_frame.pack(fill=tk.X, pady=(15, 0))
    
    self.emb_active_channels = ttk.Label(preview_frame, text="Canales: --", font=("Segoe UI", 11, "bold"), foreground="#3b82f6")
    self.emb_active_channels.pack(side=tk.LEFT, padx=15)
    self.emb_total_videos = ttk.Label(preview_frame, text="Videos: --", font=("Segoe UI", 11, "bold"), foreground="#10b981")
    self.emb_total_videos.pack(side=tk.LEFT, padx=15)
    self.emb_status = ttk.Label(preview_frame, text="Estado: --", font=("Segoe UI", 11, "bold"), foreground="#64748b")
    self.emb_status.pack(side=tk.LEFT, padx=15)
    
    # Botón refrescar preview
    ttk.Button(embedded_frame, text="🔄 Refrescar Preview", 
               command=self.refresh_embedded_preview).pack(pady=(10, 0))
    
    # ========== SECCIÓN ELITE CORPORATE ==========
    elite_frame = ttk.LabelFrame(frame, text=" 🏢 Filtros Elite Corporate ", padding=15)
    elite_frame.pack(fill=tk.X, pady=(0, 15))

    # Fila 1: métricas principales
    metrics_row = ttk.Frame(elite_frame)
    metrics_row.pack(fill=tk.X, pady=(0, 10))

    elite_stats_inner = ttk.Frame(metrics_row)
    elite_stats_inner.pack(side=tk.LEFT, padx=5)

    self.elite_accepted_lbl = ttk.Label(
        elite_stats_inner, text="✅ Aceptados: --",
        font=("Segoe UI", 10, "bold"), foreground="#10b981"
    )
    self.elite_accepted_lbl.pack(anchor=tk.W, pady=1)

    self.elite_rejected_lbl = ttk.Label(
        elite_stats_inner, text="❌ Rechazados: --",
        font=("Segoe UI", 10, "bold"), foreground="#ef4444"
    )
    self.elite_rejected_lbl.pack(anchor=tk.W, pady=1)

    self.elite_rate_lbl = ttk.Label(
        elite_stats_inner, text="📊 Tasa Aceptación: --",
        font=("Segoe UI", 10, "bold"), foreground="#3b82f6"
    )
    self.elite_rate_lbl.pack(anchor=tk.W, pady=1)

    elite_alert_inner = ttk.Frame(metrics_row)
    elite_alert_inner.pack(side=tk.RIGHT, padx=5)

    self.elite_alert_lbl = ttk.Label(
        elite_alert_inner, text="⚠️ Alertas: --",
        font=("Segoe UI", 10, "bold"), foreground="#f59e0b"
    )
    self.elite_alert_lbl.pack(anchor=tk.W, pady=1)

    self.elite_cooldown_lbl = ttk.Label(
        elite_alert_inner, text="⏳ Cooldown: --",
        font=("Segoe UI", 10, "bold"), foreground="#64748b"
    )
    self.elite_cooldown_lbl.pack(anchor=tk.W, pady=1)

    self.elite_top_kw_lbl = ttk.Label(
        elite_alert_inner, text="🏆 Top KW: --",
        font=("Segoe UI", 10, "bold"), foreground="#8b5cf6"
    )
    self.elite_top_kw_lbl.pack(anchor=tk.W, pady=1)

    # Fila 2: botones de acción
    btn_row = ttk.Frame(elite_frame)
    btn_row.pack(fill=tk.X, pady=(5, 0))

    ttk.Button(btn_row, text="📊 Dashboard Métricas",
               command=lambda: self._show_elite_metrics_popup()).pack(side=tk.LEFT, padx=(0, 5))
    ttk.Button(btn_row, text="📜 Historial Decisiones",
               command=lambda: self._show_elite_history_popup()).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_row, text="📤 Exportar Config",
               command=lambda: self._export_elite_config()).pack(side=tk.LEFT, padx=5)

    # Info frame del servidor
    info_frame = ttk.LabelFrame(frame, text=" 🔌 Estado del Servidor ", padding=20)
    info_frame.pack(fill=tk.X, pady=(0, 15))
    
    self.dashboard_link = ttk.Label(info_frame, text="http://localhost:8000", font=("Consolas", 14, "bold"), foreground="#3b82f6", cursor="hand2")
    self.dashboard_link.pack(pady=10)
    self.dashboard_link.bind("<Button-1>", lambda e: open_url("http://localhost:8000"))
    
    self.dashboard_status_lbl = ttk.Label(info_frame, text="⚫ Servidor Detenido", font=("Segoe UI", 10))
    self.dashboard_status_lbl.pack(pady=5)
    
    self.dashboard_port_lbl = ttk.Label(info_frame, text="", font=("Segoe UI", 9), foreground="#94a3b8")
    self.dashboard_port_lbl.pack()
    
    btn_frame = ttk.Frame(frame)
    btn_frame.pack(pady=20)
    
    self.dashboard_btn = ttk.Button(btn_frame, text="▶️ Iniciar Servidor Web", command=lambda: toggle_server(self), style="Success.TButton", width=25)
    self.dashboard_btn.pack(pady=5)
    
    # Toggle para abrir automáticamente en navegador
    self.auto_open_var = tk.BooleanVar(value=True)
    ttk.Checkbutton(frame, text="Abrir automáticamente en navegador al iniciar", 
                   variable=self.auto_open_var).pack(pady=5)
    
    if is_port_in_use(8000):
        self.dashboard_process = None
        self.dashboard_btn.config(text="⏹️ Detener Servidor Web", style="Danger.TButton")
        self.dashboard_status_lbl.config(text="🟢 Puerto 8000 en uso (posiblemente activo)", foreground="#10b981")
    
    # Refrescar preview inicial
    self.refresh_embedded_preview()
    self.refresh_elite_metrics()
    
    # Programar actualización periódica
    self.root.after(10000, self._schedule_preview_refresh)


def is_port_in_use(port):
    import socket
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0


def toggle_server(self):
    if not hasattr(self, 'dashboard_process') or self.dashboard_process is None:
        if is_port_in_use(8000):
            self.dashboard_process = None
            self.dashboard_btn.config(text="⏹️ Detener Servidor Web", style="Danger.TButton")
            self.dashboard_status_lbl.config(text="🟢 Servidor Detectado en puerto 8000", foreground="#10b981")
            ToastNotification.show(self.root, "Dashboard ya está corriendo en puerto 8000", "info")
            return
        
        try:
            server_script = os.path.join(self.base_dir, "dashboard_server.py")
            self.dashboard_process = subprocess.Popen(
                [sys.executable, server_script],
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                cwd=self.base_dir
            )
            time.sleep(1)
            
            if self.dashboard_process.poll() is not None:
                ToastNotification.show(self.root, "Error al iniciar el servidor. Revisa la consola.", "error")
                self.dashboard_process = None
                return
            
            self.dashboard_btn.config(text="⏹️ Detener Servidor Web", style="Danger.TButton")
            self.dashboard_status_lbl.config(text="🟢 Servidor Ejecutándose", foreground="#10b981")
            self.dashboard_port_lbl.config(text="Puerto 8000 · Auto-refresh cada 30s")
            ToastNotification.show(self.root, "Dashboard Web Iniciado en http://localhost:8000", "success")
            
            # Abrir automáticamente en navegador si está habilitado
            if hasattr(self, 'auto_open_var') and self.auto_open_var.get():
                self.root.after(1500, lambda: open_url("http://localhost:8000"))
            
            # Actualizar preview embebido
            self.refresh_embedded_preview()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar: {e}")
    else:
        try:
            self.dashboard_process.terminate()
            self.dashboard_process.wait(timeout=5)
        except Exception:
            self.dashboard_process.kill()
        
        self.dashboard_process = None
        self.dashboard_btn.config(text="▶️ Iniciar Servidor Web", style="Success.TButton")
        self.dashboard_status_lbl.config(text="⚫ Servidor Detenido", foreground="gray")
        self.dashboard_port_lbl.config(text="")
        ToastNotification.show(self.root, "Dashboard Web Detenido", "info")


def open_url(url):
    import webbrowser
    webbrowser.open(url)


def refresh_elite_metrics(self):
    """Actualiza las métricas Elite Corporate en el dashboard."""
    try:
        from app.services.elite_corporate_features import (
            FilterMetricsDashboard, CooldownLogger, PerformanceAlert,
            FilterDecisionHistory,
        )
        metrics_db = FilterMetricsDashboard()
        stats = metrics_db.get_stats_summary()
        self.elite_accepted_lbl.config(text=f"✅ Aceptados: {stats['accepted']}")
        self.elite_rejected_lbl.config(text=f"❌ Rechazados: {stats['rejected']}")
        self.elite_rate_lbl.config(text=f"📊 Tasa Aceptación: {stats['acceptance_rate']}%")
        top_kw = stats.get("top_keywords", {})
        if top_kw:
            top_items = list(top_kw.items())[:3]
            kw_text = ", ".join(f"{k}:{c}" for k, c in top_items)
            self.elite_top_kw_lbl.config(text=f"🏆 Top KW: {kw_text}")
        else:
            self.elite_top_kw_lbl.config(text="🏆 Top KW: --")

        cooldown_db = CooldownLogger()
        cd_status = cooldown_db.get_all_status()
        active_cooldowns = sum(1 for s in cd_status.values() if s.get("active", False))
        self.elite_cooldown_lbl.config(
            text=f"⏳ Cooldown: {active_cooldowns} activo(s)" if active_cooldowns else "⏳ Cooldown: 0"
        )

        alert_db = PerformanceAlert()
        alerts = alert_db.check_and_alert()
        active_alerts = sum(1 for a in alerts if a.get("active", False)) if alerts else 0
        if alerts:
            urgent = [a for a in alerts if a.get("active")]
            if urgent:
                self.elite_alert_lbl.config(
                    text=f"⚠️ Alertas: {len(urgent)} activa(s)", foreground="#ef4444"
                )
            else:
                self.elite_alert_lbl.config(text=f"⚠️ Alertas: {active_alerts}", foreground="#f59e0b")
        else:
            self.elite_alert_lbl.config(text="⚠️ Alertas: 0", foreground="#10b981")
    except Exception:
        self.elite_accepted_lbl.config(text="✅ Aceptados: --")
        self.elite_rejected_lbl.config(text="❌ Rechazados: --")
        self.elite_rate_lbl.config(text="📊 Tasa Aceptación: --")
        self.elite_alert_lbl.config(text="⚠️ Alertas: --")
        self.elite_cooldown_lbl.config(text="⏳ Cooldown: --")
        self.elite_top_kw_lbl.config(text="🏆 Top KW: --")


def _show_elite_metrics_popup(self):
    """Muestra popup con dashboard detallado de métricas de filtros."""
    try:
        from app.services.elite_corporate_features import FilterMetricsDashboard
        db = FilterMetricsDashboard()
        stats = db.get_stats_summary()
        msg = (
            f"📊 Dashboard de Métricas de Filtros\n"
            f"{'='*35}\n"
            f"✅ Aceptados: {stats['accepted']}\n"
            f"❌ Rechazados: {stats['rejected']}\n"
            f"📊 Total evaluados: {stats['total']}\n"
            f"📈 Tasa aceptación: {stats['acceptance_rate']}%\n"
            f"⚠️ Falsos negativos: {stats['false_negative_rate']}%\n"
        )
        if stats.get("top_keywords"):
            msg += f"\n🏆 Top keywords:\n"
            for kw, cnt in list(stats["top_keywords"].items())[:10]:
                msg += f"   • {kw}: {cnt} hits\n"
        messagebox.showinfo("📊 Dashboard de Métricas de Filtros", msg)
    except Exception as e:
        messagebox.showwarning("Métricas", f"No hay datos de métricas aún.\n{e}")


def _show_elite_history_popup(self):
    """Muestra popup con historial de decisiones de filtros."""
    try:
        from app.services.elite_corporate_features import FilterDecisionHistory
        db = FilterDecisionHistory()
        decisions = db.query(limit=20)
        if not decisions:
            messagebox.showinfo("Historial", "No hay decisiones registradas aún.")
            return
        msg = "📜 Últimas Decisiones de Filtros:\n" + "="*35 + "\n"
        for d in decisions[:20]:
            action = d.get("action", "?")[:10]
            rule = d.get("rule_triggered", "?")[:20]
            vid = d.get("video_id", "?")[:20]
            msg += f"• {vid:20s} | {action:10s} | {rule:20s}\n"
        messagebox.showinfo("Historial de Decisiones", msg)
    except Exception as e:
        messagebox.showwarning("Historial", f"Error al cargar: {e}")


def _export_elite_config(self):
    """Exporta configuración de filtros Elite a archivo JSON."""
    try:
        from app.services.elite_corporate_features import FilterConfigIO
        from tkinter import filedialog
        filepath = filedialog.asksaveasfilename(
            title="Exportar Configuración de Filtros",
            defaultextension=".json",
            filetypes=[("JSON", "*.json")]
        )
        if filepath:
            settings = {}
            if hasattr(self, "settings"):
                settings = self.settings
            if FilterConfigIO.export(settings, filepath):
                messagebox.showinfo("Éxito", f"Configuración exportada a:\n{filepath}")
            else:
                messagebox.showerror("Error", "No se pudo exportar la configuración")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def set_monitor_running(running: bool):
    """Actualiza el estado del monitor en AppState (thread-safe)."""
    AppState.set("monitor_running", running)


def get_monitor_running() -> bool:
    """Obtiene el estado del monitor desde AppState."""
    return AppState.get("monitor_running", False)


def refresh_embedded_preview(self):
    """Refresca el preview embebido con datos del dashboard."""
    try:
        # Intentar obtener datos del dashboard via API local
        import socket
        import json
        
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                s.connect(('localhost', 8000))
            # Dashboard activo
            self.emb_status.config(text="Estado: 🟢 Activo", foreground="#10b981")
        except:
            # Dashboard inactivo
            self.emb_status.config(text="Estado: ⚫ Detenido", foreground="#64748b")
        
        # Obtener datos del monitor si existe
        if hasattr(self, 'monitor_service') and self.monitor_service:
            try:
                stats = self.monitor_service.get_statistics()
                channels = stats.get('active_channels', 0)
                videos = stats.get('total_videos', 0)
                self.emb_active_channels.config(text=f"Canales: {channels}")
                self.emb_total_videos.config(text=f"Videos: {videos}")
            except:
                self.emb_active_channels.config(text="Canales: --")
                self.emb_total_videos.config(text="Videos: --")
        elif hasattr(self, 'db_manager') and self.db_manager:
            try:
                from app.services.monitor_service import ChannelMonitorService
                temp_service = ChannelMonitorService(db_manager=self.db_manager)
                stats = temp_service.get_statistics()
                channels = stats.get('active_channels', 0)
                videos = stats.get('total_videos', 0)
                self.emb_active_channels.config(text=f"Canales: {channels}")
                self.emb_total_videos.config(text=f"Videos: {videos}")
            except:
                self.emb_active_channels.config(text="Canales: --")
                self.emb_total_videos.config(text="Videos: --")
        else:
            self.emb_active_channels.config(text="Canales: --")
            self.emb_total_videos.config(text="Videos: --")
            
    except Exception as e:
        self.emb_active_channels.config(text="Canales: --")
        self.emb_total_videos.config(text="Videos: --")
        self.emb_status.config(text="Estado: ⚠️ Error", foreground="#f59e0b")


def _schedule_preview_refresh(self):
    """Programa la próxima actualización del preview."""
    try:
        self.refresh_embedded_preview()
        self.refresh_elite_metrics()
    except Exception:
        pass
    finally:
        # Actualizar cada 10 segundos
        self.root.after(10000, self._schedule_preview_refresh)
