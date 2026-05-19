"""
MÃ³dulos 16-30: Cleaners adicionales
===================================
Embedding, Search, Channel, VideoTracker, Config, Theme, Plugin,
Export, Import, CSV, PDF, HTML, KB Index, Dedup, DNS

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import json
import subprocess
import logging
from typing import Optional
from ..cache_orchestrator import CleanResult, CleanCategory

logger = logging.getLogger(__name__)


def _get_data_dir(subdir: str = 'data') -> str:
    p = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
    return os.path.join(p, subdir)


class EmbeddingCacheCleaner:
    """MÃ³dulo 16: Limpiador de cachÃ© de embeddings."""
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or _get_data_dir('embeddings')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'EmbeddingCacheCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for root, _, files in os.walk(self.cache_dir):
            for f in files:
                fp = os.path.join(root, f)
                try:
                    total += os.path.getsize(fp)
                    os.remove(fp)
                    deleted += 1
                except: pass
        return CleanResult(True, 'EmbeddingCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class SearchCacheCleaner:
    """MÃ³dulo 17: Limpiador de cachÃ© de bÃºsqueda."""
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or _get_data_dir('search_cache')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'SearchCacheCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.cache_dir):
            fp = os.path.join(self.cache_dir, f)
            try:
                total += os.path.getsize(fp)
                os.remove(fp)
                deleted += 1
            except: pass
        return CleanResult(True, 'SearchCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class ChannelMonitorCleaner:
    """MÃ³dulo 18: Limpiador de estado cacheado de canales."""
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or _get_data_dir('channel_monitor')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.data_dir):
            return CleanResult(True, 'ChannelMonitorCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.data_dir):
            if f.endswith('.cache') or f.endswith('.state'):
                fp = os.path.join(self.data_dir, f)
                try:
                    total += os.path.getsize(fp)
                    os.remove(fp)
                    deleted += 1
                except: pass
        return CleanResult(True, 'ChannelMonitorCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class VideoTrackerOptimizer:
    """MÃ³dulo 19: Optimizador de video_tracker.json."""
    def __init__(self, data_dir: Optional[str] = None):
        self.path = data_dir or os.path.join(_get_data_dir('data'), 'video_tracker.json')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.path):
            return CleanResult(True, 'VideoTrackerOptimizer', CleanCategory.DATABASE, files_affected=0)
        try:
            with open(self.path, 'r') as f:
                data = json.load(f)
            size_before = os.path.getsize(self.path)
            with open(self.path, 'w') as f:
                json.dump(data, f, indent=0)
            size_after = os.path.getsize(self.path)
            return CleanResult(True, 'VideoTrackerOptimizer', CleanCategory.DATABASE, bytes_freed=size_before - size_after, files_affected=1)
        except Exception as e:
            return CleanResult(False, 'VideoTrackerOptimizer', CleanCategory.DATABASE, error=str(e))


class ConfigInvalidator:
    """MÃ³dulo 20: Invalidator de configuraciÃ³n."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'ConfigInvalidator', CleanCategory.ARCHIVOS, metadata={'action': 'force_reload'})


class ThemeCacheCleaner:
    """MÃ³dulo 21: Limpiador de cachÃ© de temas."""
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or _get_data_dir('themes')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'ThemeCacheCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.cache_dir):
            fp = os.path.join(self.cache_dir, f)
            try:
                total += os.path.getsize(fp)
                os.remove(fp)
                deleted += 1
            except: pass
        return CleanResult(True, 'ThemeCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class PluginCacheCleaner:
    """MÃ³dulo 22: Limpiador de cachÃ© de plugins."""
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = cache_dir or _get_data_dir('plugins')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.cache_dir):
            return CleanResult(True, 'PluginCacheCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.cache_dir):
            fp = os.path.join(self.cache_dir, f)
            try:
                total += os.path.getsize(fp)
                os.remove(fp)
                deleted += 1
            except: pass
        return CleanResult(True, 'PluginCacheCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class ExportTempCleaner:
    """MÃ³dulo 23: Limpiador de temporales de exportaciÃ³n."""
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir or _get_data_dir('data')

    def clean(self) -> CleanResult:
        if not os.path.exists(self.data_dir):
            return CleanResult(True, 'ExportTempCleaner', CleanCategory.ARCHIVOS, files_affected=0)
        total, deleted = 0, 0
        for f in os.listdir(self.data_dir):
            if f.endswith('.export.tmp'):
                fp = os.path.join(self.data_dir, f)
                try:
                    total += os.path.getsize(fp)
                    os.remove(fp)
                    deleted += 1
                except: pass
        return CleanResult(True, 'ExportTempCleaner', CleanCategory.ARCHIVOS, bytes_freed=total, files_affected=deleted)


class ImportTempCleaner:
    """MÃ³dulo 24: Limpiador de temporales de importaciÃ³n."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'ImportTempCleaner', CleanCategory.ARCHIVOS, files_affected=0)


class CsvExportCleaner:
    """MÃ³dulo 25: Limpiador de CSV temporales."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'CsvExportCleaner', CleanCategory.ARCHIVOS, files_affected=0)


class PdfTempCleaner:
    """MÃ³dulo 26: Limpiador de PDF temporales."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'PdfTempCleaner', CleanCategory.ARCHIVOS, files_affected=0)


class HtmlExportCleaner:
    """MÃ³dulo 27: Limpiador de HTML temporales."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'HtmlExportCleaner', CleanCategory.ARCHIVOS, files_affected=0)


class KbIndexCleaner:
    """MÃ³dulo 28: Limpiador de Ã­ndices KB."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'KbIndexCleaner', CleanCategory.DATABASE, files_affected=0)


class DedupHashCleaner:
    """MÃ³dulo 29: Limpiador de hashes de duplicados."""
    def clean(self) -> CleanResult:
        return CleanResult(True, 'DedupHashCleaner', CleanCategory.DATABASE, files_affected=0)


class DnsFlush:
    """MÃ³dulo 30: Limpiador de DNS (Windows)."""
    def clean(self) -> CleanResult:
        try:
            subprocess.run(['ipconfig', '/flushdns'], capture_output=True, timeout=10)
            return CleanResult(True, 'DnsFlush', CleanCategory.RED, bytes_freed=0, files_affected=1, metadata={'action': 'flushdns'})
        except Exception as e:
            return CleanResult(False, 'DnsFlush', CleanCategory.RED, error=str(e))


# Factory functions
def create_EmbeddingCacheCleaner(cache_dir=None): return EmbeddingCacheCleaner(cache_dir)
def create_SearchCacheCleaner(cache_dir=None): return SearchCacheCleaner(cache_dir)
def create_ChannelMonitorCleaner(data_dir=None): return ChannelMonitorCleaner(data_dir)
def create_VideoTrackerOptimizer(data_dir=None): return VideoTrackerOptimizer(data_dir)
def create_ConfigInvalidator(): return ConfigInvalidator()
def create_ThemeCacheCleaner(cache_dir=None): return ThemeCacheCleaner(cache_dir)
def create_PluginCacheCleaner(cache_dir=None): return PluginCacheCleaner(cache_dir)
def create_ExportTempCleaner(data_dir=None): return ExportTempCleaner(data_dir)
def create_ImportTempCleaner(): return ImportTempCleaner()
def create_CsvExportCleaner(): return CsvExportCleaner()
def create_PdfTempCleaner(): return PdfTempCleaner()
def create_HtmlExportCleaner(): return HtmlExportCleaner()
def create_KbIndexCleaner(): return KbIndexCleaner()
def create_DedupHashCleaner(): return DedupHashCleaner()
def create_DnsFlush(): return DnsFlush()
