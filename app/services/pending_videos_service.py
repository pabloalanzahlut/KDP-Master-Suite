"""
PendingVideosService - Servicio de lógica de negocio para gestión de videos pendientes.
Extraído de gui_app.py durante FASE 2 - Refactorización God Class.
Contiene toda la lógica de carga, filtrado, ordenamiento y exportación de videos pendientes.
"""

import csv
import re
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Dict, List, Any, Optional, Callable
import ttkbootstrap as ttk


class PendingVideosService:
    """
    Servicio que encapsula toda la lógica de negocio para la gestión de videos pendientes.
    Diseñado para ser usado por gui_app.py mediante delegación.
    """

    def __init__(self, app_instance):
        """
        Inicializa el servicio con una instancia de la aplicación.
        
        Args:
            app_instance: Instancia de TranscriptionProcessorApp que proporciona
                         acceso a db_manager, variables de Tkinter, UI components, etc.
        """
        self.app = app_instance
        self.db_manager = app_instance.db_manager
        
        # Estado de paginación y filtrado
        self.all_pending_videos: List[Dict] = []
        self.filtered_pending_videos: List[Dict] = []
        self.current_pending_page: int = 0
        self.pending_page_size: int = 50  # Valor por defecto, puede ser sobrescrito por app
        self.pending_sort_reverse: bool = False
        
        # Referencias a componentes UI (se establecen después de crear el servicio)
        self.pending_tree: Optional[ttk.Treeview] = None
        self.pending_progress: Optional[ttk.Progressbar] = None
        self.pending_stat_lbl: Optional[ttk.Label] = None
        self.pending_page_lbl: Optional[ttk.Label] = None
        self.pending_search_var: Optional[tk.StringVar] = None
        self.pending_year_var: Optional[tk.StringVar] = None
        self.pending_month_var: Optional[tk.StringVar] = None
        self.pending_min_duration_var: Optional[tk.IntVar] = None
        self.pending_exclude_keywords_var: Optional[tk.StringVar] = None
        self.pending_include_keywords_var: Optional[tk.StringVar] = None
        self.pending_kdp_category_filter_var: Optional[tk.StringVar] = None
        self.pending_soe_role_filter_var: Optional[tk.StringVar] = None
        self.pending_exclude_competitors_var: Optional[tk.BooleanVar] = None
        self.pending_strict_language_filter_var: Optional[tk.StringVar] = None
        self.pending_hide_processed_var: Optional[tk.BooleanVar] = None
        self.pending_hide_queued_var: Optional[tk.BooleanVar] = None
        self.pending_hide_kb_var: Optional[tk.BooleanVar] = None
        self.pending_hide_viewed_var: Optional[tk.BooleanVar] = None
        
        # Callback para actualizaciones de UI
        self.ui_update_callback: Optional[Callable] = None

    def set_ui_components(self, **components):
        """
        Establece las referencias a los componentes UI.
        Debe llamarse después de crear el servicio pero antes de usarlo.
        """
        for key, value in components.items():
            if hasattr(self, key):
                setattr(self, key, value)

    def set_ui_update_callback(self, callback: Callable):
        """
        Establece un callback para notificar actualizaciones de UI al hilo principal.
        """
        self.ui_update_callback = callback

    # ==================== MÉTODOS PÚBLICOS (Interfaz del Servicio) ====================

    def load_pending_videos(self):
        """
        [Módulo 5] Ingesta de metadatos con indicador de progreso.
        Carga los videos pendientes desde la base de datos.
        """
        if not self.db_manager:
            return
            
        if self.pending_progress:
            self.pending_progress.start()
        if self.pending_stat_lbl:
            self.pending_stat_lbl.config(text="Obteniendo metadatos...", foreground="#f59e0b")
        
        def fetch():
            session_id = self._generate_session_id()  # Módulo 46
            videos = self.db_manager.get_pending_videos()  # Recupera los 1,000+ videos
            self.all_pending_videos = videos
            self.filtered_pending_videos = videos
            
            # Actualizar UI en el hilo principal
            if self.ui_update_callback:
                self.ui_update_callback(self.refresh_pending_tree)
            else:
                # Fallback directo si no hay callback (para compatibilidad hacia atrás)
                if self.app and hasattr(self.app, 'root'):
                    self.app.root.after(0, self.refresh_pending_tree)
        
        threading.Thread(target=fetch, daemon=True).start()

    def refresh_pending_tree(self):
        """
        [Módulo 1, 2] Motor de renderizado virtual por páginas.
        Actualiza el Treeview con el chunk actual de videos filtrados.
        """
        if not self.pending_tree:
            return
            
        # Limpiar árbol
        self.pending_tree.delete(*self.pending_tree.get_children())
        
        # Calcular chunk para página actual
        start = self.current_pending_page * self.pending_page_size
        end = start + self.pending_page_size
        chunk = self.filtered_pending_videos[start:end]
        
        # Insertar videos en el árbol
        for v in chunk:
            self.pending_tree.insert("", tk.END, values=(
                v.get('video_id', 'N/A'),
                v.get('title', 'Sin título'),
                v.get('channel_name', 'Desconocido'),
                f"{v.get('duration_seconds', 0) // 60}m",
                v.get('published_at', '')[:10]
            ))
        
        # Actualizar indicadores de paginación y estadísticas
        if self.pending_progress:
            self.pending_progress.stop()
        if self.pending_page_lbl:
            self.pending_page_lbl.config(text=f"Pág. {self.current_pending_page + 1}")
        if self.pending_stat_lbl:
            visible_count = len(chunk)
            total_count = len(self.filtered_pending_videos)
            self.pending_stat_lbl.config(
                text=f"Visibles: {visible_count} de {total_count}", 
                foreground="#10b981"
            )

    def filter_pending_videos(self):
        """
        [Módulo 9] Motor de búsqueda instantánea local (O(n)).
        Aplica todos los filtros y búsquedas a la lista de videos pendientes.
        """
        if not self.all_pending_videos:
            return
            
        # Obtener valores de filtros desde variables de Tkinter
        query = self.pending_search_var.get().lower() if self.pending_search_var else ""
        year = self.pending_year_var.get() if self.pending_year_var else "Todos"
        
        filtered = []
        for v in self.all_pending_videos:
            title = v.get('title', '').lower()
            published_at = v.get('published_at', '')
            
            # Módulo 9: Búsqueda Instantánea
            if query and query not in title:
                continue
            
            # Módulo 7 & 32: Filtro de Fecha Rápida
            if year != "Todos" and year not in published_at:
                continue
            if self.pending_month_var and self.pending_month_var.get() != "Todos":
                month_num = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", 
                           "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"].index(
                               self.pending_month_var.get()) + 1
                if not published_at.startswith(f"{year}-{month_num:02d}"):
                    continue
            
            # Módulo 33: Duración Mínima
            if v.get('duration_seconds', 0) < (self.pending_min_duration_var.get() * 60 if self.pending_min_duration_var else 0):
                continue
            
            # Módulo 34: Excluir Palabras Clave Globales
            exclude_kws = [kw.strip().lower() for kw in 
                          (self.pending_exclude_keywords_var.get().split(',') if self.pending_exclude_keywords_var else '') 
                          if kw.strip()]
            if any(kw in title for kw in exclude_kws):
                continue
            
            # Módulo 35: Incluir Solo Títulos con Keywords KDP
            include_kws = [kw.strip().lower() for kw in 
                          (self.pending_include_keywords_var.get().split(',') if self.pending_include_keywords_var else '') 
                          if kw.strip()]
            if include_kws and not any(kw in title for kw in include_kws):
                continue
            
            # Módulo 51: Filtro por Categoría KDP
            if (self.pending_kdp_category_filter_var and 
                self.pending_kdp_category_filter_var.get() != "Todos" and 
                v.get('kdp_category') != self.pending_kdp_category_filter_var.get()):
                continue
            
            # Módulo 53: Filtro por Rol SOE
            if (self.pending_soe_role_filter_var and 
                self.pending_soe_role_filter_var.get() != "Todos" and 
                v.get('soe_role') != self.pending_soe_role_filter_var.get()):
                continue
            
            # Módulo 54: Exclusión de Competencia Directa
            if (self.pending_exclude_competitors_var and 
                self.pending_exclude_competitors_var.get() and 
                v.get('is_competitor', False)):
                continue
            
            # Módulo 59: Filtro de Idioma Estricto
            strict_lang = self.pending_strict_language_filter_var.get() if self.pending_strict_language_filter_var else "Todos"
            if strict_lang != "Todos" and v.get('language') != strict_lang:
                continue
            
            # Módulo Elite Corporate: Filtro híbrido con compound rules + cooldown
            if self._apply_elite_filter(v):
                filtered.append(v)
        
        self.filtered_pending_videos = filtered
        
        # Pilar 2: Filtros de ocultación proactivos
        if (self.pending_hide_processed_var and self.pending_hide_processed_var.get()) or \
           (self.pending_hide_queued_var and self.pending_hide_queued_var.get()) or \
           (self.pending_hide_kb_var and self.pending_hide_kb_var.get()) or \
           (self.pending_hide_viewed_var and self.pending_hide_viewed_var.get()):
            
            self.filtered_pending_videos = [
                v for v in self.filtered_pending_videos
                if not (self.pending_hide_processed_var.get() and self._check_local_validations(v)["processed"])
                and not (self.pending_hide_queued_var.get() and self._check_local_validations(v)["queued"])
                and not (self.pending_hide_kb_var.get() and self._check_local_validations(v)["in_kb"])
                and not (self.pending_hide_viewed_var.get() and v.get('viewed', 0) == 1)
            ]
        
        # Resetear paginación y refrescar árbol
        self.current_pending_page = 0
        self.refresh_pending_tree()

    def sort_pending_by(self, col: str):
        """
        [Módulo 8] Ordenamiento dinámico de activos.
        Ordena la lista filtrada por la columna especificada.
        """
        # Registrar actividad de canal (delegado)
        self.log_channel_activity(
            "GLOBAL", 
            f"Lista de pendientes ordenada por {col}.", 
            "SORT_LIST", 
            session_id=self._generate_session_id()
        )
        
        # Determinar clave de ordenamiento
        k = "duration_seconds" if col == "duration" else "published_at" if col == "date" else col
        
        # Invertir orden de排序
        self.pending_sort_reverse = not self.pending_sort_reverse
        
        # Aplicar ordenamiento
        self.filtered_pending_videos.sort(
            key=lambda x: x.get(k, 0) if col == "duration" else x.get(k, ""), 
            reverse=self.pending_sort_reverse
        )
        
        # Refrescar vista
        self.refresh_pending_tree()

    def check_pending_scroll(self, event):
        """
        [Módulo 3] Hook de Scroll Infinito.
        Detecta cuando el usuario llega al final de la vista actual y carga más páginas.
        """
        if not self.pending_tree:
            return
            
        if self.pending_tree.yview()[1] > 0.95:  # 95% del scroll vertical
            if (self.current_pending_page + 1) * self.pending_page_size < len(self.filtered_pending_videos):
                self.change_pending_page(1)

    def change_pending_page(self, delta: int):
        """
        [Módulo 2] Navegación determinista.
        Cambia la página actual de videos pendientes.
        """
        # Registrar actividad de canal (delegado)
        self.log_channel_activity(
            "GLOBAL", 
            f"Página de pendientes cambiada a {self.current_pending_page + delta + 1}.", 
            "CHANGE_PAGE", 
            session_id=self._generate_session_id()
        )
        
        # Cambiar página con límites
        self.current_pending_page = max(0, self.current_pending_page + delta)
        self.refresh_pending_tree()

    def load_more_pending_size(self):
        """
        [Módulo 6] Expansión manual del buffer visible.
        Aumenta el tamaño de la página para mostrar más videos por página.
        """
        # Registrar actividad de canal (delegado)
        self.log_channel_activity(
            "GLOBAL", 
            f"Buffer de renderizado aumentado a {self.pending_page_size + 50}.", 
            "INCREASE_BUFFER", 
            session_id=self._generate_session_id()
        )
        
        # Aumentar tamaño de página
        self.pending_page_size += 50
        self.refresh_pending_tree()
        
        # Log de UI
        if hasattr(self.app, 'log'):
            self.app.log(f"[UI] Buffer de renderizado aumentado a {self.pending_page_size}")

    def export_pending_to_csv(self):
        """
        [Módulo 10] Exportación de activos para análisis externo.
        Exporta la lista filtrada actual a un archivo CSV.
        """
        if not self.filtered_pending_videos:
            messagebox.showinfo("Exportar CSV", "No hay videos pendientes para exportar.")
            return
            
        f = filedialog.asksaveasfilename(
            defaultextension=".csv", 
            filetypes=[("CSV", "*.csv")], 
            initialfile="kdp_pending_videos.csv"
        )
        if not f:
            return
            
        try:
            with open(f, 'w', newline='', encoding='utf-8') as csvfile:
                w = csv.writer(csvfile)
                w.writerow(["ID", "Título", "Canal", "Fecha", "Segundos"])
                for v in self.filtered_pending_videos:
                    w.writerow([
                        v.get('video_id'), 
                        v.get('title'), 
                        v.get('channel_name'), 
                        v.get('published_at'), 
                        v.get('duration_seconds')
                    ])
            messagebox.showinfo("Exportar CSV", f"Exportado exitosamente a {f}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar el CSV: {e}")

    # ==================== MÉTODOS DE AYUDA PRIVADOS ====================

    def _generate_session_id(self) -> str:
        """
        [Módulo 46] Genera un ID de sesión único para tracking de actividades.
        Delegado desde gui_app.py.
        """
        # Esta implementación asume que existe en gui_app.py
        # En una refactorización completa, esto también podría moverse al servicio
        if hasattr(self.app, '_generate_session_id'):
            return self.app._generate_session_id()
        else:
            # Fallback básico si no está disponible
            import uuid
            return str(uuid.uuid4())

    def _check_local_validations(self, video: Dict[str, Any]) -> Dict[str, bool]:
        """
        Verifica el estado de validaciones locales para un video.
        Este método debería estar definido en gui_app.py y ser accesible.
        """
        if hasattr(self.app, '_check_local_validations'):
            return self.app._check_local_validations(video)
        else:
            # Fallback básico
            return {
                "processed": False,
                "queued": False,
                "in_kb": False
            }

    def _apply_elite_filter(self, video: Dict[str, Any]) -> bool:
        """
        [Módulo Elite Corporate] Filtro híbrido con compound rules + cooldown.
        Delegado desde gui_app.py.
        """
        if hasattr(self.app, '_apply_elite_filter'):
            return self.app._apply_elite_filter(video)
        else:
            # Fallback básico - no filtrar
            return True

    def log_channel_activity(self, channel_id: str, description: str, event_type: str, session_id: str = None):
        """
        [Módulo 41] Log de Actividad por Canal.
        Delegado desde gui_app.py.
        """
        if hasattr(self.app, 'log_channel_activity'):
            self.app.log_channel_activity(channel_id, description, event_type, session_id)
        # Si no existe el método, simplemente no hacer nada (fallback seguro)

    def _clean_title_for_filename(self, title: str) -> str:
        """
        [Módulo 60] Limpia emojis y caracteres raros del título para nombres de archivo.
        Delegado desde gui_app.py.
        """
        if hasattr(self.app, '_clean_title_for_filename'):
            return self.app._clean_title_for_filename(title)
        else:
            # Fallback básico
            return re.sub(r'[^\w\s-]', '', title).strip()

    def _detect_series_in_title(self, title: str) -> str:
        """
        [Módulo 58] Detecta patrones de series/capítulos en el título.
        Delegado desde gui_app.py.
        """
        if hasattr(self.app, '_detect_series_in_title'):
            return self.app._detect_series_in_title(title)
        else:
            return ""

    def _detect_tos_keywords(self, text: str) -> bool:
        """
        [Módulo 57] Detecta palabras clave relacionadas con actualizaciones de TOS.
        Delegado desde gui_app.py.
        """
        if hasattr(self.app, '_detect_tos_keywords'):
            return self.app._detect_tos_keywords(text)
        else:
            return False