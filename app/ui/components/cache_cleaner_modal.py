"""
Cache Cleaner Modal - Modal de Limpieza Avanzada
=================================================
Modal con 6 categorías para los 60 módulos de limpieza.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging

logger = logging.getLogger(__name__)

try:
    from app.core.design_system import design_tokens, get_font, get_color, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False


class CacheCleanerModal:
    """
    Modal de limpieza de caché con 6 categorías.
    """

    def __init__(self, parent, app_instance):
        self.parent = parent
        self.app = app_instance
        self.modal = None
        self.modules_var = {}

    def show(self):
        """Muestra el modal."""
        self.modal = tk.Toplevel(self.parent)
        self.modal.title("🧹 Limpieza de Caché Avanzada")
        self.modal.geometry("700x600")
        self.modal.resizable(True, True)
        self.modal.transient(self.parent)
        self.modal.grab_set()

        self._create_ui()

    def _create_ui(self):
        """Crea la interfaz del modal."""
        title = tk.Label(
            self.modal,
            text="🧹 LIMPIEZA DE CACHÉ AVANZADA",
            font=get_font("xl", "bold")
        )
        title.pack(pady=get_spacing("l"))

        notebook = ttk.Notebook(self.modal)
        notebook.pack(fill=tk.BOTH, expand=True, padx=get_spacing("xl"), pady=get_spacing("m"))

        self._create_rapida_tab(notebook)
        self._create_archivos_tab(notebook)
        self._create_database_tab(notebook)
        self._create_red_tab(notebook)
        self._create_ia_tab(notebook)
        self._create_reporte_tab(notebook)

        self._create_buttons()

    def _create_rapida_tab(self, notebook):
        """Pestaña Limpieza Rápida (5 módulos)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="⚡ Rápida")

        modules = [
            ("YtDlpCacheCleaner", "Limpiar caché de yt-dlp"),
            ("OrphanPartDetector", "Eliminar archivos .part huérfanos"),
            ("TempFileCleaner", "Limpiar temporales de transcripción"),
            ("SessionCleaner", "Limpiar sesiones obsoletas"),
            ("LogRotator", "Rotar y comprimir logs"),
        ]

        self._add_checkboxes(frame, modules)

    def _create_archivos_tab(self, notebook):
        """Pestaña Archivos (15 módulos)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🗄️ Archivos")

        modules = [
            ("TtlCacheCleaner", "Limpiar caché con TTL vencido"),
            ("ThumbnailCleaner", "Limpiar miniaturas cacheadas"),
            ("ApiResponseCleaner", "Limpiar respuestas API cacheadas"),
            ("QueueTempCleaner", "Limpiar temporales de cola"),
            ("FailedDownloadCleaner", "Limpiar descargas fallidas"),
            ("BackupTempCleaner", "Limpiar backups temporales"),
            ("DashboardCacheCleaner", "Limpiar caché del dashboard"),
            ("OllamaPrune", "Podar modelos Ollama no usados"),
            ("EmbeddingCacheCleaner", "Limpiar caché de embeddings"),
            ("SearchCacheCleaner", "Limpiar caché de búsqueda"),
            ("ChannelMonitorCleaner", "Limpiar estado de canales"),
            ("ThemeCacheCleaner", "Limpiar caché de temas"),
            ("PluginCacheCleaner", "Limpiar caché de plugins"),
            ("ExportTempCleaner", "Limpiar temporales de exportación"),
            ("ImportTempCleaner", "Limpiar temporales de importación"),
        ]

        self._add_checkboxes(frame, modules)

    def _create_database_tab(self, notebook):
        """Pestaña Base de Datos (5 módulos)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🗃️ DB")

        modules = [
            ("SqliteOptimizer", "Optimizar bases de datos SQLite (VACUUM)"),
            ("Fts5Reindexer", "Reconstruir índices FTS5"),
            ("VideoTrackerOptimizer", "Optimizar video_tracker.json"),
            ("KbIndexCleaner", "Limpiar índices de KB"),
            ("DedupHashCleaner", "Limpiar hashes de duplicados"),
        ]

        self._add_checkboxes(frame, modules)

    def _create_red_tab(self, notebook):
        """Pestaña Red (1 módulo)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🌐 Red")

        modules = [
            ("DnsFlush", "Limpiar caché DNS"),
        ]

        self._add_checkboxes(frame, modules)

    def _create_ia_tab(self, notebook):
        """Pestaña IA Cognitiva (30 módulos)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="🤖 IA")

        modules = [
            ("SpacePredictor", "Predice GB recuperables"),
            ("RelevanceAnalyzer", "Determina qué caché es seguro eliminar"),
            ("DbOptimizerAdvisor", "Sugiere cuándo hacer VACUUM"),
            ("TempClassifier", "Clasifica .tmp por valor"),
            ("PerformanceImpactPredictor", "Predice mejora post-limpieza"),
            ("CorruptCacheDetector", "Detecta caché corrupta"),
            ("CleanupFrequencyAdvisor", "Sugiere frecuencia de limpieza"),
            ("CacheUsagePatternAnalyzer", "Analiza caché más usada"),
            ("RetentionOptimizer", "Decide TTL óptimo por tipo"),
            ("MemoryLeakDetector", "Detecta fugas de memoria"),
            ("CleanupNeedPredictor", "Predice cuándo necesito limpiar"),
            ("CleanupPriorityClassifier", "Prioriza qué limpiar primero"),
            ("SpacePerformanceOptimizer", "Balancea espacio vs rendimiento"),
            ("StaleCacheDetector", "Detecta caché de datos eliminados"),
            ("PreserveRecommender", "Sugiere qué NO eliminar"),
            ("CleanupCostBenefitAnalyzer", "Calcula tiempo vs espacio"),
            ("PerformanceDegradationPredictor", "Predice cuándo habrá lentitud"),
            ("CleanupTypeClassifier", "Decide limpieza ligera vs profunda"),
            ("CleanupSequenceOptimizer", "Ordena limpieza por impacto"),
            ("CacheDependencyDetector", "Detecta dependencias entre cachés"),
            ("PreCleanupBackupAdvisor", "Sugiere backup antes de limpiar"),
            ("CacheValueAnalyzer", "Calcula valor de información"),
            ("RebuildTimePredictor", "Predice tiempo de reconstrucción"),
            ("DeletionRiskClassifier", "Clasifica riesgo de eliminación"),
            ("SelectiveCleanupOptimizer", "Sugiere limpiar caché específica"),
            ("DuplicateCacheDetector", "Detecta caché duplicada"),
            ("CompressVsDeleteAdvisor", "Decide comprimir o eliminar"),
            ("AccessFrequencyAnalyzer", "Analiza cuándo se accede"),
            ("CacheGrowthPredictor", "Predice crecimiento futuro"),
            ("CacheTypeUtilityClassifier", "Clasifica crítica/útil/prescindible"),
        ]

        self._add_checkboxes(frame, modules)

    def _create_reporte_tab(self, notebook):
        """Pestaña Reportes."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="📊 Reporte")

        self.report_text = tk.Text(frame, height=20, width=70)
        self.report_text.pack(padx=get_spacing("l"), pady=get_spacing("m"))

        btn = ttk.Button(frame, text="Actualizar Reporte", command=self._update_report)
        btn.pack(pady=get_spacing("m"))

    def _add_checkboxes(self, parent, modules):
        """Agrega checkboxes para los módulos."""
        for name, desc in modules:
            var = tk.BooleanVar(value=False)
            self.modules_var[name] = var
            cb = tk.Checkbutton(parent, text=desc, variable=var, font=get_font("m"))
            cb.pack(anchor="w", padx=get_spacing("xl"), pady=get_spacing("xs"))

    def _create_buttons(self):
        """Crea los botones de acción."""
        btn_frame = ttk.Frame(self.modal)
        btn_frame.pack(pady=get_spacing("l"))

        ttk.Button(btn_frame, text="Seleccionar Todo", command=self._select_all).pack(side=tk.LEFT, padx=get_spacing("s"))
        ttk.Button(btn_frame, text="Limpiar Todo", command=self._clean_all).pack(side=tk.LEFT, padx=get_spacing("s"))
        ttk.Button(btn_frame, text="Cerrar", command=self._close).pack(side=tk.LEFT, padx=get_spacing("s"))

    def _select_all(self):
        """Selecciona todos los módulos."""
        for var in self.modules_var.values():
            var.set(True)

    def _clean_all(self):
        """Ejecuta la limpieza de los módulos seleccionados."""
        selected = [name for name, var in self.modules_var.items() if var.get()]

        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione al menos un módulo")
            return

        if not messagebox.askyesno("Confirmar", f"¿Ejecutar limpieza de {len(selected)} módulos?"):
            return

        try:
            from app.modules.cache_cleaner import CacheOrchestrator
            orchestrator = CacheOrchestrator(app_instance=self.app)

            results = []
            total_freed = 0
            total_files = 0

            for module_name in selected:
                try:
                    import importlib
                    try:
                        # Try deterministic first
                        det_module = importlib.import_module("app.modules.cache_cleaner.deterministic")
                        cleaner_class = getattr(det_module, module_name)
                        cleaner = cleaner_class()
                        result = cleaner.clean()
                    except Exception:
                        # Try cognitive
                        cog_module = importlib.import_module("app.modules.cache_cleaner.cognitive")
                        cleaner_class = getattr(cog_module, module_name)
                        cleaner = cleaner_class()
                        result = cleaner.clean()
                    results.append(result)
                    total_freed += result.bytes_freed
                    total_files += result.files_affected
                except Exception as e:
                    logger.error(f"Error en {module_name}: {e}")

            self._update_report_with_results(results, total_freed, total_files)
            messagebox.showinfo("Éxito", f"Limpieza completada:\n• {total_files} archivos afectados\n• {total_freed} bytes liberados")

        except Exception as e:
            messagebox.showerror("Error", f"Error ejecutando limpieza: {e}")

    def _update_report(self):
        """Actualiza el reporte."""
        from app.modules.cache_cleaner import CacheOrchestrator
        orchestrator = CacheOrchestrator(app_instance=self.app)
        space = orchestrator.get_space_summary()

        report = "=== REPORTE DE CACHÉ ===\n\n"
        for key, size in space.items():
            report += f"{key}: {size:,} bytes\n"

        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(tk.END, report)

    def _update_report_with_results(self, results, total_freed, total_files):
        """Actualiza el reporte con resultados."""
        report = f"=== REPORTE DE LIMPIEZA ===\n\n"
        report += f"Total archivos afectados: {total_files}\n"
        report += f"Total bytes liberados: {total_freed:,}\n\n"
        report += "=== RESULTADOS POR MÓDULO ===\n\n"

        for r in results:
            status = "✓" if r.success else "✗"
            report += f"{status} {r.module_name}: {r.files_affected} archivos, {r.bytes_freed} bytes\n"

        self.report_text.delete(1.0, tk.END)
        self.report_text.insert(tk.END, report)

    def _close(self):
        """Cierra el modal."""
        if self.modal:
            self.modal.destroy()


def show_cache_cleaner_modal(parent, app_instance):
    """Función de conveniencia para mostrar el modal."""
    modal = CacheCleanerModal(parent, app_instance)
    modal.show()