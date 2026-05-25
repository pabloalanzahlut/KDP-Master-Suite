"""
GUI Tab for Downloads
=====================
Pestaña de descargas para gui_app.py
"""

import tkinter as tk
from tkinter import ttk, messagebox, Menu
import os
import shutil
import threading
import time
import re
import json
from datetime import datetime
from pathlib import Path

# Importar componentes de UI y servicios
from app.ui.components.notifications import ToastNotification
from app.ui.components.tooltips import ToolTip
from app.services.download_service import DownloadService
from app.services.queue_intelligence import QueueIntelligence, QueueItem, ClearStrategy, QueueItemStatus

# Importar sistema de diseño UI/UX Phase 4
try:
    from app.core.design_system import design_tokens
    from app.core.stat_card import create_stat_card
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


def setup_download_tab(self):
    """Configura la pestaña de descargas."""
    main_container = ttk.Frame(self.tab_download)
    main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
    
    # ===== ZONA DE DRAG & DROP - UI/UX Phase 4 =====
    drop_zone_frame = ttk.LabelFrame(
        main_container, 
        text=" 📥 Zona de Descarga Rápida ",
        bootstyle="light",
        padding=(design_tokens.get_spacing("l"), design_tokens.get_spacing("l")) if DESIGN_SYSTEM_AVAILABLE else (20, 20)
    )
    drop_zone_frame.pack(fill=tk.X, pady=(0, design_tokens.get_spacing("l")) if DESIGN_SYSTEM_AVAILABLE else (0, 15))
    
    # Frame para drag & drop usando Design Tokens
    self.drop_frame = tk.Frame(
        drop_zone_frame,
        bg=design_tokens.get_color("light") if DESIGN_SYSTEM_AVAILABLE else ("#1e293b" if self.current_theme == "dark" else "#f8fafc"),
        relief="solid",
        bd=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 2,
        highlightthickness=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 2,
        highlightbackground=design_tokens.get_color("primary") if DESIGN_SYSTEM_AVAILABLE else "#3b82f6",
        highlightcolor=design_tokens.get_color("info") if DESIGN_SYSTEM_AVAILABLE else "#60a5fa",
        cursor="hand2"
    )
    self.drop_frame.pack(fill=tk.X, pady=(0, design_tokens.get_spacing("l")) if DESIGN_SYSTEM_AVAILABLE else (0, 15), 
                         ipady=design_tokens.get_spacing("xl") if DESIGN_SYSTEM_AVAILABLE else 40)
    
    # Texto central dentro del frame usando Design Tokens
    label_container = tk.Frame(self.drop_frame, 
                               bg=design_tokens.get_color("light") if DESIGN_SYSTEM_AVAILABLE else ("#1e293b" if self.current_theme == "dark" else "#f8fafc"))
    label_container.pack(expand=True)
    
    tk.Label(
        label_container,
        text="📁 ARRASTRA CANALES AQUÍ\no ingresa manualmente abajo",
        font=design_tokens.get_font("m", "bold") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 12, "bold"),
        bg=design_tokens.get_color("light") if DESIGN_SYSTEM_AVAILABLE else ("#1e293b" if self.current_theme == "dark" else "#f8fafc"),
        fg=design_tokens.get_color("primary") if DESIGN_SYSTEM_AVAILABLE else ("#60a5fa" if self.current_theme == "dark" else "#3b82f6"),
        justify="center"
    ).pack(expand=True, pady=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (8, 0))
    
    # Efectos visuales al pasar el mouse usando Design Tokens
    def on_drop_enter(event):
        if DESIGN_SYSTEM_AVAILABLE:
            self.drop_frame.config(
                bg=design_tokens.get_color("light"),
                highlightbackground=design_tokens.get_color("info"),
                highlightcolor=design_tokens.get_color("success")
            )
        else:
            # Fallback
            self.drop_frame.config(bg="#334155" if self.current_theme == "dark" else "#e0f2fe")
    
    def on_drop_leave(event):
        if DESIGN_SYSTEM_AVAILABLE:
            self.drop_frame.config(
                bg=design_tokens.get_color("light"),
                highlightbackground=design_tokens.get_color("primary"),
                highlightcolor=design_tokens.get_color("info")
            )
        else:
            # Fallback
            self.drop_frame.config(bg="#1e293b" if self.current_theme == "dark" else "#f8fafc")
    
    self.drop_frame.bind("<Enter>", on_drop_enter)
    self.drop_frame.bind("<Leave>", on_drop_leave)
    # Make frame clickable to open file browser
    self.drop_frame.bind("<Button-1>", lambda e: self.browse_files())
    label_container.bind("<Button-1>", lambda e: self.browse_files())
    
    # DND no disponible (tkinterdnd2 no está en requirements)
    # El drop funciona solo pegando en el campo de texto
    pass
    
    # URL input section - UI/UX Phase 4
    url_input_frame = ttk.Frame(drop_zone_frame)
    url_input_frame.pack(fill=tk.X, pady=(0, design_tokens.get_spacing("s")) if DESIGN_SYSTEM_AVAILABLE else (0, 10))
    
    ttk.Label(
        url_input_frame, 
        text="🔗 URL:",
        font=design_tokens.get_font("m", "bold") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 11, "bold")
    ).pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("s")) if DESIGN_SYSTEM_AVAILABLE else (0, 10))
    
    self.url_combo = ttk.Combobox(
        url_input_frame, 
        textvariable=self.url_var,
        font=design_tokens.get_font("m") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 11),
        width=55
    )
    self.url_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, 
                       padx=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 5, 
                       ipady=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 6)
    self.update_channel_combo()
    ToolTip(self.url_combo, "Escribe una URL de Video, @Canal o selecciona uno de tus favoritos")
    
    btn_container = ttk.Frame(url_input_frame)
    btn_container.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("m"), 0) if DESIGN_SYSTEM_AVAILABLE else (10, 0))
    
    ttk.Button(
        btn_container, 
        text="📋", 
        command=self.paste_from_clipboard, 
        width=4,
        bootstyle="outline" if DESIGN_SYSTEM_AVAILABLE else "secondary",
        ipadx=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2,
        ipady=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2
    ).pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("xs")) if DESIGN_SYSTEM_AVAILABLE else (0, 2))
    ToolTip(btn_container.winfo_children()[-1], "Pegar desde portapapeles")
    
    ttk.Button(
        btn_container, 
        text="⭐", 
        command=self.manage_channels, 
        width=4,
        bootstyle="outline" if DESIGN_SYSTEM_AVAILABLE else "secondary",
        ipadx=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2,
        ipady=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2
    ).pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("xs")) if DESIGN_SYSTEM_AVAILABLE else (0, 2))
    ToolTip(btn_container.winfo_children()[-1], "Gestionar canales favoritos")
    
    ttk.Button(
        btn_container, 
        text="🔍", 
        command=lambda: verify_url_quick(self), 
        width=4,
        bootstyle="outline" if DESIGN_SYSTEM_AVAILABLE else "secondary",
        ipadx=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2,
        ipady=design_tokens.get_spacing("xs") if DESIGN_SYSTEM_AVAILABLE else 2
    ).pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("xs")) if DESIGN_SYSTEM_AVAILABLE else (0, 2))
    ToolTip(btn_container.winfo_children()[-1], "Verificar disponibilidad y CC del video")
    
    self.cc_indicator_var = tk.StringVar(value="")
    self.cc_indicator_label = ttk.Label(
        btn_container, 
        textvariable=self.cc_indicator_var,
        font=design_tokens.get_font("m") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 10),
        foreground=design_tokens.get_color("muted") if DESIGN_SYSTEM_AVAILABLE else "#94a3b8"
    )
    self.cc_indicator_label.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (5, 0))
    
    # Action buttons section - UI/UX Phase 4
    action_frame = ttk.Frame(drop_zone_frame)
    action_frame.pack(fill=tk.X, pady=(design_tokens.get_spacing("l"), 0) if DESIGN_SYSTEM_AVAILABLE else (15, 0))
    
    self.btn_direct_download = ttk.Button(
        action_frame, 
        text="⚡ DESCARGA INMEDIATA", 
        command=self.start_download,
        bootstyle="success-outline" if DESIGN_SYSTEM_AVAILABLE else "success",
        ipadx=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 10,
        ipady=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 10
    )
    self.btn_direct_download.pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("m")) if DESIGN_SYSTEM_AVAILABLE else (0, 10))
    ToolTip(self.btn_direct_download, "Descargar inmediatamente sin añadir a la cola")
    
    ttk.Button(
        action_frame, 
        text="➕ Añadir a Cola", 
        command=self.add_to_queue,
        bootstyle="primary-outline" if DESIGN_SYSTEM_AVAILABLE else "primary",
        ipadx=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 0,
        ipady=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 0
    ).pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (0, 0))
    
    ttk.Label(
        action_frame, 
        text="  Filtros:",
        font=design_tokens.get_font("m", "bold") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9, "bold")
    ).pack(side=tk.LEFT, padx=(design_tokens.get_spacing("m"), design_tokens.get_spacing("s")) if DESIGN_SYSTEM_AVAILABLE else (15, 5))
    
    self.filter_lang_var = tk.StringVar(value="Todos")
    lang_combo = ttk.Combobox(
        action_frame, 
        textvariable=self.filter_lang_var,
        values=["Todos", "es", "en", "pt", "fr", "de", "it", "ja", "ko", "zh"], 
        width=6, 
        state="readonly",
        font=design_tokens.get_font("s") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9)
    )
    lang_combo.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (2, 0))
    ToolTip(lang_combo, "Filtrar por idioma de subtítulos")
    
    self.filter_quality_var = tk.StringVar(value="Std")
    quality_combo = ttk.Combobox(
        action_frame, 
        textvariable=self.filter_quality_var,
        values=["Std", "Alta", "Media", "Baja"], 
        width=6, 
        state="readonly",
        font=design_tokens.get_font("s") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9)
    )
    quality_combo.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (2, 0))
    ToolTip(quality_combo, "Filtrar por calidad de subtítulos")
    
    self.filter_duration_var = tk.StringVar(value="Any")
    dur_combo = ttk.Combobox(
        action_frame, 
        textvariable=self.filter_duration_var,
        values=["Any", "<5min", "5-20min", "20-60min", ">60min"], 
        width=7, 
        state="readonly",
        font=design_tokens.get_font("s") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9)
    )
    dur_combo.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 0) if DESIGN_SYSTEM_AVAILABLE else (2, 0))
    ToolTip(dur_combo, "Filtrar por duración del video")
    
    # Scoring inline frame - UI/UX Phase 4
    scoring_inline_frame = ttk.Frame(drop_zone_frame)
    scoring_inline_frame.pack(fill=tk.X, pady=(design_tokens.get_spacing("m"), 0) if DESIGN_SYSTEM_AVAILABLE else (10, 0))
    
    self.quick_scoring_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(
        scoring_inline_frame, 
        text="🎯 Scoring IA",
        variable=self.quick_scoring_var,
        bootstyle="round-toggle"
    ).pack(side=tk.LEFT, padx=(0, design_tokens.get_spacing("m")) if DESIGN_SYSTEM_AVAILABLE else (0, 10))
    ToolTip(scoring_inline_frame.winfo_children()[-1], "Activar filtrado por relevancia KDP")
    
    ttk.Label(
        scoring_inline_frame, 
        text="Min:",
        font=design_tokens.get_font("m") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 9)
    ).pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 2) if DESIGN_SYSTEM_AVAILABLE else (5, 2))
    self.quick_min_score_var = tk.IntVar(value=50)
    score_scale = ttk.Scale(
        scoring_inline_frame, 
        from_=0, to=100, variable=self.quick_min_score_var,
        orient=tk.HORIZONTAL, length=100
    )
    score_scale.pack(side=tk.LEFT, padx=design_tokens.get_spacing("s") if DESIGN_SYSTEM_AVAILABLE else 2)
    ttk.Label(
        scoring_inline_frame, 
        textvariable=self.quick_min_score_var, 
        width=3,
        font=design_tokens.get_font("s") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 8)
    ).pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 2) if DESIGN_SYSTEM_AVAILABLE else (5, 2))
    
    self.scoring_status_var = tk.StringVar(value="")
    self.scoring_status_label = ttk.Label(
        scoring_inline_frame, 
        textvariable=self.scoring_status_var,
        font=design_tokens.get_font("s") if DESIGN_SYSTEM_AVAILABLE else ("Segoe UI", 8),
        foreground=design_tokens.get_color("muted") if DESIGN_SYSTEM_AVAILABLE else "#94a3b8"
    )
    self.scoring_status_label.pack(side=tk.LEFT, padx=(design_tokens.get_spacing("s"), 2) if DESIGN_SYSTEM_AVAILABLE else (5, 2))
    
    # ===== SECCIÓN DE COLA Y PARÁMETROS =====
    bottom_container = ttk.Frame(main_container)
    bottom_container.pack(fill=tk.BOTH, expand=True)
    
    queue_frame = ttk.LabelFrame(bottom_container, text=" 📝 Cola de Procesamiento por Lotes ", padding=15)
    queue_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
    
    queue_controls = ttk.Frame(queue_frame)
    queue_controls.pack(fill=tk.X, pady=(0, 10))
    
    self.btn_start_queue = ttk.Button(queue_controls, text="▶️ INICIAR COLA", 
                                     command=self.start_queue_download, style="Primary.TButton")
    self.btn_start_queue.pack(side=tk.LEFT, padx=(0, 5))
    
    self.btn_pause_queue = ttk.Button(queue_controls, text="⏸️ Pausar", 
                                     command=self.toggle_pause_queue, state='disabled')
    self.btn_pause_queue.pack(side=tk.LEFT, padx=2)
    
    self.btn_remove_queue = ttk.Button(queue_controls, text="🗑️ Quitar", 
                                      command=self.remove_from_queue, style="Warning.TButton")
    self.btn_remove_queue.pack(side=tk.LEFT, padx=2)
    
    self.btn_clear_queue = ttk.Button(queue_controls, text="🔥 Vaciar", 
                                     command=self.clear_queue, style="Danger.TButton")
    self.btn_clear_queue.pack(side=tk.LEFT, padx=2)
    
    ttk.Separator(queue_controls, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)
    
    ttk.Button(queue_controls, text="✅ Todo", width=6,
              command=lambda: self.queue_listbox.selection_set(0, tk.END)).pack(side=tk.LEFT, padx=2)
    ttk.Button(queue_controls, text="❌ Ninguno", width=8,
              command=lambda: self.queue_listbox.selection_clear(0, tk.END)).pack(side=tk.LEFT, padx=2)

    # MÓDULO: Seleccionar Solo No Procesados
    ttk.Button(queue_controls, text="📋 No Procesados", width=12,
              command=self.select_unprocessed_in_queue).pack(side=tk.LEFT, padx=2)
    ToolTip(queue_controls.winfo_children()[-1], "Seleccionar solo videos no procesados")

    # MÓDULO: Configuración de Límite y Paginación
    ttk.Button(queue_controls, text="📊 Límite", width=6,
              command=self.show_batch_limit_dialog).pack(side=tk.LEFT, padx=2)
    ToolTip(queue_controls.winfo_children()[-1], "Configurar límite de videos y paginación")

    ttk.Separator(queue_controls, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=5, fill=tk.Y)

    # NUEVOS BOTONES: Gestión de Cola Inteligente v3.4.8
    self.btn_undo = ttk.Button(queue_controls, text="↩️", width=3,
                               command=self.undo_last_action, state='disabled')
    self.btn_undo.pack(side=tk.LEFT, padx=1)
    ToolTip(self.btn_undo, "Deshacer última acción (Ctrl+Z)")

    self.btn_redo = ttk.Button(queue_controls, text="↪️", width=3,
                               command=self.redo_last_action, state='disabled')
    self.btn_redo.pack(side=tk.LEFT, padx=1)
    ToolTip(self.btn_redo, "Rehacer última acción deshecha")

    self.btn_recycle_bin = ttk.Button(queue_controls, text="🗑️", width=3,
                                      command=self.show_recycle_bin)
    self.btn_recycle_bin.pack(side=tk.LEFT, padx=1)
    ToolTip(self.btn_recycle_bin, "Ver papelera de reciclaje")

    self.btn_smart_clean = ttk.Button(queue_controls, text="✨", width=3,
                                      command=self.show_smart_clean_suggestions)
    self.btn_smart_clean.pack(side=tk.LEFT, padx=1)
    ToolTip(self.btn_smart_clean, "Sugerencias IA de limpieza")

    self.btn_queue_stats = ttk.Button(queue_controls, text="📈", width=3,
                                      command=self.show_queue_stats)
    self.btn_queue_stats.pack(side=tk.LEFT, padx=1)
    ToolTip(self.btn_queue_stats, "Estadísticas de la cola")

    self.queue_count_label = ttk.Label(queue_controls, text="0 items",
                                      font=("Segoe UI", 9), foreground="#94a3b8")
    self.queue_count_label.pack(side=tk.RIGHT, padx=10)
    
    list_container = ttk.Frame(queue_frame)
    list_container.pack(fill=tk.BOTH, expand=True)
    
    self.queue_listbox = tk.Listbox(list_container, height=8, 
                                   font=("Segoe UI", 10),
                                   bg="#1e293b" if self.current_theme == "dark" else "#ffffff",
                                   fg="#f1f5f9" if self.current_theme == "dark" else "#0f172a",
                                   selectbackground="#3b82f6",
                                   selectforeground="white",
                                   borderwidth=0, 
                                   highlightthickness=1,
                                   highlightbackground="#334155" if self.current_theme == "dark" else "#e2e8f0",
                                   relief="flat")
    self.queue_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    queue_scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.queue_listbox.yview)
    queue_scrollbar.pack(side=tk.RIGHT, fill="y")
    self.queue_listbox.config(yscrollcommand=queue_scrollbar.set)
    
    # === MODULO: PROGRESO_LOTES (INICIO) - WIDGET DE PROGRESO ===
    self.batch_progress_frame = ttk.Frame(queue_frame)
    self.batch_progress_frame.pack(fill=tk.X, pady=(10, 0))
    
    self.batch_progress_bar = ttk.Progressbar(
        self.batch_progress_frame, 
        mode='determinate',
        length=200,
        maximum=100
    )
    self.batch_progress_bar.pack(fill=tk.X, pady=(0, 5))
    
    self.batch_status_label = ttk.Label(
        self.batch_progress_frame,
        text="Sin actividad",
        font=("Segoe UI", 9)
    )
    self.batch_status_label.pack(anchor=tk.W)
    # === MODULO: PROGRESO_LOTES (FIN) - WIDGET DE PROGRESO ===

    # === MODULO: QUEUE_TEXT_INTELLIGENCE (INICIO) - PANEL DE INTELIGENCIA ===
    self.queue_intelligence_frame = ttk.LabelFrame(
        queue_frame,
        text=" 🧠 Panel de Inteligencia TEXT-FIRST ",
        padding=10
    )
    self.queue_intelligence_frame.pack(fill=tk.X, pady=(15, 0))

    intel_header = ttk.Frame(self.queue_intelligence_frame)
    intel_header.pack(fill=tk.X, pady=(0, 8))

    ttk.Label(
        intel_header,
        text="📊 Stats",
        font=("Segoe UI", 9, "bold"),
        foreground="#3b82f6"
    ).pack(side=tk.LEFT, padx=(0, 15))

    ttk.Label(
        intel_header,
        text="🔍 Análisis",
        font=("Segoe UI", 9, "bold"),
        foreground="#8b5cf6"
    ).pack(side=tk.LEFT, padx=15)

    ttk.Label(
        intel_header,
        text="⚡ Optimizar",
        font=("Segoe UI", 9, "bold"),
        foreground="#10b981"
    ).pack(side=tk.LEFT, padx=15)

    intel_info_frame = ttk.Frame(self.queue_intelligence_frame)
    intel_info_frame.pack(fill=tk.X)

    self.queue_intel_status = tk.Label(
        intel_info_frame,
        text="💡 Módulos de inteligencia cargados - Use los módulos de app/modules/queue_text/",
        font=("Segoe UI", 8),
        fg="#94a3b8",
        bg="#1e293b"
    )
    self.queue_intel_status.pack(anchor=tk.W, pady=5)

    try:
        from app.services.queue_text_coordinator import get_queue_coordinator
        self._queue_coordinator = get_queue_coordinator()
        self._queue_coordinator.initialize()
        status = self._queue_coordinator.get_status()
        total_modules = status['modules']['prediction'] + status['modules']['orchestration'] + status['modules']['semantic'] + status['modules']['diagnostic']
        self.queue_intel_status.config(text=f"✅ Coordinator inicializado - {total_modules} módulos IA disponibles", fg="#22c55e")
    except Exception as e:
        self.queue_intel_status.config(text=f"⚠️ Coordinator no disponible: {str(e)[:50]}", fg="#f59e0b")

    def _open_queue_intel_panel():
        try:
            from app.modules.queue_text.ui_components.queue_progress import QueueProgressIndicator
            from app.modules.queue_text.ui_components.language_colors import LanguageColorMapper
            from tkinter import messagebox
            messagebox.showinfo("Queue Intelligence", "Panel de inteligencia TEXT-FIRST.\n\nUsa: from app.services.queue_text_coordinator import get_queue_coordinator")
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"No se pudo cargar: {e}")

    ttk.Button(
        self.queue_intelligence_frame,
        text="📈 Ver Stats",
        command=_open_queue_intel_panel
    ).pack(side=tk.LEFT, padx=(0, 5))

    def _run_queue_analysis():
        if hasattr(self, '_queue_coordinator') and self._queue_coordinator:
            items = self._get_queue_items_for_analysis()
            result = self._queue_coordinator.analyze_queue(items)
            from tkinter import messagebox
            messagebox.showinfo("Análisis de Cola", f"Total items: {result['total_items']}\nRiesgo: {result['risk_assessment'].get('risk_score', 0):.2f}\nMódulos: {result['modules_loaded']}")

    ttk.Button(
        self.queue_intelligence_frame,
        text="🧠 Ejecutar Análisis",
        command=_run_queue_analysis
    ).pack(side=tk.LEFT, padx=5)

    ttk.Button(
        self.queue_intelligence_frame,
        text="⚡ Optimizar Cola",
        command=lambda: messagebox.showinfo("Optimizar", "Use los módulos de orquestación para reordenar la cola")
    ).pack(side=tk.LEFT, padx=5)

    # === MODULO: QUEUE_TEXT_INTELLIGENCE (FIN) ===

def _get_queue_items_for_analysis(self):
    """Obtiene los items de la cola para análisis IA."""
    items = []
    try:
        if hasattr(self, 'queue_listbox'):
            for i, item_id in enumerate(self.queue_listbox.curselection()):
                items.append({'id': str(item_id), 'status': 'pending', 'word_count': 1000})
            if not items:
                for i in range(min(10, self.queue_listbox.size())):
                    items.append({'id': str(i), 'status': 'pending', 'word_count': 1000})
    except Exception:
        items = [{'id': str(i), 'status': 'pending', 'word_count': 1000} for i in range(5)]
    return items

    params_frame = ttk.LabelFrame(bottom_container, text=" ⚙️ Configuración de Descarga ", padding=15)
    params_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
    
    ttk.Label(params_frame, text="Opciones de Red:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 10))
    
    self.monitor_var = tk.BooleanVar(value=False)
    cb1 = ttk.Checkbutton(params_frame, text="🔄 Modo Vigilancia (24h)", 
                         variable=self.monitor_var, command=self.toggle_monitor)
    cb1.pack(anchor=tk.W, pady=5)
    ToolTip(cb1, "Monitorear cambios en canales cada 24 horas")
    
    self.optimize_var = tk.BooleanVar(value=False)
    cb2 = ttk.Checkbutton(params_frame, text="⚡ Solo Verificar URL", 
                         variable=self.optimize_var)
    cb2.pack(anchor=tk.W, pady=5)
    ToolTip(cb2, "Si está marcado, SOLO verifica que los canales existen sin descargar subtítulos")
    
    self.secure_mode_var = tk.BooleanVar(value=False)
    cb3 = ttk.Checkbutton(params_frame, text="🛡️ No Sobrescribir Existentes", 
                         variable=self.secure_mode_var)
    cb3.pack(anchor=tk.W, pady=5)
    ToolTip(cb3, "Si un archivo .vtt ya existe, lo omite y no lo re-descarga")
    
    ttk.Separator(params_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=15)
    
    ttk.Label(params_frame, text="🎯 Scoring IA (KDP):", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 10))
    
    self.scoring_enabled_var = tk.BooleanVar(value=False)
    cb_scoring = ttk.Checkbutton(params_frame, text="✅ Habilitar Scoring IA",
                                 variable=self.scoring_enabled_var)
    cb_scoring.pack(anchor=tk.W, pady=5)
    ToolTip(cb_scoring, "Filtrar videos por relevancia KDP antes de descargar")
    
    scoring_frame = ttk.Frame(params_frame)
    scoring_frame.pack(anchor=tk.W, pady=(5, 10))
    
    ttk.Label(scoring_frame, text="Min Score:").pack(side=tk.LEFT, padx=(0, 5))
    self.scoring_min_var = tk.IntVar(value=50)
    scoring_scale = ttk.Scale(scoring_frame, from_=0, to=100, variable=self.scoring_min_var,
                              orient=tk.HORIZONTAL, length=120)
    scoring_scale.pack(side=tk.LEFT, padx=5)
    ttk.Label(scoring_frame, textvariable=self.scoring_min_var, width=3).pack(side=tk.LEFT)
    
    ttk.Separator(params_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
    
    ttk.Label(params_frame, text="Acciones Rápidas:", font=("Segoe UI", 10, "bold")).pack(anchor=tk.W, pady=(0, 10))
    
    ttk.Button(params_frame, text="📂 Ver Descargas", 
              command=lambda: self.open_folder(self.input_dir.get())).pack(fill=tk.X, pady=5)
    
    ttk.Button(params_frame, text="🧹 Limpiar Caché", 
              command=self.clear_ytdlp_cache, style="Warning.TButton").pack(fill=tk.X, pady=5)


def on_drop_urls(self, event):
    """Procesa URLs arrastradas y soltadas en la zona de drop."""
    raw = event.data.strip()
    urls = []
    
    if raw.startswith('{') and raw.endswith('}'):
        raw = raw[1:-1]
    
    for part in raw.split():
        part = part.strip('{}').strip()
        if part and ('youtube.com' in part.lower() or 'youtu.be' in part.lower() or part.startswith('@')):
            urls.append(part)
    
    if not urls:
        if raw.startswith('@') or 'youtube' in raw.lower():
            urls = [raw]
    
    if urls:
        self.url_var.set(urls[0])
        for u in urls[1:]:
            if u not in self.download_queue:
                self.download_queue.append(u)
        self.update_queue_ui()
        self.save_config()
        ToastNotification.show(self.root, f"📥 {len(urls)} URL(s) recibida(s)", "success")
    else:
        ToastNotification.show(self.root, "⚠️ No se detectaron URLs de YouTube", "warning")


def update_channel_combo(self):
    """Actualiza la lista desplegable con los canales guardados."""
    if hasattr(self, 'db_manager') and self.db_manager:
        channels = self.db_manager.get_all_channels(active_only=False)
        names = [c.get('channel_name') or c.get('channel_url', '') for c in channels]
    else:
        names = [c.get('name') or c.get('url', '') for c in getattr(self, 'channels', [])]
    if hasattr(self, 'url_combo'):
        self.url_combo['values'] = names


def add_to_queue(self):
    """Añade URL a la cola con validación inteligente del Pre-Ing Gateway."""
    url = self.url_var.get().strip()
    if not url or url == "Sin canales guardados" or url.startswith(" ✨"):
        return
    
    from app.core.utils import normalize_youtube_url
    norm_url = normalize_youtube_url(url)
    queue_normalized = [normalize_youtube_url(q) for q in self.download_queue]
    
    if norm_url in queue_normalized:
        messagebox.showwarning("Advertencia", "URL ya existente en la cola.")
        return
    
    gateway_result = None
    use_smart_gateway = getattr(self, 'enable_smart_gateway', False)
    
    if use_smart_gateway:
        try:
            from app.pre_ingesta.gateway import get_gateway, IngestaResult
            gateway = get_gateway()
            gateway_result = gateway.process(url, source="gui", use_ai=True)
            
            if not gateway_result.success:
                if gateway_result.item and gateway_result.item.state.value == "duplicado":
                    messagebox.showwarning("Duplicado", gateway_result.message)
                    return
                elif gateway_result.item and gateway_result.item.state.value == "bloqueado":
                    messagebox.showwarning("Bloqueado", f"Contenido no aprobado: {gateway_result.message}")
                    return
                else:
                    messagebox.showwarning("Validación", gateway_result.message)
        except Exception as e:
            self.log(f"[WARN] Gateway no disponible: {e}", "warning")
    
    self.download_queue.append(url)
    self.update_queue_ui()
    self.save_config()
    self.url_var.set("")
    self.log(f"[+] Añadido a la cola: {url}")
    
    if gateway_result and gateway_result.item:
        score_info = f" | Relevancia: {gateway_result.item.relevance_score:.1f}/10"
        category_info = f" | Categoría: {gateway_result.item.category or 'N/A'}"
        self.log(f"[AI] Score: {score_info}{category_info}")


def remove_from_queue(self):
    selection = self.queue_listbox.curselection()
    if selection:
        idx = selection[0]
        val = self.queue_listbox.get(idx)
        if " ✨" in val: return
        url = self.download_queue.pop(idx)
        self.update_queue_ui()
        self.save_config()
        self.log(f"[-] Eliminado de la cola: {url}")


def clear_queue(self):
    if not self.download_queue: return
    self._show_enhanced_clear_dialog()


# ============================================================================
# NUEVOS MÉTODOS v3.4.8 - Gestión Inteligente de Cola
# ============================================================================

def undo_last_action(self):
    """Deshace la última acción de eliminación."""
    try:
        from app.modules.queue_management import get_undo_redo_manager
        manager = get_undo_redo_manager()
        action = manager.undo()

        if action:
            self.download_queue.append(action.video_data)
            self._refresh_queue_listbox()
            self._update_button_states()
            self.log(f"↩️ Deshacer: {action.action_type} - {action.video_id}")
    except Exception as e:
        self.log(f"Error al deshacer: {e}")

def redo_last_action(self):
    """Rehace la última acción deshecha."""
    try:
        from app.modules.queue_management import get_undo_redo_manager
        manager = get_undo_redo_manager()
        action = manager.redo()

        if action:
            self.download_queue = [item for item in self.download_queue
                                   if item.get("url") != action.video_data.get("url")]
            self._refresh_queue_listbox()
            self._update_button_states()
            self.log(f"↪️ Rehacer: {action.action_type} - {action.video_id}")
    except Exception as e:
        self.log(f"Error al rehacer: {e}")

def show_recycle_bin(self):
    """Muestra la papelera de reciclaje."""
    try:
        from app.modules.queue_management import get_recycle_bin_manager
        from datetime import datetime

        bin_manager = get_recycle_bin_manager()
        items = bin_manager.get_all_items()

        dialog = tk.Toplevel(self.root)
        dialog.title("🗑️ Papelera de Reciclaje")
        dialog.geometry("700x500")
        dialog.transient(self.root)

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="🗑️ ELEMENTOS EN LA PAPELERA",
                  font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))

        stats = bin_manager.get_stats()
        ttk.Label(main_frame, text=f"Activos: {stats['active_items']} | Expirados: {stats['expired_items']} | "
                                   f"Expiración: {stats['expiration_hours']}h").pack()

        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ("video_id", "deleted_at", "expires_in", "reason")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        tree.heading("video_id", text="Video ID")
        tree.heading("deleted_at", text="Eliminado")
        tree.heading("expires_in", text="Expira en")
        tree.heading("reason", text="Motivo")

        for item in items:
            tree.insert("", tk.END, values=(
                item.get("video_id", "N/A"),
                item.get("deleted_at", "N/A")[:19],
                item.get("time_remaining", "N/A")[:15],
                "Eliminado"
            ))

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview).pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)

        def restore_selected():
            selection = tree.selection()
            if selection:
                item_id = tree.item(selection[0])["values"][0]
                from app.modules.queue_management import get_recycle_bin_manager
                rb = get_recycle_bin_manager()
                restored = rb.restore(item_id)
                if restored:
                    self.download_queue.append(restored)
                    self._refresh_queue_listbox()
                    tree.delete(selection[0])
                    self.log(f"✅ Restaurado: {item_id}")

        ttk.Button(btn_frame, text="✅ Restaurar Seleccionado", command=restore_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="❌ Cerrar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    except Exception as e:
        self.log(f"Error mostrando papelera: {e}")

def show_smart_clean_suggestions(self):
    """Muestra sugerencias IA de limpieza inteligente."""
    try:
        from app.modules.ai_removal import get_smart_remove_suggester

        if not self.download_queue:
            self.log("La cola está vacía")
            return

        suggester = get_smart_remove_suggester()
        result = suggester.analyze(self.download_queue)

        suggestions = result.metadata.get("suggestions", [])
        total_savings = result.metadata.get("total_savings_mb", 0)

        dialog = tk.Toplevel(self.root)
        dialog.title("✨ Sugerencias de Limpieza IA")
        dialog.geometry("700x500")
        dialog.transient(self.root)

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="✨ SUGERENCIAS DE LIMPIEZA INTELIGENTE",
                  font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))

        fallback_note = ""
        if result.metadata.get("fallback"):
            fallback_note = " (modo heurístico)"
        ttk.Label(main_frame, text=f"Encontrados: {len(suggestions)} | Ahorro estimado: {total_savings} MB{fallback_note}",
                  foreground="green").pack()

        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ("title", "reason", "priority", "savings")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        tree.heading("title", text="Título")
        tree.heading("reason", text="Razón")
        tree.heading("priority", text="Prioridad")
        tree.heading("savings", text="Ahorro (MB)")

        for s in suggestions:
            tree.insert("", tk.END, values=(
                s.get("title", "N/A")[:40],
                s.get("reason", "N/A")[:30],
                s.get("priority", "low"),
                s.get("savings_mb", 0)
            ))

        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview).pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="❌ Cerrar", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

    except Exception as e:
        self.log(f"Error en sugerencias IA: {e}")

def show_queue_stats(self):
    """Muestra estadísticas de la cola."""
    try:
        from app.modules.queue_management import get_undo_redo_manager, get_dynamic_priority_controller

        undo_mgr = get_undo_redo_manager()
        priority_ctrl = get_dynamic_priority_controller()

        dialog = tk.Toplevel(self.root)
        dialog.title("📈 Estadísticas de la Cola")
        dialog.geometry("500x400")
        dialog.transient(self.root)

        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="📈 ESTADÍSTICAS DE LA COLA",
                  font=("Segoe UI", 12, "bold")).pack(pady=(0, 15))

        undo_stats = undo_mgr.get_stats()
        priority_stats = priority_ctrl.get_stats()

        stats_frame = ttk.LabelFrame(main_frame, text="📊 Deshacer/Rehacer", padding=10)
        stats_frame.pack(fill=tk.X, pady=5)
        ttk.Label(stats_frame, text=f"Acciones disponibles para deshacer: {undo_stats['undo_count']}").pack(anchor=tk.W)
        ttk.Label(stats_frame, text=f"Acciones disponibles para rehacer: {undo_stats['redo_count']}").pack(anchor=tk.W)
        ttk.Label(stats_frame, text=f"Tamaño máximo del stack: {undo_stats['max_stack_size']}").pack(anchor=tk.W)

        queue_stats_frame = ttk.LabelFrame(main_frame, text="📦 Estado de la Cola", padding=10)
        queue_stats_frame.pack(fill=tk.X, pady=5)
        ttk.Label(queue_stats_frame, text=f"Total de elementos: {len(self.download_queue)}").pack(anchor=tk.W)

        status_counts = {}
        for item in self.download_queue:
            status = item.get("status", "unknown")
            status_counts[status] = status_counts.get(status, 0) + 1
        for status, count in status_counts.items():
            ttk.Label(queue_stats_frame, text=f"  {status}: {count}").pack(anchor=tk.W)

        ttk.Button(main_frame, text="Cerrar", command=dialog.destroy).pack(pady=15)

    except Exception as e:
        self.log(f"Error mostrando estadísticas: {e}")


def _show_enhanced_clear_dialog(self):
        """Modal de vaciado mejorado con opciones inteligentes."""
        if not hasattr(self, '_queue_intelligence'):
            self._queue_intelligence = QueueIntelligence()
         
        if not hasattr(self, '_queue_ai_orchestrator'):
            from app.modules.ai_analysis.queue_ai_orchestrator import create_queue_ai_orchestrator
            self._queue_ai_orchestrator = create_queue_ai_orchestrator()
         
        qi = self._queue_intelligence
        qai = self._queue_ai_orchestrator
         
        items = self._convert_queue_to_queue_items()
        analysis = qi.analyze_queue(items)
         
        # Get AI analysis if available
        ai_analysis = None
        if qai.is_available():
            try:
                # Convert items to format expected by AI orchestrator
                ai_items = []
                metadata_map = {}
                for item in items:
                    ai_items.append(item.url)  # Simple format for now
                    metadata_map[item.url] = {
                        'title': item.title,
                        'description': getattr(item, 'description', ''),
                        'duration': item.duration_seconds,
                        'category': getattr(item, 'category', ''),
                        'channel': item.channel
                    }
                  
                ai_analysis = qai.analyze_queue_before_clear(ai_items, metadata_map)
            except Exception as e:
                self.log(f"Error in AI analysis: {e}")
                ai_analysis = None
        
        dialog = tk.Toplevel(self.root)
        dialog.title("🔥 Vaciar Cola de Descargas")
        dialog.geometry("600x700")
        dialog.transient(self.root)
        dialog.grab_set()
         
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
         
        main_frame = ttk.Frame(dialog, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
         
        ttk.Label(main_frame, text="🧹 VACIADO INTELIGENTE DE COLA",
                  font=("Segoe UI", 14, "bold")).pack(pady=(0, 10))
         
        summary_frame = ttk.LabelFrame(main_frame, text="📊 Resumen de la Cola", padding=10)
        summary_frame.pack(fill=tk.X, pady=(0, 10))
         
        total = analysis.get("total", 0)
        failed = analysis.get("failed_count", 0)
        pending = analysis.get("pending_count", 0)
        completed = analysis.get("completed_count", 0)
        protected = analysis.get("protected_count", 0)
        size_mb = analysis.get("total_size_mb", 0)
         
        summary_text = f"Total: {total} items | Fallidos: {failed} | Pendientes: {pending} | Completados: {completed} | Protegidos: {protected}"
        ttk.Label(summary_frame, text=summary_text).pack()
         
        impact_frame = ttk.LabelFrame(main_frame, text="💾 Impacto Estimado", padding=10)
        impact_frame.pack(fill=tk.X, pady=(0, 10))
         
        estimated_mb = size_mb * 0.7
        estimated_min = (estimated_mb * 0.5) / 60
        impact_text = f"Espacio a liberar: ~{estimated_mb:.1f} MB ({estimated_mb/1024:.2f} GB) | Tiempo de procesamiento: ~{estimated_min:.1f} min"
        ttk.Label(impact_frame, text=impact_text, foreground="blue").pack()
         
        # AI Analysis Frame
        if ai_analysis:
            ai_frame = ttk.LabelFrame(main_frame, text="🤖 Análisis IA", padding=10)
            ai_frame.pack(fill=tk.X, pady=(0, 10))
            
            # Display AI analysis results
            ai_text_parts = []
            
            if ai_analysis.critical_content_warning:
                ai_text_parts.append(f"⚠️ {ai_analysis.critical_content_warning}")
            
            if ai_analysis.impulsive_warning:
                ai_text_parts.append(f"🚨 {ai_analysis.impulsive_warning}")
            
            if ai_analysis.smart_retention_suggestions:
                ai_text_parts.append(f"💡 Retención sugerida: {', '.join(ai_analysis.smart_retention_suggestions[:2])}")
            
            if ai_analysis.recommended_to_keep:
                ai_text_parts.append(f"✅ Mantener: {len(ai_analysis.recommended_to_keep)} items")
            
            if ai_analysis.redundancy_warnings:
                ai_text_parts.append(f"🔁 Redundancia: {len(ai_analysis.redundancy_warnings)} avisos")
            
            if ai_text_parts:
                ai_text = " | ".join(ai_text_parts)
                ttk.Label(ai_frame, text=ai_text, foreground="purple", font=("Segoe UI", 9)).pack(anchor=tk.W)
            else:
                ttk.Label(ai_frame, text="Análisis IA completado - no se encontraron alertas", foreground="green").pack(anchor=tk.W)
        else:
            # Show placeholder when AI not available
            ai_frame = ttk.LabelFrame(main_frame, text="🤖 Análisis IA", padding=10)
            ai_frame.pack(fill=tk.X, pady=(0, 10))
            ttk.Label(ai_frame, text="Análisis IA no disponible (offline o módulos no cargados)", foreground="gray").pack(anchor=tk.W)
        
        filter_frame = ttk.LabelFrame(main_frame, text="🎯 Seleccionar qué vaciar", padding=10)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
         
        strategy_var = tk.StringVar(value="all")
         
        ttk.Radiobutton(filter_frame, text=f"Todo ({total} items)", variable=strategy_var, value="all").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(filter_frame, text=f"Solo fallidos ({failed} items)", variable=strategy_var, value="failed_only").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(filter_frame, text=f"Solo pendientes ({pending} items)", variable=strategy_var, value="pending_only").pack(anchor=tk.W, pady=2)
        ttk.Radiobutton(filter_frame, text=f"Solo completados ({completed} items)", variable=strategy_var, value="completed_only").pack(anchor=tk.W, pady=2)
         
        percent_frame = ttk.Frame(filter_frame)
        percent_frame.pack(fill=tk.X, pady=5)
        ttk.Radiobutton(percent_frame, text="Más antiguos ", variable=strategy_var, value="oldest").pack(side=tk.LEFT)
        self._clear_percent_var = tk.StringVar(value="50")
        percent_combo = ttk.Combobox(percent_frame, textvariable=self._clear_percent_var, values=["50", "75"], width=5, state="readonly")
        percent_combo.pack(side=tk.LEFT)
        ttk.Label(percent_frame, text="%").pack(side=tk.LEFT)
         
        protect_frame = ttk.LabelFrame(main_frame, text="⭐ Protección", padding=10)
        protect_frame.pack(fill=tk.X, pady=(0, 10))
         
        protect_marked_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(protect_frame, text="Proteger items marcados como importantes", variable=protect_marked_var).pack(anchor=tk.W)
         
        protect_enriched_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(protect_frame, text="Proteger items con metadata enriquecida", variable=protect_enriched_var).pack(anchor=tk.W)
         
        if protected > 0:
            ttk.Label(protect_frame, text=f"⚠️ {protected} items protegidos actualmente", foreground="orange").pack(anchor=tk.W, pady=(5, 0))
         
        options_frame = ttk.LabelFrame(main_frame, text="⚙️ Opciones Adicionales", padding=10)
        options_frame.pack(fill=tk.X, pady=(0, 10))
         
        snapshot_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="📸 Generar Snapshot (backup JSON)", variable=snapshot_var).pack(anchor=tk.W)
         
        export_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="📊 Exportar CSV antes de vaciar", variable=export_var).pack(anchor=tk.W)
         
        audit_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="📋 Registro de auditoría", variable=audit_var).pack(anchor=tk.W)
         
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
         
        def execute_clear():
            strategy_map = {
                "all": ClearStrategy.ALL,
                "failed_only": ClearStrategy.FAILED_ONLY,
                "pending_only": ClearStrategy.PENDING_ONLY,
                "completed_only": ClearStrategy.COMPLETED_ONLY,
                "oldest": ClearStrategy.OLDEST_50 if self._clear_percent_var.get() == "50" else ClearStrategy.OLDEST_75
            }
             
            strategy = strategy_map.get(strategy_var.get(), ClearStrategy.ALL)
             
            options = {
                "protect_marked": protect_marked_var.get(),
                "protect_enriched": protect_enriched_var.get(),
                "generate_snapshot": snapshot_var.get(),
                "export_csv": export_var.get(),
                "log_audit": audit_var.get(),
                "enable_undo": True
            }
             
            result = qi.clear_queue(items, strategy, options)
             
            if result.success:
                self.download_queue = []
                self.update_queue_ui()
                self.save_config()
                 
                msg = f"✅ Cola vaciada: {result.cleared_count} items eliminados"
                if result.protected_count > 0:
                    msg += f", {result.protected_count} protegidos"
                if result.snapshot_path:
                    msg += f"\n📸 Snapshot: {result.snapshot_path}"
                if result.export_path:
                    msg += f"\n📊 Exportado: {result.export_path}"
                 
                self.log(f"[!] {msg}")
                ToastNotification.show(self.root, msg, "success")
                 
                self._show_undo_button(qi)
            else:
                messagebox.showerror("Error", f"Error al vaciar cola: {result.error_message}")
             
            dialog.destroy()
         
        ttk.Button(btn_frame, text="❌ Cancelar", command=dialog.destroy).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="🔥 Vaciar Ahora", command=execute_clear, style="Danger.TButton").pack(side=tk.RIGHT, padx=5)


def _convert_queue_to_queue_items(self):
    """Convierte la cola actual a objetos QueueItem."""
    items = []
    for url in self.download_queue:
        item = QueueItem(url=url, status=QueueItemStatus.PENDING)
        if hasattr(self, 'queue_item_metadata'):
            meta = self.queue_item_metadata.get(url, {})
            item.title = meta.get('title', '')
            item.channel = meta.get('channel', '')
            item.duration_seconds = meta.get('duration', 0)
            item.file_size_mb = meta.get('size_mb', 0)
            item.is_protected = meta.get('is_protected', False)
            item.metadata_enriched = meta.get('has_metadata', False)
        items.append(item)
    return items


def _show_undo_button(self, qi):
    """Muestra botón de undo después de vaciar."""
    trash_status = qi.get_trash_status()
    
    if trash_status.get('has_items') and not trash_status.get('is_expired'):
        remaining = int(trash_status.get('remaining_seconds', 0))
        
        undo_dialog = tk.Toplevel(self.root)
        undo_dialog.title("♻️ Recuperar")
        undo_dialog.geometry("350x120")
        undo_dialog.transient(self.root)
        
        x = (undo_dialog.winfo_screenwidth() // 2) - (undo_dialog.winfo_width() // 2)
        y = (undo_dialog.winfo_screenheight() // 2) - (undo_dialog.winfo_height() // 2)
        undo_dialog.geometry(f"+{x}+{y}")
        
        frame = ttk.Frame(undo_dialog, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"¿Te arrepientes? Tienes {remaining}s para recuperar.",
                  font=("Segoe UI", 10)).pack(pady=(0, 10))
        
        def restore_and_close():
            restored = qi.undo_last_clear()
            if restored:
                for item in restored:
                    if hasattr(item, 'url'):
                        self.download_queue.append(item.url)
                self.update_queue_ui()
                self.save_config()
                self.log("[♻️] Items restaurados de la papelera")
                ToastNotification.show(self.root, f"✅ {len(restored)} items restaurados", "success")
            undo_dialog.destroy()
        
        def dismiss():
            undo_dialog.destroy()
        
        ttk.Button(frame, text="♻️ Restaurar", command=restore_and_close).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame, text="Descartar", command=dismiss).pack(side=tk.LEFT, padx=5)
        
        def auto_close():
            undo_dialog.destroy()
        
        self.root.after(remaining * 1000 + 1000, auto_close)


def update_queue_ui(self):
    """Actualiza la lista visual de la cola de descargas de forma segura."""
    def update():
        self.queue_listbox.delete(0, tk.END)
        if not self.download_queue:
            self.queue_listbox.insert(tk.END, " ✨ La cola está vacía. ¡Añade algo arriba!")
            if hasattr(self, 'queue_count_label'):
                self.queue_count_label.config(text="0 items")
        else:
            for i, url in enumerate(self.download_queue, 1):
                self.queue_listbox.insert(tk.END, f" {i}. {url}")
            if hasattr(self, 'queue_count_label'):
                count = len(self.download_queue)
                self.queue_count_label.config(text=f"{count} item{'s' if count != 1 else ''}")

        if hasattr(self, 'btn_undo') and hasattr(self, 'btn_redo'):
            try:
                from app.modules.queue_management import get_undo_redo_manager
                mgr = get_undo_redo_manager()
                self.btn_undo.config(state='normal' if mgr.can_undo() else 'disabled')
                self.btn_redo.config(state='normal' if mgr.can_redo() else 'disabled')
            except:
                pass
    self.root.after(0, update)


def start_download(self):
    raw_input = self.url_var.get().strip()
    
    if raw_input.startswith("@"):
        url = f"https://www.youtube.com/{raw_input}"
    else:
        url = raw_input

    if not url or not hasattr(self, 'validate_url_regex') or not self.validate_url_regex(url):
        messagebox.showwarning("Error", "Por favor ingresa una URL válida de YouTube (Video, Playlist o @Canal).")
        return
        
    try:
        _, _, free = shutil.disk_usage(self.input_dir.get())
        if free < 200 * 1024 * 1024:
            messagebox.showerror("Error de Espacio", "Espacio en disco insuficiente (<200MB).")
            return
    except:
        pass

    self.status_var.set("Descargando...")
    self.progress_var.set(10)
    
    self.save_session_state(url, "downloading")

    def log_to_gui(message, level='info'):
        if level == 'error': self.logger.error(message)
        else: self.logger.info(message)

    def update_progress(value):
        self.root.after(0, lambda: self.progress_var.set(value))

    download_service = DownloadService(
        input_dir=self.input_dir.get(),
        optimize=self.optimize_var.get(),
        secure_mode=self.secure_mode_var.get(),
        ffmpeg_location=os.path.join(self.base_dir, 'bin'),
        progress_callback=update_progress,
        log_callback=log_to_gui,
        db_manager=getattr(self, 'db_manager', None)
    )
    
    if self.scoring_enabled_var.get():
        download_service.enable_scoring(
            min_score=self.scoring_min_var.get(),
            db_manager=getattr(self, 'db_manager', None)
        )

    def run_dl():
        success, msg = download_service.perform_download(url)
        self.root.after(0, lambda: self.clear_session_state())
        self.root.after(0, lambda: self.status_var.set("Listo"))
        self.root.after(0, lambda: self.progress_var.set(0))
        
        if success:
            self.root.after(0, self.refresh_file_list)
            if self.monitor_var.get():
                if hasattr(self, '_monitor_timer_id'):
                    self.root.after_cancel(self._monitor_timer_id)
                self._monitor_timer_id = self.root.after(86400000, self.start_download)
            else:
                self.root.after(0, lambda: messagebox.showinfo("Éxito", "Descarga completada."))
        else:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Hubo un error en la descarga:\n{msg}"))

    threading.Thread(target=run_dl, daemon=True).start()


def toggle_pause_queue(self):
    if not self.queue_running: return
    self.queue_paused = not self.queue_paused
    if self.queue_paused:
        self.btn_pause_queue.config(text="▶️ Reanudar")
        self.status_var.set("Cola PAUSADA (esperando fin de descarga actual...)")
        # Activate pause control when pausing
        if hasattr(self, 'download_service') and self.download_service:
            self.download_service.enable_pause_control()
            # Close all active connections atomically
            if self.download_service._connection_closer:
                closed_count = self.download_service._connection_closer.close_all_connections()
                if self.log_callback:
                    self.log_callback(f"   🔒 {len(closed_count)} conexiones cerradas atómicamente")
    else:
        self.btn_pause_queue.config(text="⏸️ Pausar")
        self.status_var.set("Reanudando cola...")


def start_queue_download(self):
    if not self.download_queue:
        messagebox.showinfo("Cola vacía", "La cola está vacía.")
        return
    
    if self.queue_running: return

    urls = list(self.download_queue)
    for i, u in enumerate(urls):
        if u.startswith("@"):
            urls[i] = f"https://www.youtube.com/{u}"

    self.queue_running = True
    self.queue_paused = False
    self.status_var.set("Procesando cola inteligente...")
    
    self.btn_start_queue.config(state='disabled')
    self.btn_pause_queue.config(state='normal', text="⏸️ Pausar")
    self.btn_remove_queue.config(state='disabled')
    self.btn_clear_queue.config(state='disabled')
    
    def log_to_gui(message, level='info'):
        if level == 'error': self.logger.error(message)
        else: self.logger.info(message)

    def update_progress(value):
        self.root.after(0, lambda: self.progress_var.set(value))

    # === MODULO: PROGRESO_LOTES (INICIO) - CALLBACK ===
    def on_batch_progress(stats):
        """Callback para actualizar progreso del lote en la UI."""
        current = stats.get("current", 0)
        total = stats.get("total", 1)
        new_count = stats.get("new", 0)
        existing = stats.get("existing", 0)
        no_subs = stats.get("no_subs", 0)
        errors = stats.get("errors", 0)
        status = stats.get("status", "")
        detail = stats.get("detail", "")
        
        pct = (current / total * 100) if total > 0 else 0
        
        status_text = f"Videos: {current}/{total} | Nuevos: {new_count} | Existentes: {existing}"
        if status == "discovering":
            status_text = f"🔍 {detail}"
        elif status == "downloading":
            status_text = f"⏳ {detail} - {status_text}"
        elif status == "completed":
            status_text = f"✅ Completado: {new_count} nuevos, {existing} existentes, {no_subs} sin subs, {errors} errores"
        
        def update_ui():
            self.batch_progress_bar['value'] = pct
            self.batch_status_label.config(text=status_text)
        
        self.root.after(0, update_ui)
    # === MODULO: PROGRESO_LOTES (FIN) - CALLBACK ===
    
    download_service = DownloadService(
        input_dir=self.input_dir.get(),
        optimize=self.optimize_var.get(),
        secure_mode=self.secure_mode_var.get(),
        ffmpeg_location=os.path.join(self.base_dir, 'bin'),
        progress_callback=update_progress,
        log_callback=log_to_gui,
        batch_progress_callback=on_batch_progress,
        db_manager=getattr(self, 'db_manager', None)
    )
    
    if self.scoring_enabled_var.get():
        download_service.enable_scoring(
            min_score=self.scoring_min_var.get(),
            db_manager=getattr(self, 'db_manager', None)
        )

    # === MODULO: PROGRESO_LOTES (INICIO) - RUN_QUEUE ===
    def run_queue():
        total = len(urls)
        success_count = 0
        failed_urls = []
        
        for i, url in enumerate(urls):
            while self.queue_paused and self.queue_running:
                time.sleep(0.5)
            
            if not self.queue_running:
                failed_urls.extend(urls[i:])
                break
            
            self.root.after(0, lambda idx=i: self.status_var.set(f"Descargando {idx+1}/{total}..."))
            self.root.after(0, lambda idx=i: self.queue_listbox.selection_clear(0, tk.END))
            self.root.after(0, lambda idx=i: self.queue_listbox.selection_set(idx))
            self.root.after(0, lambda idx=i: self.queue_listbox.see(idx))
            
            if download_service.perform_download(url)[0]:
                success_count += 1
            else:
                failed_urls.append(url)
        
        def finish():
            self.status_var.set("Cola finalizada")
            self.progress_var.set(0)
            self.batch_progress_bar['value'] = 0
            self.batch_status_label.config(text="Cola finalizada")
            self.queue_running = False
            self.download_queue = list(failed_urls)
            self.update_queue_ui()
            self.save_config()
            self.btn_start_queue.config(state='normal')
            self.btn_pause_queue.config(state='disabled', text="⏸️ Pausar")
            self.btn_remove_queue.config(state='normal')
            self.btn_clear_queue.config(state='normal')
            messagebox.showinfo("Cola Finalizada", f"Se procesaron {total} enlaces.\nExitosos: {success_count}\nFallidos: {len(failed_urls)}")
        
        self.root.after(0, finish)

    threading.Thread(target=run_queue, daemon=True).start()
    # === MODULO: PROGRESO_LOTES (FIN) - RUN_QUEUE ===


def paste_from_clipboard(self):
    """Pega el contenido del portapapeles en el campo de URL."""
    try:
        content = self.root.clipboard_get()
        if content and isinstance(content, str):
            self.url_var.set(content.strip())
            ToastNotification.show(self.root, "📋 URL pegada con éxito", "success")
    except Exception:
        pass


def verify_url_quick(self):
    """Módulo 1: Verifica disponibilidad y CC del video."""
    url = self.url_var.get().strip()
    if not url:
        ToastNotification.show(self.root, "⚠️ Ingresa una URL primero", "warning")
        return
    
    if url.startswith("@"):
        url = f"https://www.youtube.com/{url}"
    
    self.status_var.set("Verificando URL...")
    
    def run_verification():
        try:
            from app.core.pre_download_validator import get_pre_download_validator
            validator = get_pre_download_validator(timeout=10)
            
            video_data = {"url": url, "webpage_url": url}
            results = validator.validate_all(video_data, check_availability=True, user_country="unknown")
            
            cc_result = None
            avail_result = None
            geo_result = None
            license_result = None
            
            for r in results:
                if r.validation_type == "availability":
                    avail_result = r
                elif r.validation_type == "geo_restriction":
                    geo_result = r
                elif r.validation_type == "license":
                    license_result = r
            
            def update_ui():
                self.status_var.set("Listo")
                
                if avail_result and not avail_result.is_valid:
                    self.cc_indicator_var.set("❌ No disponible")
                    self.cc_indicator_label.config(foreground="#ef4444")
                    messagebox.showwarning("No Disponible", avail_result.message)
                    return
                
                if geo_result and not geo_result.is_valid:
                    self.cc_indicator_var.set("🌍 Restringido")
                    self.cc_indicator_label.config(foreground="#f59e0b")
                    messagebox.showwarning("Restringido", geo_result.message)
                    return
                
                is_cc = license_result and license_result.details and license_result.details.get("is_cc", False)
                
                if is_cc:
                    self.cc_indicator_var.set("✅ CC Disponible")
                    self.cc_indicator_label.config(foreground="#22c55e")
                else:
                    self.cc_indicator_var.set("📄 Std")
                    self.cc_indicator_label.config(foreground="#94a3b8")
                
                msg = f"✅ URL válida\n"
                msg += f"Licencia: {license_result.message if license_result else 'N/A'}"
                if is_cc:
                    msg += "\n🎯 Apto para KDP (Creative Commons)"
                ToastNotification.show(self.root, msg, "success")
            
            self.root.after(0, update_ui)
            
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set("Error"))
            self.root.after(0, lambda: self.cc_indicator_var.set("⚠️ Error"))
            self.root.after(0, lambda: self.cc_indicator_label.config(foreground="#f59e0b"))
            self.log(f"[ERROR] Verificación URL: {e}", "error")
    
    threading.Thread(target=run_verification, daemon=True).start()


def show_channel_preview(self):
    """Módulo 5: Preview rápido del canal (modal)."""
    url = self.url_var.get().strip()
    if not url:
        ToastNotification.show(self.root, "⚠️ Ingresa una URL de canal (@canal o URL)", "warning")
        return
    
    if not url.startswith("@") and "youtube.com" not in url.lower():
        messagebox.showwarning("URL inválida", "Ingresa un @canal o URL de YouTube")
        return
    
    channel_id = url.replace("@", "").strip()
    if "youtube.com" in url.lower():
        if "/channel/" in url:
            channel_id = url.split("/channel/")[-1].split("/")[0]
        elif "/@" in url:
            channel_id = url.split("/@")[-1].split("/")[0]
    
    dialog = tk.Toplevel(self.root)
    dialog.title(f"📊 Preview: @{channel_id}")
    dialog.geometry("500x400")
    dialog.transient(self.root)
    dialog.grab_set()
    
    main_frame = ttk.Frame(dialog, padding=20)
    main_frame.pack(fill=tk.BOTH, expand=True)
    
    ttk.Label(main_frame, text=f"Cargando info de @{channel_id}...", 
              font=("Segoe UI", 11)).pack(pady=20)
    
    progress = ttk.Progressbar(main_frame, mode='indeterminate', length=300)
    progress.pack(pady=10)
    progress.start(10)
    
    def load_channel_info():
        try:
            channel_info = {"name": f"@{channel_id}", "videos": 0, "subscribers": "N/A", "last_video": "N/A"}
            
            if hasattr(self, 'db_manager') and self.db_manager:
                videos = self.db_manager.search_videos(f"%{channel_id}%")
                channel_info["videos"] = len(videos) if videos else 0
                
                channels = self.db_manager.get_all_channels(active_only=False)
                for c in channels:
                    if channel_id in (c.get('channel_url', '') or ''):
                        channel_info["name"] = c.get('channel_name', channel_id)
                        break
            
            def update_ui():
                progress.stop()
                progress.pack_forget()
                
                for w in main_frame.winfo_children():
                    w.destroy()
                
                ttk.Label(main_frame, text=f"📺 {channel_info['name']}", 
                         font=("Segoe UI", 14, "bold")).pack(pady=(0, 15))
                
                info_frame = ttk.LabelFrame(main_frame, text=" 📈 Estadísticas ", padding=15)
                info_frame.pack(fill=tk.BOTH, expand=True, pady=10)
                
                ttk.Label(info_frame, text=f"Videos en BD: {channel_info['videos']}", 
                         font=("Segoe UI", 10)).pack(anchor=tk.W, pady=5)
                ttk.Label(info_frame, text=f"Suscriptores: {channel_info['subscribers']}", 
                         font=("Segoe UI", 10)).pack(anchor=tk.W, pady=5)
                ttk.Label(info_frame, text=f"Último video: {channel_info['last_video']}", 
                         font=("Segoe UI", 10)).pack(anchor=tk.W, pady=5)
                
                btn_frame = ttk.Frame(main_frame)
                btn_frame.pack(pady=15)
                ttk.Button(btn_frame, text="Cerrar", command=dialog.destroy).pack()
            
            dialog.after(0, update_ui)
            
        except Exception as e:
            dialog.after(0, lambda: [progress.stop(), messagebox.showerror("Error", str(e))])
    
    threading.Thread(target=load_channel_info, daemon=True).start()


def get_channel_stats(self, url: str) -> dict:
    """Módulo 6: Obtiene stats del canal para tooltips."""
    stats = {"videos": 0, "processed": 0, "pending": 0, "last_update": "Nunca"}
    
    try:
        if hasattr(self, 'db_manager') and self.db_manager:
            channel_id = url.replace("@", "").strip()
            videos = self.db_manager.search_videos(f"%{channel_id}%")
            if videos:
                stats["videos"] = len(videos)
                stats["processed"] = sum(1 for v in videos if v.get("processed", False))
                stats["pending"] = stats["videos"] - stats["processed"]
                
                dates = [v.get("created_at") for v in videos if v.get("created_at")]
                if dates:
                    stats["last_update"] = max(dates)
    except:
        pass
    
    return stats


def manage_channels(self):
    """Ventana para gestionar canales guardados."""
    win = tk.Toplevel(self.root)
    win.title("Gestor de Canales Pro")
    win.geometry("800x600")
    
    toolbar = ttk.Frame(win, padding=5)
    toolbar.pack(fill=tk.X)
    
    search_var = tk.StringVar()
    ttk.Entry(toolbar, textvariable=search_var).pack(side=tk.LEFT, padx=5)
    
    if hasattr(self, 'db_manager') and self.db_manager:
        channels = self.db_manager.get_all_channels(active_only=False)
        categories = sorted(list(set(c.get("category", "General") for c in channels)))
    else:
        categories = sorted(list(set(c.get("category", "General") for c in getattr(self, 'channels', []))))
    
    cat_filter_var = tk.StringVar(value="Todas")
    cat_combo = ttk.Combobox(toolbar, textvariable=cat_filter_var, values=["Todas"] + categories, state="readonly", width=15)
    cat_combo.pack(side=tk.LEFT, padx=5)

    list_frame = ttk.Frame(win, padding=5)
    list_frame.pack(fill=tk.BOTH, expand=True)
    
    columns = ("name", "url", "category", "active", "last_checked")
    tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="extended")
    for col in columns: tree.heading(col, text=col.replace("_", " ").title())
    tree.column("name", width=200)
    tree.column("url", width=250)
    tree.column("category", width=100)
    tree.column("active", width=80)
    tree.column("last_checked", width=120)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    def refresh_list():
        tree.delete(*tree.get_children())
        if hasattr(self, 'db_manager') and self.db_manager:
            channels = self.db_manager.get_all_channels(active_only=False)
        else:
            channels = getattr(self, 'channels', [])
        
        for c in channels:
            name = c.get('channel_name') or c.get('name', '')
            url = c.get('channel_url') or c.get('url', '')
            active = c.get('active', True)
            if search_var.get().lower() in name.lower() or search_var.get().lower() in url.lower():
                if cat_filter_var.get() == "Todas" or c.get("category", "General") == cat_filter_var.get():
                    tree.insert("", tk.END, values=(name, url, c.get("category", "General"), "✅" if active else "❌", c.get("last_checked", "-")))

    search_var.trace("w", lambda *args: refresh_list())
    cat_combo.bind("<<ComboboxSelected>>", lambda e: refresh_list())
    refresh_list()
    
    btn_frame = ttk.Frame(win, padding=10)
    btn_frame.pack(fill=tk.X)
    
    ttk.Button(btn_frame, text="Cerrar", command=win.destroy).pack(side=tk.RIGHT)


# ==================== MÓDULOS DESCARGA MASIVA ====================

def select_unprocessed_in_queue(self):
    """Selecciona solo los items no procesados en la cola."""
    if not hasattr(self, 'queue_listbox'):
        return

    # Limpiar selección actual
    self.queue_listbox.selection_clear(0, tk.END)

    # Obtener estado de cada item en la cola
    # Los items no procesados son los que no tienen marca de check
    unprocessed = []
    for i in range(self.queue_listbox.size()):
        item = self.queue_listbox.get(i)
        # Verificar si ya fue procesado (heurística: buscar marca)
        # Esto es un placeholder - la lógica real dependería de cómo se marquen los items
        if "✅" not in str(item) and "❌" not in str(item):
            unprocessed.append(i)

    # Seleccionar items no procesados
    for idx in unprocessed:
        self.queue_listbox.selection_set(idx)

    if unprocessed:
        ToastNotification.show(self.root, f"{len(unprocessed)} items no procesados seleccionados", "info")
    else:
        ToastNotification.show(self.root, "Todos los items parecen estar procesados", "info")


def show_batch_limit_dialog(self):
    """Muestra diálogo para configurar límite de videos y paginación."""
    dialog = tk.Toplevel(self.root)
    dialog.title("Configurar Límite de Descarga Masiva")
    dialog.geometry("450x350")
    dialog.transient(self.root)
    dialog.grab_set()

    # Centrar diálogo
    dialog.update_idletasks()
    x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
    y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
    dialog.geometry(f"+{x}+{y}")

    main_frame = ttk.Frame(dialog, padding=20)
    main_frame.pack(fill=tk.BOTH, expand=True)

    # Título
    ttk.Label(main_frame, text="Configuración de Descarga Masiva",
              font=("Segoe UI", 12, "bold")).pack(pady=(0, 15))

    # === Límite de Videos ===
    limit_frame = ttk.LabelFrame(main_frame, text=" 📊 Límite de Videos ", padding=10)
    limit_frame.pack(fill=tk.X, pady=(0, 10))

    limit_var = tk.IntVar(value=50)
    ttk.Label(limit_frame, text="Videos máximo por canal:").pack(anchor=tk.W)
    ttk.Spinbox(limit_frame, from_=0, to=500, textvariable=limit_var, width=10,
                increment=10).pack(anchor=tk.W, pady=5)
    ttk.Label(limit_frame, text="0 = sin límite (usa con precaución)", 
             font=("Segoe UI", 8), foreground="gray").pack(anchor=tk.W)

    # === Paginación ===
    page_frame = ttk.LabelFrame(main_frame, text=" 📄 Paginación ", padding=10)
    page_frame.pack(fill=tk.X, pady=(0, 10))

    offset_var = tk.IntVar(value=0)
    ttk.Label(page_frame, text="Saltar primeros videos (offset):").pack(anchor=tk.W)
    ttk.Spinbox(page_frame, from_=0, to=1000, textvariable=offset_var, width=10,
                increment=50).pack(anchor=tk.W, pady=5)
    ttk.Label(page_frame, text="Ej: 0 = desde inicio, 50 = omitir 50 primeros", 
             font=("Segoe UI", 8), foreground="gray").pack(anchor=tk.W)

    # === Filtro de Duración ===
    dur_frame = ttk.LabelFrame(main_frame, text=" ⏱️ Filtro de Duración ", padding=10)
    dur_frame.pack(fill=tk.X, pady=(0, 10))

    min_var = tk.StringVar(value="0")
    max_var = tk.StringVar(value="0")

    min_frame = ttk.Frame(dur_frame)
    min_frame.pack(fill=tk.X, pady=2)
    ttk.Label(min_frame, text="Min (minutos):").pack(side=tk.LEFT)
    ttk.Entry(min_frame, textvariable=min_var, width=8).pack(side=tk.LEFT, padx=5)

    max_frame = ttk.Frame(dur_frame)
    max_frame.pack(fill=tk.X, pady=2)
    ttk.Label(max_frame, text="Max (minutos):").pack(side=tk.LEFT)
    ttk.Entry(max_frame, textvariable=max_var, width=8).pack(side=tk.LEFT, padx=5)

    ttk.Label(dur_frame, text="0 = sin límite | Filtra Shorts (<1min) y Videos Largos", 
             font=("Segoe UI", 8), foreground="gray").pack(anchor=tk.W)

    # === Botones ===
    btn_frame = ttk.Frame(main_frame)
    btn_frame.pack(fill=tk.X, pady=(10, 0))

    def apply_config():
        limit = limit_var.get()
        offset = offset_var.get()
        try:
            min_min = int(min_var.get()) * 60 if min_var.get() else 0
            max_min = int(max_var.get()) * 60 if max_var.get() else 0
        except ValueError:
            min_min = 0
            max_min = 0

        # Guardar configuración
        self._batch_limit = limit
        self._batch_offset = offset
        self._batch_min_duration = min_min
        self._batch_max_duration = max_min

        # Resetear DownloadService para que use la nueva config
        if hasattr(self, '_download_service') and self._download_service:
            self._download_service = None

        msg = f"Limite: {limit or 'sin limite'}, Offset: {offset}, Duracion: {min_var.get()}-{max_var.get()} min"
        ToastNotification.show(self.root, f"Config aplicada: {msg}", "success")
        dialog.destroy()

    ttk.Button(btn_frame, text="✅ Aplicar", style="Success.TButton",
               command=apply_config).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text="❌ Cancelar",
              command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text="🔄 Resetear",
               command=lambda: [limit_var.set(50), offset_var.set(0), 
                               min_var.set("0"), max_var.set("0")]).pack(side=tk.LEFT, padx=5)
