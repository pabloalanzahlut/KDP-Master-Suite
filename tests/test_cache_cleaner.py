"""
Test Suite para Cache Cleaner - 30 Módulos Deterministas
==========================================================
Tests para validar los 30 módulos de limpieza sin IA.

Autor: KDP_MASTER AI Team
Fecha: 2026-05-17
"""

import os
import sys
import unittest
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestYtDlpCacheCleaner(unittest.TestCase):
    """Test Módulo 1: YtDlpCacheCleaner"""

    def test_cleaner_creation(self):
        """Test de creación del limpiador."""
        from app.modules.cache_cleaner.deterministic import YtDlpCacheCleaner
        cleaner = YtDlpCacheCleaner()
        self.assertIsNotNone(cleaner)

    def test_clean_returns_result(self):
        """Test que clean() retorna CleanResult."""
        from app.modules.cache_cleaner.deterministic import YtDlpCacheCleaner
        cleaner = YtDlpCacheCleaner()
        result = cleaner.clean(silent=True)
        self.assertIsNotNone(result)
        self.assertTrue(hasattr(result, 'success'))
        self.assertTrue(hasattr(result, 'bytes_freed'))


class TestOrphanPartDetector(unittest.TestCase):
    """Test Módulo 2: OrphanPartDetector"""

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.detector = __import__('app.modules.cache_cleaner.deterministic.orphan_part_detector', fromlist=['OrphanPartDetector']).OrphanPartDetector(output_dir=self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_detector_creation(self):
        """Test de creación del detector."""
        from app.modules.cache_cleaner.deterministic import OrphanPartDetector
        detector = OrphanPartDetector(output_dir=self.test_dir)
        self.assertIsNotNone(detector)

    def test_detect_empty_dir(self):
        """Test detección en directorio vacío."""
        from app.modules.cache_cleaner.deterministic import OrphanPartDetector
        detector = OrphanPartDetector(output_dir=self.test_dir)
        orphans = detector.detect()
        self.assertEqual(len(orphans), 0)


class TestTempFileCleaner(unittest.TestCase):
    """Test Módulo 3: TempFileCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import TempFileCleaner
        cleaner = TempFileCleaner(search_dirs=[self._temp_dir()])
        self.assertIsNotNone(cleaner)

    def _temp_dir(self):
        return tempfile.gettempdir()


class TestSessionCleaner(unittest.TestCase):
    """Test Módulo 4: SessionCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import SessionCleaner
        cleaner = SessionCleaner(data_dir=None, max_age_days=7)
        self.assertIsNotNone(cleaner)


class TestLogRotator(unittest.TestCase):
    """Test Módulo 5: LogRotator"""

    def test_rotator_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import LogRotator
        rotator = LogRotator(log_dir=None, max_age_days=30)
        self.assertIsNotNone(rotator)


class TestSqliteOptimizer(unittest.TestCase):
    """Test Módulo 6: SqliteOptimizer"""

    def test_optimizer_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import SqliteOptimizer
        optimizer = SqliteOptimizer(db_paths=[])
        self.assertIsNotNone(optimizer)


class TestFts5Reindexer(unittest.TestCase):
    """Test Módulo 7: Fts5Reindexer"""

    def test_reindexer_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import Fts5Reindexer
        reindexer = Fts5Reindexer(db_path=None)
        self.assertIsNotNone(reindexer)


class TestTtlCacheCleaner(unittest.TestCase):
    """Test Módulo 8: TtlCacheCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import TtlCacheCleaner
        cleaner = TtlCacheCleaner(cache_dir=None, default_ttl_hours=24)
        self.assertIsNotNone(cleaner)


class TestThumbnailCleaner(unittest.TestCase):
    """Test Módulo 9: ThumbnailCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import ThumbnailCleaner
        cleaner = ThumbnailCleaner(cache_dir=None, max_age_days=30)
        self.assertIsNotNone(cleaner)


class TestApiResponseCleaner(unittest.TestCase):
    """Test Módulo 10: ApiResponseCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import ApiResponseCleaner
        cleaner = ApiResponseCleaner(cache_dir=None, max_age_hours=1)
        self.assertIsNotNone(cleaner)


class TestQueueTempCleaner(unittest.TestCase):
    """Test Módulo 11: QueueTempCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import QueueTempCleaner
        cleaner = QueueTempCleaner(data_dir=None)
        self.assertIsNotNone(cleaner)


class TestFailedDownloadCleaner(unittest.TestCase):
    """Test Módulo 12: FailedDownloadCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import FailedDownloadCleaner
        cleaner = FailedDownloadCleaner(output_dir=None)
        self.assertIsNotNone(cleaner)


class TestBackupTempCleaner(unittest.TestCase):
    """Test Módulo 13: BackupTempCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import BackupTempCleaner
        cleaner = BackupTempCleaner(data_dir=None)
        self.assertIsNotNone(cleaner)


class TestDashboardCacheCleaner(unittest.TestCase):
    """Test Módulo 14: DashboardCacheCleaner"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import DashboardCacheCleaner
        cleaner = DashboardCacheCleaner(cache_dir=None)
        self.assertIsNotNone(cleaner)


class TestOllamaPrune(unittest.TestCase):
    """Test Módulo 15: OllamaPrune"""

    def test_cleaner_creation(self):
        """Test de creación."""
        from app.modules.cache_cleaner.deterministic import OllamaPrune
        cleaner = OllamaPrune(ollama_path=None)
        self.assertIsNotNone(cleaner)


class TestExtraCleaners(unittest.TestCase):
    """Test Módulos 16-30: Extra Cleaners"""

    def test_embedding_cache_cleaner(self):
        from app.modules.cache_cleaner.deterministic import EmbeddingCacheCleaner
        self.assertIsNotNone(EmbeddingCacheCleaner())

    def test_search_cache_cleaner(self):
        from app.modules.cache_cleaner.deterministic import SearchCacheCleaner
        self.assertIsNotNone(SearchCacheCleaner())

    def test_channel_monitor_cleaner(self):
        from app.modules.cache_cleaner.deterministic import ChannelMonitorCleaner
        self.assertIsNotNone(ChannelMonitorCleaner())

    def test_video_tracker_optimizer(self):
        from app.modules.cache_cleaner.deterministic import VideoTrackerOptimizer
        self.assertIsNotNone(VideoTrackerOptimizer())

    def test_config_invalidator(self):
        from app.modules.cache_cleaner.deterministic import ConfigInvalidator
        self.assertIsNotNone(ConfigInvalidator())

    def test_theme_cache_cleaner(self):
        from app.modules.cache_cleaner.deterministic import ThemeCacheCleaner
        self.assertIsNotNone(ThemeCacheCleaner())

    def test_plugin_cache_cleaner(self):
        from app.modules.cache_cleaner.deterministic import PluginCacheCleaner
        self.assertIsNotNone(PluginCacheCleaner())

    def test_export_temp_cleaner(self):
        from app.modules.cache_cleaner.deterministic import ExportTempCleaner
        self.assertIsNotNone(ExportTempCleaner())

    def test_import_temp_cleaner(self):
        from app.modules.cache_cleaner.deterministic import ImportTempCleaner
        self.assertIsNotNone(ImportTempCleaner())

    def test_csv_export_cleaner(self):
        from app.modules.cache_cleaner.deterministic import CsvExportCleaner
        self.assertIsNotNone(CsvExportCleaner())

    def test_pdf_temp_cleaner(self):
        from app.modules.cache_cleaner.deterministic import PdfTempCleaner
        self.assertIsNotNone(PdfTempCleaner())

    def test_html_export_cleaner(self):
        from app.modules.cache_cleaner.deterministic import HtmlExportCleaner
        self.assertIsNotNone(HtmlExportCleaner())

    def test_kb_index_cleaner(self):
        from app.modules.cache_cleaner.deterministic import KbIndexCleaner
        self.assertIsNotNone(KbIndexCleaner())

    def test_dedup_hash_cleaner(self):
        from app.modules.cache_cleaner.deterministic import DedupHashCleaner
        self.assertIsNotNone(DedupHashCleaner())

    def test_dns_flush(self):
        from app.modules.cache_cleaner.deterministic import DnsFlush
        self.assertIsNotNone(DnsFlush())


class TestCacheOrchestrator(unittest.TestCase):
    """Test del orquestador central"""

    def test_orchestrator_creation(self):
        """Test de creación del orquestador."""
        from app.modules.cache_cleaner import CacheOrchestrator
        orchestrator = CacheOrchestrator(app_instance=None)
        self.assertIsNotNone(orchestrator)

    def test_get_base_dirs(self):
        """Test de obtención de directorios base."""
        from app.modules.cache_cleaner import CacheOrchestrator
        orchestrator = CacheOrchestrator(app_instance=None)
        dirs = orchestrator.base_dirs
        self.assertIsNotNone(dirs)
        self.assertTrue(isinstance(dirs, dict))


if __name__ == '__main__':
    unittest.main()