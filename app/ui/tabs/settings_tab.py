"""
KDP Master - Settings Tab
=================
Pestaña centralizada de configuración.
"""

import os
import json
import customtkinter as ctk
from tkinter import messagebox
from pathlib import Path

try:
    from app.core.design_system import design_tokens, get_font, get_color, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


class SettingsTab(ctk.CTkFrame):
    def __init__(self, parent, app_instance):
        super().__init__(parent, fg_color="#2B2B2B")
        self.app = app_instance
        self.config_file = self.app.config_file if hasattr(self.app, 'config_file') else None
        
        self._create_ui()
        self._load_settings()
    
    def _create_ui(self):
        title = ctk.CTkLabel(
            self, 
            text="⚙️ Configuración"
        )
        title.pack(pady=(20, 10))
        
        scroll = ctk.CTkScrollableFrame(self, label_text="Opciones")
        scroll.pack(fill=ctk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        self._create_notification_section(scroll)
        self._create_summary_section(scroll)
        self._create_channel_filter_section(scroll)
        self._create_elite_filter_section(scroll)
        self._create_general_section(scroll)
    
    def _create_notification_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color="#2B2B2B")
        section.pack(fill=ctk.X, pady=(0, 15))
        
        ctk.CTkLabel(
            section, 
            text="🔔 Notificaciones", 
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["xl"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        self.notify_enabled_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Habilitar notificaciones",
            variable=self.notify_enabled_var,
            command=self._on_settings_changed
        ).pack(anchor="w", padx=20)
        
        self.notify_native_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            section,
            text="Notificaciones Windows nativas (Action Center)",
            variable=self.notify_native_var,
            command=self._on_settings_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.notify_internal_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Notificaciones internas (en app)",
            variable=self.notify_internal_var,
            command=self._on_settings_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        ctk.CTkLabel(section, text="Silencio entre notificaciones (minutos):").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.cooldown_var = ctk.IntVar(value=5)
        slider = ctk.CTkSlider(
            section,
            from_=0,
            to=30,
            number_of_steps=30,
            variable=self.cooldown_var,
            command=self._on_cooldown_changed
        )
        slider.pack(fill=ctk.X, padx=20, pady=5)
        
        self.cooldown_label = ctk.CTkLabel(section, text=f"{self.cooldown_var.get()} minutos")
        self.cooldown_label.pack(anchor="w", padx=20)
        
        self.notify_video_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Notificar nuevos videos detectados",
            variable=self.notify_video_var,
            command=self._on_settings_changed
        ).pack(anchor="w", padx=20, pady=(10, 0))
        
        self.notify_processing_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Notificar procesamiento completado",
            variable=self.notify_processing_var,
            command=self._on_settings_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        # MÓDULO 6: Sección de Umbrales de Alerta
        ctk.CTkLabel(
            section,
            text="📊 Umbrales de Alerta:",
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["l"], weight="bold")
        ).pack(anchor="w", pady=(15, 5))
        
        ctk.CTkLabel(section, text="Videos nuevos para notificación:").pack(anchor="w", padx=20)
        
        self.threshold_videos_var = ctk.IntVar(value=5)
        threshold_slider = ctk.CTkSlider(
            section,
            from_=1,
            to=20,
            number_of_steps=19,
            variable=self.threshold_videos_var,
            command=self._on_threshold_changed
        )
        threshold_slider.pack(fill=ctk.X, padx=20, pady=5)
        
        self.threshold_label = ctk.CTkLabel(section, text=f"{self.threshold_videos_var.get()} videos")
        self.threshold_label.pack(anchor="w", padx=20)
        
        ctk.CTkLabel(section, text="Ventana de tiempo (minutos):").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.threshold_window_var = ctk.IntVar(value=30)
        window_slider = ctk.CTkSlider(
            section,
            from_=5,
            to=120,
            number_of_steps=23,
            variable=self.threshold_window_var,
            command=self._on_window_changed
        )
        window_slider.pack(fill=ctk.X, padx=20, pady=5)
        
        self.window_label = ctk.CTkLabel(section, text=f"{self.threshold_window_var.get()} minutos")
        self.window_label.pack(anchor="w", padx=20)
        
    def _create_channels_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color="#2B2B2B")
        section.pack(fill=ctk.X, pady=(0, 15))
        
        ctk.CTkLabel(
            section, 
            text="📺 Configuración de Canales", 
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["xl"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Habilitar filtros por canal
        self.channel_filter_enabled_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            section,
            text="Habilitar filtros por canal",
            variable=self.channel_filter_enabled_var,
            command=self._on_channel_filter_toggle_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        # Modo de filtro (whitelist/blacklist)
        ctk.CTkLabel(section, text="Modo de filtro:").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.filter_mode_var = ctk.StringVar(value="whitelist")
        filter_mode_frame = ctk.CTkFrame(section, fg_color="transparent")
        filter_mode_frame.pack(fill=ctk.X, padx=20, pady=5)
        
        ctk.CTkRadioButton(
            filter_mode_frame,
            text="Lista Blanca (Solo notificar estos canales)",
            variable=self.filter_mode_var,
            value="whitelist",
            command=self._on_filter_mode_changed
        ).pack(side="left", padx=(0, 15))
        
        ctk.CTkRadioButton(
            filter_mode_frame,
            text="Lista Negra (No notificar estos canales)",
            variable=self.filter_mode_var,
            value="blacklist",
            command=self._on_filter_mode_changed
        ).pack(side="left")
        
        # Lista de canales
        ctk.CTkLabel(section, text="Canales (uno por línea o separados por coma):").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.channels_textbox = ctk.CTkTextbox(section, width=400, height=100)
        self.channels_textbox.pack(fill=ctk.X, padx=20, pady=5)
        self.channels_textbox.bind("<KeyRelease>", lambda e: self._on_channels_changed())
        
        # Botones de gestión
        channels_btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        channels_btn_frame.pack(fill=ctk.X, padx=20, pady=5)
        
        ctk.CTkButton(
            channels_btn_frame,
            text="Agregar Canal",
            command=self._add_channel_dialog,
            width=100
        ).pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            channels_btn_frame,
            text="Limpiar Lista",
            command=self._clear_channels,
            width=100
        ).pack(side="left", padx=5)
        
    def _create_download_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color="#2B2B2B")
        section.pack(fill=ctk.X, pady=(0, 15))
        
        ctk.CTkLabel(
            section, 
            text="📥 Opciones de Descarga", 
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["xl"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Formato de subtítulos
        ctk.CTkLabel(section, text="Formato de subtítulos:").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.subtitle_format_var = ctk.StringVar(value="vtt")
        format_combo = ctk.CTkComboBox(
            section,
            values=["vtt", "srt", "ass"],
            variable=self.subtitle_format_var,
            command=self._on_subtitle_format_changed
        )
        format_combo.pack(fill=ctk.X, padx=20, pady=5)
        
        # Idiomas de subtítulos
        ctk.CTkLabel(section, text="Idiomas de subtítulos:").pack(anchor="w", padx=20, pady=(10, 0))
        
        lang_frame = ctk.CTkFrame(section, fg_color="transparent")
        lang_frame.pack(fill=ctk.X, padx=20, pady=5)
        
        self.lang_es_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            lang_frame,
            text="Español",
            variable=self.lang_es_var,
            command=self._on_subtitle_langs_changed
        ).pack(side="left", padx=(0, 10))
        
        self.lang_en_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            lang_frame,
            text="Inglés",
            variable=self.lang_en_var,
            command=self._on_subtitle_langs_changed
        ).pack(side="left", padx=(0, 10))
        
        self.lang_auto_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            lang_frame,
            text="Auto-generados",
            variable=self.lang_auto_var,
            command=self._on_subtitle_langs_changed
        ).pack(side="left")
        
        # Número máximo de reintentos
        ctk.CTkLabel(section, text="Máximo de reintentos:").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.max_retries_var = ctk.IntVar(value=3)
        retries_slider = ctk.CTkSlider(
            section,
            from_=0,
            to=5,
            number_of_steps=5,
            variable=self.max_retries_var,
            command=self._on_max_retries_changed
        )
        retries_slider.pack(fill=ctk.X, padx=20, pady=5)
        
        self.max_retries_label = ctk.CTkLabel(section, text=f"{self.max_retries_var.get()} reintentos")
        self.max_retries_label.pack(anchor="w", padx=20)
        
        # Límite de videos
        ctk.CTkLabel(section, text="Límite de videos (0 = ilimitado):").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.video_limit_var = ctk.IntVar(value=50)
        limit_slider = ctk.CTkSlider(
            section,
            from_=0,
            to=200,
            number_of_steps=20,
            variable=self.video_limit_var,
            command=self._on_video_limit_changed
        )
        limit_slider.pack(fill=ctk.X, padx=20, pady=5)
        
        self.video_limit_label = ctk.CTkLabel(section, text=f"{self.video_limit_var.get()} videos")
        self.video_limit_label.pack(anchor="w", padx=20)
        
        # Toggles para IA
        ctk.CTkLabel(section, text="Opciones de IA:").pack(anchor="w", padx=20, pady=(15, 5))
        
        self.scoring_enabled_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            section,
            text="Habilitar scoring IA (filtrar videos por relevancia)",
            variable=self.scoring_enabled_var,
            command=self._on_scoring_toggle_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        self.ia_analysis_enabled_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            section,
            text="Habilitar análisis IA post-descarga",
            variable=self.ia_analysis_enabled_var,
            command=self._on_ia_analysis_toggle_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
    
    def _on_threshold_changed(self, value):
        self.threshold_label.configure(text=f"{int(value)} videos")
    
    def _on_window_changed(self, value):
        self.window_label.configure(text=f"{int(value)} minutos")

    def _on_subtitle_format_changed(self, value):
        self._save_settings()

    def _on_subtitle_langs_changed(self):
        self._save_settings()

    def _on_max_retries_changed(self, value):
        self.max_retries_label.configure(text=f"{int(value)} reintentos")
        self._save_settings()

    def _on_video_limit_changed(self, value):
        self.video_limit_label.configure(text=f"{int(value)} videos")
        self._save_settings()

    def _on_scoring_toggle_changed(self):
        self._save_settings()

    def _on_ia_analysis_toggle_changed(self):
        self._save_settings()

    def _on_channel_filter_toggle_changed(self):
        self._save_settings()

    def _on_filter_mode_changed(self):
        self._save_settings()

    def _on_channels_changed(self):
        # Guardar con retraso para evitar guardados excesivos mientras se escribe
        if hasattr(self, '_channels_save_timer'):
            self.after_cancel(self._channels_save_timer)
        self._channels_save_timer = self.after(1000, self._save_settings)

    def _add_channel_dialog(self):
        from tkinter import simpledialog
        channel = simpledialog.askstring(
            "Agregar Canal",
            "Ingresa la URL o ID del canal de YouTube:",
            parent=self
        )
        if channel:
            channel = channel.strip()
            if channel:
                current_text = self.channels_textbox.get("1.0", "end-1c")
                if current_text:
                    # Añadir coma si no termina en coma o salto de línea
                    if not current_text.endswith((',', '\n')):
                        current_text += ", "
                    new_text = current_text + channel
                else:
                    new_text = channel
                self.channels_textbox.delete("1.0", "end")
                self.channels_textbox.insert("1.0", new_text)
                self._on_channels_changed()

    def _clear_channels(self):
        self.channels_textbox.delete("1.0", "end")
        self._on_channels_changed()
    
    def _create_elite_filter_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color="#2B2B2B")
        section.pack(fill=ctk.X, pady=(0, 15))

        ctk.CTkLabel(
            section,
            text="🏢 Filtros Elite Corporate",
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["xl"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))

        self.elite_hybrid_enabled_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Filtro híbrido (incluir/excluir por keywords)",
            variable=self.elite_hybrid_enabled_var,
            command=self._save_settings
        ).pack(anchor="w", padx=20, pady=(5, 0))

        ctk.CTkLabel(section, text="Umbral de confianza híbrido:").pack(anchor="w", padx=20, pady=(10, 0))
        self.elite_threshold_var = ctk.DoubleVar(value=0.7)
        threshold_slider = ctk.CTkSlider(
            section, from_=0.0, to=1.0, number_of_steps=20,
            variable=self.elite_threshold_var,
            command=self._on_elite_threshold_changed
        )
        threshold_slider.pack(fill=ctk.X, padx=20, pady=5)
        self.elite_threshold_label = ctk.CTkLabel(section, text=f"{self.elite_threshold_var.get():.2f}")
        self.elite_threshold_label.pack(anchor="w", padx=20)

        ctk.CTkLabel(section, text="Cooldown entre notificaciones (minutos):").pack(anchor="w", padx=20, pady=(10, 0))
        self.elite_cooldown_var = ctk.IntVar(value=60)
        cooldown_slider = ctk.CTkSlider(
            section, from_=5, to=480, number_of_steps=95,
            variable=self.elite_cooldown_var,
            command=self._on_elite_cooldown_changed
        )
        cooldown_slider.pack(fill=ctk.X, padx=20, pady=5)
        self.elite_cooldown_label = ctk.CTkLabel(section, text=f"{self.elite_cooldown_var.get()} min")
        self.elite_cooldown_label.pack(anchor="w", padx=20)

        ctk.CTkLabel(section, text="Umbral de alerta de rendimiento (%):").pack(anchor="w", padx=20, pady=(10, 0))
        self.elite_alert_var = ctk.DoubleVar(value=50.0)
        alert_slider = ctk.CTkSlider(
            section, from_=10.0, to=100.0, number_of_steps=18,
            variable=self.elite_alert_var,
            command=self._on_elite_alert_changed
        )
        alert_slider.pack(fill=ctk.X, padx=20, pady=5)
        self.elite_alert_label = ctk.CTkLabel(section, text=f"{self.elite_alert_var.get():.0f}%")
        self.elite_alert_label.pack(anchor="w", padx=20)

        self.elite_perf_alerts_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Alertas de rendimiento del filtro",
            variable=self.elite_perf_alerts_var,
            command=self._save_settings
        ).pack(anchor="w", padx=20, pady=(5, 0))

        self.elite_compound_var = ctk.StringVar(value="any")
        ctk.CTkLabel(section, text="Modo filtros compuestos:").pack(anchor="w", padx=20, pady=(10, 0))
        compound_combo = ctk.CTkComboBox(
            section, values=["any", "all"],
            variable=self.elite_compound_var,
            command=self._save_settings
        )
        compound_combo.pack(fill=ctk.X, padx=20, pady=5)

        self.elite_log_decisions_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            section,
            text="Registrar historial de decisiones de filtros",
            variable=self.elite_log_decisions_var,
            command=self._save_settings
        ).pack(anchor="w", padx=20, pady=(5, 0))

        btn_frame = ctk.CTkFrame(section, fg_color="transparent")
        btn_frame.pack(fill=ctk.X, padx=20, pady=(10, 5))

        ctk.CTkButton(
            btn_frame, text="📊 Ver Dashboard Métricas",
            command=self._open_elite_metrics
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="📜 Ver Historial Decisiones",
            command=self._open_elite_history
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            btn_frame, text="📤 Exportar Config Filtros",
            command=self._export_filter_config
        ).pack(side="left")

    def _on_elite_threshold_changed(self, value):
        self.elite_threshold_label.configure(text=f"{float(value):.2f}")
        self._save_settings()

    def _on_elite_cooldown_changed(self, value):
        self.elite_cooldown_label.configure(text=f"{int(value)} min")
        self._save_settings()

    def _on_elite_alert_changed(self, value):
        self.elite_alert_label.configure(text=f"{float(value):.0f}%")
        self._save_settings()

    def _open_elite_metrics(self):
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
                for kw, cnt in list(stats["top_keywords"].items())[:5]:
                    msg += f"   • {kw}: {cnt} hits\n"
            messagebox.showinfo("📊 Dashboard de Métricas de Filtros", msg)
        except Exception as e:
            messagebox.showwarning("Métricas", f"No hay datos de métricas aún.\n{e}")

    def _open_elite_history(self):
        try:
            from app.services.elite_corporate_features import FilterDecisionHistory
            db = FilterDecisionHistory()
            decisions = db.query(limit=20)
            if not decisions:
                messagebox.showinfo("Historial", "No hay decisiones registradas aún.")
                return
            msg = "📜 Últimas Decisiones de Filtros:\n" + "="*35 + "\n"
            for d in decisions[:20]:
                msg += f"• {d.get('video_id','?')[:20]:20s} | {d.get('action','?'):10s} | {d.get('rule_triggered','?'):20s}\n"
            messagebox.showinfo("Historial de Decisiones", msg)
        except Exception as e:
            messagebox.showwarning("Historial", f"Error al cargar: {e}")

    def _export_filter_config(self):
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
                if hasattr(self.app, 'settings'):
                    settings = self.app.settings
                if FilterConfigIO.export(settings, filepath):
                    messagebox.showinfo("Éxito", f"Configuración exportada a:\n{filepath}")
                else:
                    messagebox.showerror("Error", "No se pudo exportar la configuración")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _create_general_section(self, parent):
        section = ctk.CTkFrame(parent, fg_color="#2B2B2B")
        section.pack(fill=ctk.X, pady=(15, 0))
        
        ctk.CTkLabel(
            section, 
            text="📁 Rutas", 
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["xl"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        ctk.CTkLabel(section, text="Directorio de entrada:").pack(anchor="w", padx=20)
        self.input_entry = ctk.CTkEntry(section, width=400)
        self.input_entry.pack(fill=ctk.X, padx=20, pady=2)
        
        btn_frame = ctk.CTkFrame(section, fg_color="#2B2B2B")
        btn_frame.pack(fill=ctk.X, padx=20, pady=(0, 10))
        
        ctk.CTkButton(
            btn_frame,
            text="Examinar...",
            command=self._browse_input_dir,
            width=100
        ).pack(side=ctk.LEFT)
        
        ctk.CTkLabel(section, text="Directorio de salida:").pack(anchor="w", padx=20, pady=(10, 0))
        
        self.output_entry = ctk.CTkEntry(section, width=400)
        self.output_entry.pack(fill=ctk.X, padx=20, pady=2)
        
        btn_frame2 = ctk.CTkFrame(section, fg_color="#2B2B2B")
        btn_frame2.pack(fill=ctk.X, padx=20, pady=(0, 10))
        
        ctk.CTkButton(
            btn_frame2,
            text="Examinar...",
            command=self._browse_output_dir,
            width=100
        ).pack(side=ctk.LEFT)
        
        # Crear sección de opciones de descarga
        self._create_download_section(scroll)
        
        # ==================== CONFIGURACIÓN DE CANALES ====================
        self._create_channels_section(scroll)
        
        # ==================== SONIDO PERSONALIZADO ====================
        ctk.CTkLabel(
            section,
            text="🔊 Sonido Personalizado:",
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["l"], weight="bold")
        ).pack(anchor="w", pady=(15, 5))
        
        self.custom_sound_enabled_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            section,
            text="Habilitar sonido personalizado para notificaciones",
            variable=self.custom_sound_enabled_var,
            command=self._on_custom_sound_toggle_changed
        ).pack(anchor="w", padx=20, pady=(5, 0))
        
        sound_frame = ctk.CTkFrame(section, fg_color="transparent")
        sound_frame.pack(fill=ctk.X, padx=20, pady=5)
        
        self.custom_sound_path_var = ctk.StringVar(value="")
        self.custom_sound_entry = ctk.CTkEntry(
            sound_frame,
            textvariable=self.custom_sound_path_var,
            width=250
        )
        self.custom_sound_entry.pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            sound_frame,
            text="Examinar...",
            command=self._browse_custom_sound,
            width=80
        ).pack(side="left")
        
        ctk.CTkButton(
            sound_frame,
            text="Probar",
            command=self._test_custom_sound,
            width=80
        ).pack(side="left", padx=(5, 0))
        
        # ==================== BACKUP/RESTORE MANUAL ====================
        ctk.CTkLabel(
            section,
            text="💾 Backup/Restore Manual:",
            font=        ctk.CTkFont(size=design_tokens.FONT_SCALE["l"], weight="bold")
        ).pack(anchor="w", pady=(15, 5))
        
        backup_frame = ctk.CTkFrame(section, fg_color="transparent")
        backup_frame.pack(fill=ctk.X, padx=20, pady=5)
        
        ctk.CTkButton(
            backup_frame,
            text="📥 Exportar Configuración",
            command=self._export_settings,
            width=120
        ).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(
            backup_frame,
            text="📤 Importar Configuración",
            command=self._import_settings,
            width=120
        ).pack(side="left")
        
        ctk.CTkButton(
            section,
            text="💾 Guardar configuración",
            command=self._save_settings,
            fg_color="#10b981",
            hover_color="#059669"
        ).pack(pady=(20, 0))
    
    def _on_cooldown_changed(self, value):
        self.cooldown_label.configure(text=f"{int(value)} minutos")
    
    def _on_settings_changed(self):
        self._save_settings()
    
    def _load_settings(self):
        if not self.config_file or not os.path.exists(self.config_file):
            return
        
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            notif = config.get("notifications", {})
            
            self.notify_enabled_var.set(notif.get("enabled", True))
            self.notify_native_var.set(notif.get("enable_native", False))
            self.notify_internal_var.set(notif.get("enable_internal", True))
            self.cooldown_var.set(notif.get("cooldown_minutes", 5))
            self.cooldown_label.configure(text=f"{self.cooldown_var.get()} minutos")
            self.notify_video_var.set(notif.get("notify_on_new_video", True))
            self.notify_processing_var.set(notif.get("notify_on_processing_complete", True))
            
            # MÓDULO 6: Cargar umbrales
            self.threshold_videos_var.set(notif.get("threshold_videos", 5))
            self.threshold_label.configure(text=f"{self.threshold_videos_var.get()} videos")
            self.threshold_window_var.set(notif.get("threshold_window_minutes", 30))
            self.window_label.configure(text=f"{self.threshold_window_var.get()} minutos")
            
            # CARGAR OPCIONES DE DESCARGA
            download_opts = config.get("download_options", {})
            self.subtitle_format_var.set(download_opts.get("subtitle_format", "vtt"))
            
            # Idiomas de subtítulos
            langs = download_opts.get("subtitle_languages", ["es", "en"])
            self.lang_es_var.set("es" in langs)
            self.lang_en_var.set("en" in langs)
            self.lang_auto_var.set("auto" in langs)
            
            self.max_retries_var.set(download_opts.get("max_retries", 3))
            self.max_retries_label.configure(text=f"{self.max_retries_var.get()} reintentos")
            
            self.video_limit_var.set(download_opts.get("video_limit", 50))
            self.video_limit_label.configure(text=f"{self.video_limit_var.get()} videos")
            
            # Toggles IA
            self.scoring_enabled_var.set(download_opts.get("scoring_enabled", False))
            self.ia_analysis_enabled_var.set(download_opts.get("ia_analysis_enabled", False))
            
            # CARGAR CONFIGURACIÓN DE CANALES
            self.channel_filter_enabled_var.set(notif.get("channel_filter_enabled", False))
            self.filter_mode_var.set(notif.get("filter_mode", "whitelist"))
            
            # Cargar lista de canales
            filtered_channels = notif.get("filtered_channels", [])
            if filtered_channels:
                # Formatear para mostrar (uno por línea o separados por coma)
                channels_text = ", ".join(filtered_channels)
                self.channels_textbox.delete("1.0", "end")
                self.channels_textbox.insert("1.0", channels_text)
            
            self.input_entry.delete(0, ctk.END)
            self.input_entry.insert(0, config.get("input_dir", ""))
            
            self.output_entry.delete(0, ctk.END)
            self.output_entry.insert(0, config.get("output_dir", ""))
            
        except Exception as e:
            print(f"Error cargando settings: {e}")
    
    def _save_settings(self):
        if not self.config_file:
            return
        
        try:
            existing = {}
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    existing = json.load(f)
            
            existing["notifications"] = {
                "enabled": self.notify_enabled_var.get(),
                "enable_native": self.notify_native_var.get(),
                "enable_internal": self.notify_internal_var.get(),
                "cooldown_minutes": self.cooldown_var.get(),
                "notify_on_new_video": self.notify_video_var.get(),
                "notify_on_processing_complete": self.notify_processing_var.get(),
                # MÓDULO 6: Umbrales de alerta
                "threshold_videos": self.threshold_videos_var.get(),
                "threshold_window_minutes": self.threshold_window_var.get(),
            }
            
            # GUARDAR OPCIONES DE DESCARGA
            languages = []
            if self.lang_es_var.get():
                languages.append("es")
            if self.lang_en_var.get():
                languages.append("en")
            if self.lang_auto_var.get():
                languages.append("auto")
            
            existing["download_options"] = {
                "subtitle_format": self.subtitle_format_var.get(),
                "subtitle_languages": languages,
                "max_retries": self.max_retries_var.get(),
                "video_limit": self.video_limit_var.get(),
                "scoring_enabled": self.scoring_enabled_var.get(),
                "ia_analysis_enabled": self.ia_analysis_enabled_var.get(),
            }
            
            # GUARDAR CONFIGURACIÓN DE CANALES
            # Obtener texto del textbox y procesarlo
            channels_text = self.channels_textbox.get("1.0", "end-1c")
            # Procesar el texto para extraer canales (separados por coma o newline)
            channels_list = []
            if channels_text.strip():
                # Dividir por coma y/o newline, limpiar espacios y filtrar vacíos
                import re
                raw_channels = re.split(r'[,\n]+', channels_text)
                channels_list = [ch.strip() for ch in raw_channels if ch.strip()]
            
            existing["notifications"]["channel_filter_enabled"] = self.channel_filter_enabled_var.get()
            existing["notifications"]["filter_mode"] = self.filter_mode_var.get()
            existing["notifications"]["filtered_channels"] = channels_list
            
            existing["input_dir"] = self.input_entry.get()
            existing["output_dir"] = self.output_entry.get()
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(existing, f, indent=2, ensure_ascii=False)
            
            # ACTUALIZAR CONFIGURACIÓN EN TIEMPO REAL EN LOS SERVICIOS
            if hasattr(self.app, 'download_service') and self.app.download_service:
                self.app.download_service.set_subtitles_format(self.subtitle_format_var.get())
                self.app.download_service.set_subtitles_languages(languages)
                self.app.download_service.set_max_retries(self.max_retries_var.get())
                self.app.download_service.set_video_limit(self.video_limit_var.get())
                if self.scoring_enabled_var.get():
                    self.app.download_service.enable_scoring()
                else:
                    self.app.download_service.disable_scoring()
                if self.ia_analysis_enabled_var.get():
                    self.app.download_service.enable_ia_analysis()
                else:
                    self.app.download_service.disable_ia_analysis()
            
            # ACTUALIZAR CONFIGURACIÓN DE NOTIFICACIONES EN TIEMPO REAL
            if hasattr(self.app, 'notifier') and self.app.notifier:
                # Actualizar configuración de resumen
                self.app.notifier.update_summary_settings(
                    enabled=self.summary_mode_var.get(),
                    interval_minutes=self.summary_interval_var.get(),
                    threshold=self.summary_threshold_var.get()
                )
                # Actualizar configuración de sonido personalizado
                self.app.notifier.update_custom_sound_settings(
                    enabled=self.custom_sound_enabled_var.get(),
                    sound_path=self.custom_sound_path_var.get()
                )
                # Actualizar configuración de filtros por canal
                self.app.notifier.notif_settings["channel_filter_enabled"] = self.channel_filter_enabled_var.get()
                self.app.notifier.notif_settings["filter_mode"] = self.filter_mode_var.get()
                self.app.notifier.notif_settings["filtered_channels"] = channels_list
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar la configuración:\n{e}")
    
    def _browse_input_dir(self):
        from tkinter import filedialog
        path = filedialog.askdirectory(title="Seleccionar directorio de entrada")
        if path:
            self.input_entry.delete(0, ctk.END)
            self.input_entry.insert(0, path)
    
    def _browse_output_dir(self):
        from tkinter import filedialog
        path = filedialog.askdirectory(title="Seleccionar directorio de salida")
        if path:
            self.output_entry.delete(0, ctk.END)
            self.output_entry.insert(0, path)