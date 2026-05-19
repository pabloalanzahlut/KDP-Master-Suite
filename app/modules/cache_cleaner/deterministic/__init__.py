"""
Deterministic Cache Cleaners - MÃ³dulos sin IA
============================================
30 mÃ³dulos de limpieza determinista (infraestructura).

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

from .ytdlp_cleaner import YtDlpCacheCleaner
from .orphan_part_detector import OrphanPartDetector
from .temp_file_cleaner import TempFileCleaner
from .session_cleaner import SessionCleaner
from .log_rotator import LogRotator
from .sqlite_optimizer import SqliteOptimizer
from .fts5_reindexer import Fts5Reindexer
from .ttl_cache_cleaner import TtlCacheCleaner
from .thumbnail_cleaner import ThumbnailCleaner
from .api_response_cleaner import ApiResponseCleaner
from .queue_temp_cleaner import QueueTempCleaner
from .failed_download_cleaner import FailedDownloadCleaner
from .backup_temp_cleaner import BackupTempCleaner
from .dashboard_cache_cleaner import DashboardCacheCleaner
from .ollama_prune import OllamaPrune
from .extra_cleaners import (
    EmbeddingCacheCleaner,
    SearchCacheCleaner,
    ChannelMonitorCleaner,
    VideoTrackerOptimizer,
    ConfigInvalidator,
    ThemeCacheCleaner,
    PluginCacheCleaner,
    ExportTempCleaner,
    ImportTempCleaner,
    CsvExportCleaner,
    PdfTempCleaner,
    HtmlExportCleaner,
    KbIndexCleaner,
    DedupHashCleaner,
    DnsFlush,
)
from .advanced_cleaners import (
    DeepTempCleaner,
    AggressiveCacheCleaner,
    PeriodicLogsCleaner,
    ThumbnailDeepCleaner,
    DatabaseVacuumPlus,
    OldTranscriptsCleaner,
    OrphanJsonCleaner,
    LargeFileDetector,
    DuplicateThumbnailCleaner,
    AgedBackupCleaner,
    CacheOnlyCleaner,
    DataOnlyCleaner,
    OutputOnlyCleaner,
    SessionDeepCleaner,
    NetworkCacheCleaner,
)
from .extra_deterministic import (
    SmartCacheCleaner,
    TargetedCleaner,
    SafeModeCleaner,
    QuickCleaner,
    FullCleaner,
    SelectiveCleaner,
    AutoSchedulerCleaner,
    BatchCleaner,
    IncrementalCleaner,
    DailyCleaner,
    WeeklyCleaner,
    MonthlyCleaner,
    OnDemandCleaner,
    CriticalCleaner,
    PreventiveCleaner,
)

__all__ = [
    'YtDlpCacheCleaner',
    'OrphanPartDetector',
    'TempFileCleaner',
    'SessionCleaner',
    'LogRotator',
    'SqliteOptimizer',
    'Fts5Reindexer',
    'TtlCacheCleaner',
    'ThumbnailCleaner',
    'ApiResponseCleaner',
    'QueueTempCleaner',
    'FailedDownloadCleaner',
    'BackupTempCleaner',
    'DashboardCacheCleaner',
    'OllamaPrune',
    'EmbeddingCacheCleaner',
    'SearchCacheCleaner',
    'ChannelMonitorCleaner',
    'VideoTrackerOptimizer',
    'ConfigInvalidator',
    'ThemeCacheCleaner',
    'PluginCacheCleaner',
    'ExportTempCleaner',
    'ImportTempCleaner',
    'CsvExportCleaner',
    'PdfTempCleaner',
    'HtmlExportCleaner',
    'KbIndexCleaner',
    'DedupHashCleaner',
    'DnsFlush',
    'DeepTempCleaner',
    'AggressiveCacheCleaner',
    'PeriodicLogsCleaner',
    'ThumbnailDeepCleaner',
    'DatabaseVacuumPlus',
    'OldTranscriptsCleaner',
    'OrphanJsonCleaner',
    'LargeFileDetector',
    'DuplicateThumbnailCleaner',
    'AgedBackupCleaner',
    'CacheOnlyCleaner',
    'DataOnlyCleaner',
    'OutputOnlyCleaner',
    'SessionDeepCleaner',
    'NetworkCacheCleaner',
    'SmartCacheCleaner',
    'TargetedCleaner',
    'SafeModeCleaner',
    'QuickCleaner',
    'FullCleaner',
    'SelectiveCleaner',
    'AutoSchedulerCleaner',
    'BatchCleaner',
    'IncrementalCleaner',
    'DailyCleaner',
    'WeeklyCleaner',
    'MonthlyCleaner',
    'OnDemandCleaner',
    'CriticalCleaner',
    'PreventiveCleaner',
]

__version__ = '2.0.0'
