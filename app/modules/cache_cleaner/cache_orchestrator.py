"""
Cache Orchestrator - Orquestador Central
==========================================
Coordina los 60 mÃ³dulos de limpieza de cachÃ©.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import sys
import subprocess
import logging
import json
import tempfile
import shutil
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class CleanCategory(Enum):
    RAPIDA = "Limpieza RÃ¡pida"
    ARCHIVOS = "Archivos"
    DATABASE = "Base de Datos"
    RED = "Red"
    IA = "IA Cognitiva"


@dataclass
class CleanResult:
    success: bool
    module_name: str
    category: CleanCategory
    bytes_freed: int = 0
    files_affected: int = 0
    error: Optional[str] = None
    legacy_compatible: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CleanSummary:
    total_bytes_freed: int = 0
    total_files_affected: int = 0
    modules_success: int = 0
    modules_failed: int = 0
    duration_seconds: float = 0.0
    results: List[CleanResult] = field(default_factory=list)


class CacheOrchestrator:
    """
    Orquestador central de los mÃ³dulos de limpieza.
    Ejecuta limpiezas individuales o en lote.
    """

    def __init__(self, app_instance=None):
        self.app = app_instance
        self.base_dirs = self._get_base_dirs()
        self.results_history: List[CleanSummary] = []

    def _get_base_dirs(self) -> Dict[str, str]:
        """Obtiene los directorios base del proyecto."""
        dirs = {}

        if self.app and hasattr(self.app, 'settings'):
            dirs['input'] = self.app.settings.get('input_dir', '')
            dirs['output'] = self.app.settings.get('output_dir', '')
            dirs['data'] = self.app.settings.get('data_dir', '')
        else:
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
            dirs['input'] = os.path.join(project_root, 'input')
            dirs['output'] = os.path.join(project_root, 'output')
            dirs['data'] = os.path.join(project_root, 'data')

        dirs['cache_home'] = os.path.expandvars('%LOCALAPPDATA%\\yt-dlp')
        dirs['temp'] = tempfile.gettempdir()
        dirs['app'] = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

        return dirs

    def clean_category(self, category: CleanCategory, module_names: Optional[List[str]] = None) -> CleanSummary:
        """Ejecuta limpieza por categorÃ­a."""
        import time
        start_time = time.time()

        summary = CleanSummary()
        results = []

        modules = self._get_modules_by_category(category)

        for module in modules:
            if module_names and module.__name__ not in module_names:
                continue

            try:
                result = module.clean()
                results.append(result)
                summary.total_bytes_freed += result.bytes_freed
                summary.total_files_affected += result.files_affected

                if result.success:
                    summary.modules_success += 1
                else:
                    summary.modules_failed += 1

            except Exception as e:
                logger.error(f"Error ejecutando {module.__name__}: {e}")
                summary.modules_failed += 1
                results.append(CleanResult(
                    success=False,
                    module_name=module.__name__,
                    category=category,
                    error=str(e)
                ))

        summary.results = results
        summary.duration_seconds = time.time() - start_time
        self.results_history.append(summary)

        return summary

    def _get_modules_by_category(self, category: CleanCategory):
        """Retorna mÃ³dulos por categorÃ­a."""
        from . import deterministic, cognitive

        mapping = {
            CleanCategory.RAPIDA: ['YtDlpCacheCleaner', 'OrphanPartDetector', 'TempFileCleaner', 'SessionCleaner', 'LogRotator'],
            CleanCategory.ARCHIVOS: ['ThumbnailCleaner', 'ApiResponseCleaner', 'QueueTempCleaner', 'FailedDownloadCleaner', 'BackupTempCleaner', 'DashboardCacheCleaner', 'OllamaPrune', 'EmbeddingCacheCleaner', 'SearchCacheCleaner', 'ChannelMonitorCleaner', 'ConfigInvalidator', 'ThemeCacheCleaner', 'PluginCacheCleaner', 'ExportTempCleaner', 'ImportTempCleaner'],
            CleanCategory.DATABASE: ['SqliteOptimizer', 'Fts5Reindexer', 'VideoTrackerOptimizer', 'KbIndexCleaner', 'DedupHashCleaner'],
            CleanCategory.RED: ['DnsFlush', 'CookieCleaner', 'SslCacheCleaner', 'RateLimitCleaner'],
            CleanCategory.IA: cognitive.__all__,
        }

        return []

    def clean_all_deterministic(self) -> CleanSummary:
        """Ejecuta todos los mÃ³dulos deterministas (sin IA)."""
        summary = CleanSummary()

        for category in [CleanCategory.RAPIDA, CleanCategory.ARCHIVOS, CleanCategory.DATABASE, CleanCategory.RED]:
            cat_summary = self.clean_category(category)
            summary.total_bytes_freed += cat_summary.total_bytes_freed
            summary.total_files_affected += cat_summary.total_files_affected
            summary.modules_success += cat_summary.modules_success
            summary.modules_failed += cat_summary.modules_failed
            summary.results.extend(cat_summary.results)

        return summary

    def get_history(self) -> List[CleanSummary]:
        """Retorna historial de limpiezas."""
        return self.results_history

    def get_space_summary(self) -> Dict[str, int]:
        """Obtiene resumen del espacio en cachÃ©."""
        summary = {}
        for key, path in self.base_dirs.items():
            if os.path.exists(path):
                try:
                    total = sum(os.path.getsize(os.path.join(dirpath, filename))
                              for dirpath, _, filenames in os.walk(path)
                              for filename in filenames)
                    summary[key] = total
                except:
                    summary[key] = 0
        return summary


def create_orchestrator(app_instance=None) -> CacheOrchestrator:
    """Factory function para crear el orquestador."""
    return CacheOrchestrator(app_instance=app_instance)
